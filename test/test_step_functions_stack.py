# Copyright Amazon.com and its affiliates; all rights reserved. This file is Amazon Web Services Content and may not be duplicated or distributed without permission.
# SPDX-License-Identifier: MIT-0
import json
import pytest
import aws_cdk as cdk
from aws_cdk.assertions import Annotations, Template, Match
from cdk_nag import AwsSolutionsChecks

from test.boto_mocking_helper import *
from lib.step_functions_stack import StepFunctionsStack
from lib.dynamodb_stack import DynamoDbStack
from lib.glue_jobs_stack import GlueJobsStack
from lib.glue_buckets_stack import GlueBucketsStack
from lib.athena_workgroup_stack import AthenaWorkgroupStack

import lib.configuration as configuration
from lib.configuration import (
    DEV, PROD, TEST
)


def test_resource_types_and_counts(monkeypatch):
	monkeypatch.setattr(configuration.boto3, 'client', mock_boto3_client)

	app = cdk.App()

	# Use one DynamoDbStack stack for all 3 environments since it is
	# not the test subject
	dynamodb_stack = DynamoDbStack(
		app,
		'DynamoDbStackForTests',
		target_environment='Dev'
	)

	# Use one GlueBucketsStack stack for all 3 environments
	glue_buckets_stack = GlueBucketsStack(
		app,
		'GlueBucketsStackForTests',
		target_environment='Dev',
	)

	# Use one AthenaWorkgroupStack stack for all 3 environments
	athena_workgroup_stack = AthenaWorkgroupStack(
		app,
		'AthenaWorkgroupStackForTests',
		target_environment='Dev',
		glue_scripts_temp_bucket=glue_buckets_stack.glue_scripts_temp_bucket,
	)

	# Use one GlueJobsStack stack for all 3 environments
	glue_jobs_stack = GlueJobsStack(
		app,
		'GlueJobsStackForTests',
		target_environment='Dev',
        hash_values_table=dynamodb_stack.hash_values_table,
        value_lookup_table=dynamodb_stack.value_lookup_table,
        multi_lookup_table=dynamodb_stack.value_lookup_table,
		dq_results_table=dynamodb_stack.dq_results_table,
		data_lineage_table=dynamodb_stack.data_lineage_table,
		glue_scripts_bucket=glue_buckets_stack.glue_scripts_bucket,
		glue_scripts_temp_bucket=glue_buckets_stack.glue_scripts_temp_bucket,
		athena_workgroup=athena_workgroup_stack.athena_workgroup,
	)

	step_functions_stacks = {}
	for environment in [DEV, TEST, PROD]:
		step_functions_stacks[environment] = StepFunctionsStack(
			app,
			f'{environment}-StepFunctionsStackForTests',
			target_environment=environment,
			collect_to_cleanse_job=glue_jobs_stack.collect_to_cleanse_job,
			cleanse_to_consume_job=glue_jobs_stack.cleanse_to_consume_job,
			consume_entity_match_job=glue_jobs_stack.consume_entity_match_job,
			job_audit_table=dynamodb_stack.job_audit_table,
			glue_scripts_bucket=glue_buckets_stack.glue_scripts_bucket,
		)

	# All stacks should be generated before calling Template methods
	for environment in step_functions_stacks.keys():
		template = Template.from_stack(step_functions_stacks[environment])

		template.resource_count_is('AWS::StepFunctions::StateMachine', 1)
		# ETL Trigger, Job Audit Log, Dependency Trigger, S3 Deployment CustomResource handler
		template.resource_count_is('AWS::Lambda::Function', 4)
		# 3 Lambda logs, 1 Statemachine log (future: include the CustomResource lambda log)
		template.resource_count_is('AWS::Logs::LogGroup', 4)
		# 4 Lambda roles, 1 Statemachine role
		template.resource_count_is('AWS::IAM::Role', 5)


def test_stack_has_correct_outputs(monkeypatch):
	monkeypatch.setattr(configuration.boto3, 'client', mock_boto3_client)

	app = cdk.App()

	# Use one DynamoDbStack stack for all 3 environments since it is
	# not the test subject
	dynamodb_stack = DynamoDbStack(
		app,
		'DynamoDbStackForTests',
		target_environment='Dev'
	)

	# Use one GlueBucketsStack for all 3 environments
	glue_buckets_stack = GlueBucketsStack(
		app,
		'GlueBucketsStackForTests',
		target_environment='Dev',
	)

	# Use one AthenaWorkgroupStack for all 3 environments
	athena_workgroup_stack = AthenaWorkgroupStack(
		app,
		'AthenaWorkgroupStackForTests',
		target_environment='Dev',
		glue_scripts_temp_bucket=glue_buckets_stack.glue_scripts_temp_bucket,
	)

	# Use one GlueJobsStack stack for all 3 environments
	glue_jobs_stack = GlueJobsStack(
		app,
		'GlueJobsStackForTests',
		target_environment='Dev',
        hash_values_table=dynamodb_stack.hash_values_table,
        value_lookup_table=dynamodb_stack.value_lookup_table,
        multi_lookup_table=dynamodb_stack.value_lookup_table,
		dq_results_table=dynamodb_stack.dq_results_table,
		data_lineage_table=dynamodb_stack.data_lineage_table,
		glue_scripts_bucket=glue_buckets_stack.glue_scripts_bucket,
		glue_scripts_temp_bucket=glue_buckets_stack.glue_scripts_temp_bucket,
		athena_workgroup=athena_workgroup_stack.athena_workgroup,
	)

	step_functions_stack = StepFunctionsStack(
		app,
		'Dev-StepFunctionsStackForTests',
		target_environment='Dev',
		collect_to_cleanse_job=glue_jobs_stack.collect_to_cleanse_job,
		cleanse_to_consume_job=glue_jobs_stack.cleanse_to_consume_job,
		consume_entity_match_job=glue_jobs_stack.consume_entity_match_job,
		job_audit_table=dynamodb_stack.job_audit_table,
		glue_scripts_bucket=glue_buckets_stack.glue_scripts_bucket,
	)

	template = Template.from_stack(step_functions_stack)
	stack_outputs = template.find_outputs('*')

	state_machine_output = False
	sns_topic_output = False
	for output_id in stack_outputs.keys():
		output_name = stack_outputs[output_id]['Export']['Name']

		if output_name.find('StateMachineName') != -1:
			state_machine_output = True
		if output_name.find('SnsTopicName') != -1:
			sns_topic_output = True

	assert state_machine_output, 'Missing CF output for step functions state machine'
	assert sns_topic_output, 'Missing CF output for SNS topic'

def make_step_functions_stack(monkeypatch, environment: str = DEV):
    monkeypatch.setattr(configuration.boto3, 'client', mock_boto3_client)

    app = cdk.App()
    dynamodb_stack = DynamoDbStack(app, 'DynamoDbStackForTests', target_environment='Dev')
    glue_buckets_stack = GlueBucketsStack(app, 'GlueBucketsStackForTests', target_environment='Dev')
    athena_workgroup_stack = AthenaWorkgroupStack(
        app,
        'AthenaWorkgroupStackForTests',
        target_environment='Dev',
        glue_scripts_temp_bucket=glue_buckets_stack.glue_scripts_temp_bucket,
    )
    glue_jobs_stack = GlueJobsStack(
        app,
        'GlueJobsStackForTests',
        target_environment='Dev',
        hash_values_table=dynamodb_stack.hash_values_table,
        value_lookup_table=dynamodb_stack.value_lookup_table,
        multi_lookup_table=dynamodb_stack.value_lookup_table,
        dq_results_table=dynamodb_stack.dq_results_table,
        data_lineage_table=dynamodb_stack.data_lineage_table,
        glue_scripts_bucket=glue_buckets_stack.glue_scripts_bucket,
        glue_scripts_temp_bucket=glue_buckets_stack.glue_scripts_temp_bucket,
        athena_workgroup=athena_workgroup_stack.athena_workgroup,
    )
    return StepFunctionsStack(
        app,
        f'{environment}-StepFunctionsStackForTests',
        target_environment=environment,
        collect_to_cleanse_job=glue_jobs_stack.collect_to_cleanse_job,
        cleanse_to_consume_job=glue_jobs_stack.cleanse_to_consume_job,
        consume_entity_match_job=glue_jobs_stack.consume_entity_match_job,
        job_audit_table=dynamodb_stack.job_audit_table,
        glue_scripts_bucket=glue_buckets_stack.glue_scripts_bucket,
    )


def find_lambda_by_name(template: Template, name_suffix: str) -> tuple:
    functions = template.find_resources('AWS::Lambda::Function')
    matches = [
        (logical_id, resource) for logical_id, resource in functions.items()
        if str(resource['Properties'].get('FunctionName', '')).endswith(name_suffix)
    ]
    assert len(matches) == 1, f'Expected one Lambda function named *{name_suffix}'
    return matches[0]


def test_failure_alerting_resources_in_every_environment(monkeypatch):
    for environment in [DEV, TEST, PROD]:
        template = Template.from_stack(make_step_functions_stack(monkeypatch, environment))

        template.resource_count_is('AWS::SQS::Queue', 1)
        # Trigger DLQ not empty, state machine failed, trigger Lambda errors
        template.resource_count_is('AWS::CloudWatch::Alarm', 3)
        # Existing ETL notification topic plus the new failure alert topic
        template.resource_count_is('AWS::SNS::Topic', 2)
        template.has_resource_properties('AWS::SQS::Queue', {
            'QueueName': f'{environment.lower()}-insurancelake-etl-trigger-dlq',
        })


def test_state_machine_failed_and_trigger_errors_alarms_notify_alert_topic(monkeypatch):
    stack = make_step_functions_stack(monkeypatch)
    template = Template.from_stack(stack)
    machine_logical_id = list(template.find_resources('AWS::StepFunctions::StateMachine').keys())[0]
    trigger_logical_id, _ = find_lambda_by_name(template, '-etl-trigger')
    alert_topic_logical_id = [
        logical_id for logical_id, topic in template.find_resources('AWS::SNS::Topic').items()
        if topic['Properties'].get('TopicName') == 'dev-insurancelake-etl-failure-alerts'
    ][0]
    common_properties = {
        'Statistic': 'Sum',
        'Period': 60,
        'DatapointsToAlarm': 1,
        'Threshold': 1,
        'ComparisonOperator': 'GreaterThanOrEqualToThreshold',
        'TreatMissingData': 'notBreaching',
        'AlarmActions': [ { 'Ref': alert_topic_logical_id } ],
    }

    template.has_resource_properties('AWS::CloudWatch::Alarm', {
        **common_properties,
        'AlarmName': 'dev-insurancelake-etl-state-machine-failed',
        'Namespace': 'AWS/States',
        'MetricName': 'ExecutionsFailed',
        'Dimensions': [ { 'Name': 'StateMachineArn', 'Value': { 'Ref': machine_logical_id } } ],
        'EvaluationPeriods': 1,
    })
    template.has_resource_properties('AWS::CloudWatch::Alarm', {
        **common_properties,
        'AlarmName': 'dev-insurancelake-etl-trigger-errors',
        'Namespace': 'AWS/Lambda',
        'MetricName': 'Errors',
        'Dimensions': [ { 'Name': 'FunctionName', 'Value': { 'Ref': trigger_logical_id } } ],
        # One error anywhere in five minutes keeps the alarm in ALARM across the asynchronous retries
        'EvaluationPeriods': 5,
    })
    # No timed-out alarm: the state machine has no timeout, so ExecutionsTimedOut cannot occur
    assert template.find_resources('AWS::CloudWatch::Alarm', {
        'Properties': { 'MetricName': 'ExecutionsTimedOut' },
    }) == {}


def test_new_alarm_descriptions_link_the_troubleshooting_guide_and_dlq_description_is_unchanged(monkeypatch):
    import os
    import lib.step_functions_stack as step_functions_stack

    guide_path = step_functions_stack.TROUBLESHOOTING_GUIDE_PATH
    assert guide_path == 'docs/troubleshooting_missing_table.md'
    repository_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    assert os.path.isfile(os.path.join(repository_root, guide_path))

    template = Template.from_stack(make_step_functions_stack(monkeypatch))
    descriptions = {
        alarm['Properties']['AlarmName']: alarm['Properties']['AlarmDescription']
        for alarm in template.find_resources('AWS::CloudWatch::Alarm').values()
    }

    for alarm_name in ['dev-insurancelake-etl-state-machine-failed', 'dev-insurancelake-etl-trigger-errors']:
        assert descriptions[alarm_name].endswith(
            ' Playbook: docs/troubleshooting_missing_table.md in the repository.'), alarm_name
        # CloudWatch limit for AlarmDescription
        assert len(descriptions[alarm_name]) < 1024, alarm_name

    # Shown in the drill evidence; must stay as it was
    assert descriptions['dev-insurancelake-etl-trigger-dlq-not-empty'] == (
        'An uploaded file could not start the ETL workflow after all retries. '
        'The S3 event is in the ETL trigger dead-letter queue; fix the cause, then replay it.'
    )


def test_only_etl_trigger_has_dead_letter_queue(monkeypatch):
    stack = make_step_functions_stack(monkeypatch)
    template = Template.from_stack(stack)
    queue_logical_id = list(template.find_resources('AWS::SQS::Queue').keys())[0]

    _, trigger = find_lambda_by_name(template, '-etl-trigger')
    assert trigger['Properties']['DeadLetterConfig'] == {
        'TargetArn': { 'Fn::GetAtt': [ queue_logical_id, 'Arn' ] }
    }

    for name_suffix in [ '-etl-status-update', '-etl-dependency-trigger' ]:
        _, function = find_lambda_by_name(template, name_suffix)
        assert 'DeadLetterConfig' not in function['Properties'], \
            f'{name_suffix} should not get a dead-letter queue'


def test_etl_trigger_role_can_use_dead_letter_queue_and_describe_executions(monkeypatch):
    stack = make_step_functions_stack(monkeypatch)
    template = Template.from_stack(stack)
    queue_logical_id = list(template.find_resources('AWS::SQS::Queue').keys())[0]
    key_logical_id = list(template.find_resources('AWS::KMS::Key').keys())[0]
    _, trigger = find_lambda_by_name(template, '-etl-trigger')
    trigger_role_logical_id = trigger['Properties']['Role']['Fn::GetAtt'][0]

    template.has_resource_properties('AWS::IAM::Policy', {
        'Roles': [ { 'Ref': trigger_role_logical_id } ],
        'PolicyDocument': {
            'Statement': Match.array_with([
                Match.object_like({
                    'Effect': 'Allow',
                    'Action': 'sqs:SendMessage',
                    'Resource': { 'Fn::GetAtt': [ queue_logical_id, 'Arn' ] },
                }),
                Match.object_like({
                    'Effect': 'Allow',
                    'Action': [ 'kms:Decrypt', 'kms:GenerateDataKey' ],
                    'Resource': { 'Fn::GetAtt': [ key_logical_id, 'Arn' ] },
                }),
                Match.object_like({
                    'Effect': 'Allow',
                    'Action': 'states:DescribeExecution',
                    'Resource': Match.any_value(),
                }),
            ]),
        },
    })


def test_step_functions_stack_has_no_unsuppressed_cdk_nag_findings(monkeypatch):
    # AwsSolutions-L1 (latest Lambda runtime) depends on the installed aws-cdk-lib version;
    # requirements.txt pins aws-cdk-lib below the release that adds a newer Python runtime.
    for environment in [DEV, TEST, PROD]:
        stack = make_step_functions_stack(monkeypatch, environment)
        cdk.Aspects.of(stack).add(AwsSolutionsChecks())

        errors = Annotations.from_stack(stack).find_error('*', Match.string_like_regexp('AwsSolutions-.*'))
        warnings = Annotations.from_stack(stack).find_warning('*', Match.string_like_regexp('AwsSolutions-.*'))

        assert errors == [], f'{environment}: unsuppressed cdk-nag errors: {[str(e.entry.data) for e in errors]}'
        assert warnings == [], f'{environment}: unsuppressed cdk-nag warnings: {[str(w.entry.data) for w in warnings]}'


def test_failure_alert_email_comes_from_ssm_parameter_in_dev_only(monkeypatch):
    # Dev: the failure alert topic, plus FAILED messages from the ETL notification topic
    for environment, expected_email_subscriptions in [(DEV, 2), (TEST, 0), (PROD, 0)]:
        template = Template.from_stack(make_step_functions_stack(monkeypatch, environment))

        email_subscriptions = template.find_resources('AWS::SNS::Subscription', {
            'Properties': { 'Protocol': 'email' },
        })
        assert len(email_subscriptions) == expected_email_subscriptions, environment

        for subscription in email_subscriptions.values():
            parameter_logical_id = subscription['Properties']['Endpoint']['Ref']
            parameter = template.to_json()['Parameters'][parameter_logical_id]
            assert parameter['Type'] == 'AWS::SSM::Parameter::Value<String>'
            assert parameter['Default'] == '/insurancelake/dev/etl/failure-alert-email'


def test_failed_etl_notifications_reach_alert_email_and_successes_do_not(monkeypatch):
    template = Template.from_stack(make_step_functions_stack(monkeypatch))
    topics = template.find_resources('AWS::SNS::Topic')
    notification_topic_logical_id = [
        logical_id for logical_id, topic in topics.items()
        if topic['Properties'].get('TopicName') == 'dev-insurancelake-etl-notification-topic'
    ][0]
    alert_topic_logical_id = [
        logical_id for logical_id, topic in topics.items()
        if topic['Properties'].get('TopicName') == 'dev-insurancelake-etl-failure-alerts'
    ][0]

    # The state machine publishes status=FAILED or status=SUCCEEDED; only FAILED goes to the email
    template.has_resource_properties('AWS::SNS::Subscription', {
        'Protocol': 'email',
        'TopicArn': { 'Ref': notification_topic_logical_id },
        'FilterPolicy': { 'status': [ 'FAILED' ] },
    })
    # The failure alert topic email stays unfiltered, and the dependency Lambda still gets successes
    template.has_resource_properties('AWS::SNS::Subscription', {
        'Protocol': 'email',
        'TopicArn': { 'Ref': alert_topic_logical_id },
        'FilterPolicy': Match.absent(),
    })
    template.has_resource_properties('AWS::SNS::Subscription', {
        'Protocol': 'lambda',
        'TopicArn': { 'Ref': notification_topic_logical_id },
        'FilterPolicy': { 'status': [ 'SUCCEEDED' ] },
    })

    # One CloudFormation parameter for the address, shared by both email subscriptions
    ssm_parameters = [
        logical_id for logical_id, parameter in template.find_parameters('*').items()
        if parameter.get('Default') == '/insurancelake/dev/etl/failure-alert-email'
    ]
    assert len(ssm_parameters) == 1


def test_state_machine_publishes_status_attribute_used_by_email_filter(monkeypatch):
    template = Template.from_stack(make_step_functions_stack(monkeypatch))
    definition = json.dumps(list(template.find_resources('AWS::StepFunctions::StateMachine').values())[0])

    assert '\\"MessageAttributes\\":{\\"status\\":{\\"DataType\\":\\"String\\",\\"StringValue\\":\\"FAILED\\"}}' \
        in definition


def test_etl_notification_topic_policy_denies_publish_without_tls(monkeypatch):
    for environment in [DEV, TEST, PROD]:
        template = Template.from_stack(make_step_functions_stack(monkeypatch, environment))
        topics = template.find_resources('AWS::SNS::Topic')
        notification_topic_logical_id = [
            logical_id for logical_id, topic in topics.items()
            if topic['Properties'].get('TopicName') == f'{environment.lower()}-insurancelake-etl-notification-topic'
        ][0]

        template.has_resource_properties('AWS::SNS::TopicPolicy', {
            'Topics': [ { 'Ref': notification_topic_logical_id } ],
            'PolicyDocument': {
                'Statement': Match.array_with([
                    Match.object_like({
                        'Effect': 'Deny',
                        'Action': 'sns:Publish',
                        'Principal': '*',
                        'Condition': { 'Bool': { 'aws:SecureTransport': 'false' } },
                    }),
                ]),
            },
        })


def test_failure_alert_key_matches_configuration_constant():
    import lib.step_functions_stack as step_functions_stack
    assert step_functions_stack.FAILURE_ALERT_EMAIL_PARAMETER_KEY == configuration.FAILURE_ALERT_EMAIL_PARAMETER


def test_missing_failure_alert_key_warns_and_still_synthesizes(monkeypatch):
    # Simulates the full deployment guide step that copies the Infrastructure configuration.py,
    # which has no failure alert key
    import lib.step_functions_stack as step_functions_stack
    original = step_functions_stack.get_environment_configuration

    def configuration_without_failure_alert_key(environment, *args, **kwargs):
        mappings = dict(original(environment, *args, **kwargs))
        mappings.pop(configuration.FAILURE_ALERT_EMAIL_PARAMETER, None)
        return mappings

    monkeypatch.setattr(step_functions_stack, 'get_environment_configuration', configuration_without_failure_alert_key)
    stack = make_step_functions_stack(monkeypatch, DEV)
    template = Template.from_stack(stack)

    assert template.find_resources('AWS::SNS::Subscription', { 'Properties': { 'Protocol': 'email' } }) == {}
    template.resource_count_is('AWS::CloudWatch::Alarm', 3)
    warnings = Annotations.from_stack(stack).find_warning('*', Match.string_like_regexp('.*failure_alert_email_parameter is missing.*'))
    assert len(warnings) == 1


def test_explicitly_empty_failure_alert_parameter_does_not_warn(monkeypatch):
    stack = make_step_functions_stack(monkeypatch, TEST)

    warnings = Annotations.from_stack(stack).find_warning('*', Match.string_like_regexp('.*failure_alert_email_parameter.*'))
    assert warnings == []
