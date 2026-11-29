# SPDX-License-Identifier: MIT-0
import importlib.util
import io
import json
import os

import botocore
import pytest

script_path = os.path.join(os.path.dirname(__file__), '..', 'hackathon', 'demo', 'replay_dlq.py')
spec = importlib.util.spec_from_file_location('replay_dlq', script_path)
replay_dlq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay_dlq)

test_queue_url = 'https://sqs.us-east-2.amazonaws.com/ACCOUNT_ID/dev-insurancelake-etl-trigger-dlq'
test_function_name = 'dev-insurancelake-etl-trigger'


def s3_event(key: str) -> str:
    return json.dumps({ 'Records': [ { 's3': { 'bucket': { 'name': 'test-bucket' }, 'object': { 'key': key } } } ] })


class FakeSqs:
    """Delivers each message once per run, like a long visibility timeout"""
    def __init__(self, bodies: list):
        self.messages = [
            {
                'MessageId': f'message-{index}',
                'ReceiptHandle': f'receipt-{index}',
                'Body': body,
                'MessageAttributes': { 'ErrorMessage': { 'StringValue': 'StartExecution failed', 'DataType': 'String' } },
            }
            for index, body in enumerate(bodies)
        ]
        self.delivered = set()
        self.deleted = []
        self.made_visible = []

    def get_queue_url(self, QueueName: str):
        return { 'QueueUrl': test_queue_url }

    def receive_message(self, QueueUrl: str, MaxNumberOfMessages: int, **kwargs):
        batch = [m for m in self.messages if m['ReceiptHandle'] not in self.delivered][:MaxNumberOfMessages]
        self.delivered.update(m['ReceiptHandle'] for m in batch)
        return { 'Messages': batch } if batch else {}

    def delete_message(self, QueueUrl: str, ReceiptHandle: str):
        self.deleted.append(ReceiptHandle)

    def change_message_visibility(self, QueueUrl: str, ReceiptHandle: str, VisibilityTimeout: int):
        if VisibilityTimeout == 0:
            self.made_visible.append(ReceiptHandle)

    def remaining(self) -> list:
        return [m for m in self.messages if m['ReceiptHandle'] not in self.deleted]


class FakeLambda:
    """Returns a result chosen per object key: 'ok', 'ignored', 'error' or 'invoke-error'"""
    def __init__(self, results: dict):
        self.results = results
        self.invocations = []

    def invoke(self, FunctionName: str, InvocationType: str, Payload: bytes):
        assert InvocationType == 'RequestResponse', 'Replay must wait for the result before deleting'
        self.invocations.append(json.loads(Payload))
        key = replay_dlq.object_key_from_event(Payload.decode('utf-8'))
        result = self.results[key]
        if result == 'invoke-error':
            raise botocore.exceptions.ClientError({ 'Error': { 'Code': 'TooManyRequestsException', 'Message': 'Rate exceeded' } }, 'Invoke')
        if result == 'error':
            return { 'StatusCode': 200, 'FunctionError': 'Unhandled',
                'Payload': io.BytesIO(b'{"errorMessage": "Step Function StartExecution failed"}') }
        status_code = 400 if result == 'ignored' else 200
        return { 'StatusCode': 200, 'Payload': io.BytesIO(json.dumps({ 'statusCode': status_code }).encode('utf-8')) }


def run(sqs, lambda_client, **kwargs) -> dict:
    return replay_dlq.replay(sqs, lambda_client, test_queue_url, test_function_name, out=lambda line: None, **kwargs)


def test_successful_replay_deletes_message_and_sends_original_event():
    sqs = FakeSqs([ s3_event('db/table/file.csv') ])
    lambda_client = FakeLambda({ 'db/table/file.csv': 'ok' })

    summary = run(sqs, lambda_client)

    assert summary['received'] == 1 and summary['replayed'] == 1 and summary['failed'] == 0
    assert sqs.remaining() == []
    assert lambda_client.invocations == [ json.loads(s3_event('db/table/file.csv')) ]


def test_function_error_keeps_message():
    sqs = FakeSqs([ s3_event('db/table/file.csv') ])

    summary = run(sqs, FakeLambda({ 'db/table/file.csv': 'error' }))

    assert summary['failed'] == 1 and summary['replayed'] == 0
    assert len(sqs.remaining()) == 1, 'A message must stay in the queue when the function fails'
    assert 'StartExecution failed' in summary['failures'][0]['error']


def test_invoke_error_keeps_message():
    sqs = FakeSqs([ s3_event('db/table/file.csv') ])

    summary = run(sqs, FakeLambda({ 'db/table/file.csv': 'invoke-error' }))

    assert summary['failed'] == 1
    assert len(sqs.remaining()) == 1


def test_handler_rejection_is_deleted_and_reported_separately():
    sqs = FakeSqs([ s3_event('file-at-bucket-root.csv') ])

    summary = run(sqs, FakeLambda({ 'file-at-bucket-root.csv': 'ignored' }))

    assert summary['ignored_by_handler'] == 1 and summary['replayed'] == 0 and summary['failed'] == 0
    assert sqs.remaining() == []


def test_dry_run_invokes_and_deletes_nothing():
    sqs = FakeSqs([ s3_event('db/table/a.csv'), s3_event('db/table/b.csv') ])
    lambda_client = FakeLambda({})

    summary = run(sqs, lambda_client, dry_run=True)

    assert summary['received'] == 2
    assert lambda_client.invocations == []
    assert len(sqs.remaining()) == 2
    assert sorted(sqs.made_visible) == [ 'receipt-0', 'receipt-1' ], \
        'Dry run must make listed messages visible again for the real replay'


def test_max_messages_limits_the_run():
    keys = [ f'db/table/file{index}.csv' for index in range(15) ]
    sqs = FakeSqs([ s3_event(key) for key in keys ])

    summary = run(sqs, FakeLambda({ key: 'ok' for key in keys }), max_messages=12)

    assert summary['received'] == 12 and summary['replayed'] == 12
    assert len(sqs.remaining()) == 3


def test_mixed_batch_counts_and_exit_code(monkeypatch, capsys):
    sqs = FakeSqs([ s3_event('db/table/ok.csv'), s3_event('db/table/bad.csv') ])
    lambda_client = FakeLambda({ 'db/table/ok.csv': 'ok', 'db/table/bad.csv': 'error' })
    clients = { 'sqs': sqs, 'lambda': lambda_client }
    monkeypatch.setattr(replay_dlq.boto3, 'client', lambda name, region_name=None: clients[name])

    exit_code = replay_dlq.main([ '--queue-name', 'dev-insurancelake-etl-trigger-dlq', '--function-name', test_function_name ])

    assert exit_code == 1, 'Any failed message must give a non-zero exit code'
    assert 'received 2, replayed 1, ignored by handler 0, failed 1' in capsys.readouterr().out
    assert [m['Body'] for m in sqs.remaining()] == [ s3_event('db/table/bad.csv') ]
