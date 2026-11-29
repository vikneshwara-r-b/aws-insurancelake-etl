# SPDX-License-Identifier: MIT-0
"""Replay S3 events from the etl-trigger dead-letter queue.

Lambda writes the original S3 event to the dead-letter queue after all asynchronous attempts
fail. SQS redrive cannot target a Lambda function, so this script re-invokes the trigger
function synchronously with each original event and deletes a message only after the
invocation succeeded. Failed messages stay in the queue.

Usage (fix the cause of the failure first):
    python3 hackathon/demo/replay_dlq.py \\
        --queue-name dev-insurancelake-etl-trigger-dlq \\
        --function-name dev-insurancelake-etl-trigger [--dry-run]
"""
import argparse
import json
import sys

import boto3
import botocore

# Longer than the trigger function timeout, so a message is not received twice during one run
VISIBILITY_TIMEOUT_SECONDS = 120


def object_key_from_event(body: str) -> str:
    """Returns the S3 object key from an S3 event message body, for display only"""
    try:
        return json.loads(body)['Records'][0]['s3']['object']['key']
    except (ValueError, KeyError, IndexError, TypeError):
        return '<not an S3 event>'


def replay(sqs_client, lambda_client, queue_url: str, function_name: str,
           max_messages: int = 100, dry_run: bool = False, out=print) -> dict:
    """Replays up to max_messages events from the queue and returns a summary

    Parameters
    ----------
    sqs_client
        Boto3 SQS client
    lambda_client
        Boto3 Lambda client
    queue_url
        URL of the dead-letter queue
    function_name
        Name of the trigger Lambda function to invoke
    max_messages
        Maximum number of messages to process in this run
    dry_run
        If True, only list the messages; nothing is invoked or deleted
    out
        Function used to print progress

    Returns
    -------
    dict
        Counts of received, replayed, ignored_by_handler and failed messages, plus failure details
    """
    summary = {'received': 0, 'replayed': 0, 'ignored_by_handler': 0, 'failed': 0, 'failures': []}
    listed_receipt_handles = []

    while summary['received'] < max_messages:
        response = sqs_client.receive_message(
            QueueUrl=queue_url,
            MaxNumberOfMessages=min(10, max_messages - summary['received']),
            MessageAttributeNames=['All'],
            VisibilityTimeout=VISIBILITY_TIMEOUT_SECONDS,
            WaitTimeSeconds=1,
        )
        messages = response.get('Messages', [])
        if not messages:
            break

        for message in messages:
            summary['received'] += 1
            key = object_key_from_event(message['Body'])
            original_error = message.get('MessageAttributes', {}).get('ErrorMessage', {}).get('StringValue', '')

            if dry_run:
                listed_receipt_handles.append(message['ReceiptHandle'])
                out(f'[dry-run] {key} (original error: {original_error or "n/a"})')
                continue

            try:
                result = lambda_client.invoke(
                    FunctionName=function_name,
                    InvocationType='RequestResponse',
                    Payload=message['Body'].encode('utf-8'),
                )
                payload_text = result['Payload'].read().decode('utf-8')
            except botocore.exceptions.ClientError as error:
                summary['failed'] += 1
                summary['failures'].append({'key': key, 'error': str(error)})
                out(f'FAILED  {key}: invoke error, message kept: {error}')
                continue

            if result.get('FunctionError'):
                summary['failed'] += 1
                summary['failures'].append({'key': key, 'error': payload_text[:500]})
                out(f'FAILED  {key}: function error, message kept: {payload_text[:200]}')
                continue

            # Delete only after the trigger function returned without an error
            sqs_client.delete_message(QueueUrl=queue_url, ReceiptHandle=message['ReceiptHandle'])
            try:
                status_code = json.loads(payload_text).get('statusCode')
            except (ValueError, AttributeError):
                status_code = None
            if status_code == 400:
                summary['ignored_by_handler'] += 1
                out(f'IGNORED {key}: the handler rejected it (statusCode 400); message deleted')
            else:
                summary['replayed'] += 1
                out(f'OK      {key}: replayed; message deleted')

    # A dry run must not hide the messages from the real replay that usually follows it
    for receipt_handle in listed_receipt_handles:
        sqs_client.change_message_visibility(
            QueueUrl=queue_url, ReceiptHandle=receipt_handle, VisibilityTimeout=0)

    return summary


def main(argv: list = None) -> int:
    parser = argparse.ArgumentParser(description='Replay S3 events from the etl-trigger dead-letter queue')
    parser.add_argument('--queue-name', required=True, help='Name of the dead-letter queue')
    parser.add_argument('--function-name', required=True, help='Name of the trigger Lambda function')
    parser.add_argument('--region', default=None, help='AWS Region (default: from the environment)')
    parser.add_argument('--max-messages', type=int, default=100, help='Maximum messages to process (default 100)')
    parser.add_argument('--dry-run', action='store_true', help='List messages only; do not invoke or delete')
    args = parser.parse_args(argv)

    sqs_client = boto3.client('sqs', region_name=args.region)
    lambda_client = boto3.client('lambda', region_name=args.region)
    queue_url = sqs_client.get_queue_url(QueueName=args.queue_name)['QueueUrl']

    summary = replay(sqs_client, lambda_client, queue_url, args.function_name,
                     max_messages=args.max_messages, dry_run=args.dry_run)

    print(
        f"Summary: received {summary['received']}, replayed {summary['replayed']}, "
        f"ignored by handler {summary['ignored_by_handler']}, failed {summary['failed']}"
        + (' (dry run: nothing invoked or deleted)' if args.dry_run else '')
    )
    return 1 if summary['failed'] else 0


if __name__ == '__main__':
    sys.exit(main())
