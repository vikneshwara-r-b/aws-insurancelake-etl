# SPDX-License-Identifier: MIT-0
import aws_cdk as cdk
from aws_cdk.assertions import Template, Match
import aws_cdk.aws_cloudwatch as cloudwatch
import aws_cdk.aws_lambda as _lambda
import aws_cdk.aws_sns as sns

from lib.failure_alerting import FailureAlerting

# SSM parameter name only; the address itself lives in the target account, never in the repository
test_alert_email_parameter_name = '/insurancelake/dev/etl/failure-alert-email'


def make_stack(alert_email_parameter_name: str = ''):
    app = cdk.App()
    stack = cdk.Stack(app, 'FailureAlertingTestStack')
    failure_alerting = FailureAlerting(
        stack,
        'FailureAlerting',
        target_environment='Dev',
        logical_id_prefix='InsuranceLake',
        resource_name_prefix='insurancelake',
        removal_policy=cdk.RemovalPolicy.DESTROY,
        alert_email_parameter_name=alert_email_parameter_name,
    )
    return stack, failure_alerting


def get_att_arn(stack: cdk.Stack, construct) -> dict:
    return { 'Fn::GetAtt': [ stack.get_logical_id(construct.node.default_child), 'Arn' ] }


def test_dead_letter_queue_is_encrypted_with_own_key_and_keeps_messages_14_days():
    stack, failure_alerting = make_stack()
    template = Template.from_stack(stack)

    template.resource_count_is('AWS::SQS::Queue', 1)
    template.has_resource_properties('AWS::SQS::Queue', {
        'QueueName': 'dev-insurancelake-etl-trigger-dlq',
        'MessageRetentionPeriod': 14 * 24 * 60 * 60,
        'KmsMasterKeyId': get_att_arn(stack, failure_alerting.key),
    })


def test_dead_letter_queue_policy_denies_requests_without_ssl():
    stack, _ = make_stack()
    template = Template.from_stack(stack)

    template.has_resource_properties('AWS::SQS::QueuePolicy', {
        'PolicyDocument': {
            'Statement': Match.array_with([
                Match.object_like({
                    'Effect': 'Deny',
                    'Action': 'sqs:*',
                    'Condition': { 'Bool': { 'aws:SecureTransport': 'false' } },
                }),
            ]),
        },
    })


def test_key_has_rotation_and_allows_cloudwatch_alarms():
    stack, _ = make_stack()
    template = Template.from_stack(stack)

    template.resource_count_is('AWS::KMS::Key', 1)
    template.has_resource_properties('AWS::KMS::Key', {
        'EnableKeyRotation': True,
        'KeyPolicy': {
            'Statement': Match.array_with([
                Match.object_like({
                    'Sid': 'AllowCloudWatchAlarmsToUseKeyForAlertTopic',
                    'Effect': 'Allow',
                    'Principal': { 'Service': 'cloudwatch.amazonaws.com' },
                    'Action': [ 'kms:Decrypt', 'kms:GenerateDataKey*' ],
                    'Condition': {
                        'StringEquals': { 'aws:SourceAccount': { 'Ref': 'AWS::AccountId' } },
                        'ArnLike': { 'aws:SourceArn': Match.any_value() },
                    },
                }),
            ]),
        },
    })


def test_alert_topic_uses_own_key():
    stack, failure_alerting = make_stack()
    template = Template.from_stack(stack)

    template.resource_count_is('AWS::SNS::Topic', 1)
    template.has_resource_properties('AWS::SNS::Topic', {
        'TopicName': 'dev-insurancelake-etl-failure-alerts',
        'KmsMasterKeyId': get_att_arn(stack, failure_alerting.key),
    })


def test_alert_topic_policy_has_ssl_deny_and_cloudwatch_allow():
    stack, _ = make_stack()
    template = Template.from_stack(stack)

    template.resource_count_is('AWS::SNS::TopicPolicy', 1)
    template.has_resource_properties('AWS::SNS::TopicPolicy', {
        'PolicyDocument': {
            'Statement': Match.array_with([
                Match.object_like({
                    'Effect': 'Deny',
                    'Action': 'sns:Publish',
                    'Condition': { 'Bool': { 'aws:SecureTransport': 'false' } },
                }),
                Match.object_like({
                    'Sid': 'AllowCloudWatchAlarmsToPublish',
                    'Effect': 'Allow',
                    'Action': 'sns:Publish',
                    'Principal': { 'Service': 'cloudwatch.amazonaws.com' },
                    'Condition': { 'StringEquals': { 'aws:SourceAccount': { 'Ref': 'AWS::AccountId' } } },
                }),
            ]),
        },
    })


def test_alarm_fires_on_any_visible_message_and_notifies_alert_topic():
    stack, failure_alerting = make_stack()
    template = Template.from_stack(stack)

    template.resource_count_is('AWS::CloudWatch::Alarm', 1)
    template.has_resource_properties('AWS::CloudWatch::Alarm', {
        'AlarmName': 'dev-insurancelake-etl-trigger-dlq-not-empty',
        'Namespace': 'AWS/SQS',
        'MetricName': 'ApproximateNumberOfMessagesVisible',
        'Dimensions': [ {
            'Name': 'QueueName',
            'Value': { 'Fn::GetAtt': [ stack.get_logical_id(failure_alerting.trigger_dlq.node.default_child), 'QueueName' ] },
        } ],
        'Statistic': 'Maximum',
        'Period': 60,
        'EvaluationPeriods': 1,
        'DatapointsToAlarm': 1,
        'Threshold': 0,
        'ComparisonOperator': 'GreaterThanThreshold',
        'TreatMissingData': 'notBreaching',
        'AlarmActions': [ { 'Ref': stack.get_logical_id(failure_alerting.alert_topic.node.default_child) } ],
    })


def test_add_alarm_fires_on_one_datapoint_in_window_and_notifies_alert_topic():
    stack, failure_alerting = make_stack()
    metric = cloudwatch.Metric(
        namespace='Test/Namespace',
        metric_name='TestErrors',
        period=cdk.Duration.minutes(1),
        statistic=cloudwatch.Stats.SUM,
    )
    failure_alerting.add_alarm(
        logical_id_suffix='TestAlarm',
        alarm_name_suffix='test-errors',
        alarm_description='Test alarm',
        metric=metric,
        evaluation_periods=5,
    )
    template = Template.from_stack(stack)

    template.resource_count_is('AWS::CloudWatch::Alarm', 2)
    template.has_resource_properties('AWS::CloudWatch::Alarm', {
        'AlarmName': 'dev-insurancelake-test-errors',
        'AlarmDescription': 'Test alarm',
        'Namespace': 'Test/Namespace',
        'MetricName': 'TestErrors',
        'Statistic': 'Sum',
        'Period': 60,
        'EvaluationPeriods': 5,
        'DatapointsToAlarm': 1,
        'Threshold': 1,
        'ComparisonOperator': 'GreaterThanOrEqualToThreshold',
        'TreatMissingData': 'notBreaching',
        'AlarmActions': [ { 'Ref': stack.get_logical_id(failure_alerting.alert_topic.node.default_child) } ],
    })


def test_no_email_subscription_without_parameter_name():
    stack, _ = make_stack()
    template = Template.from_stack(stack)

    template.resource_count_is('AWS::SNS::Subscription', 0)


def test_email_subscription_reads_address_from_ssm_at_deploy_time():
    stack, failure_alerting = make_stack(test_alert_email_parameter_name)
    template = Template.from_stack(stack)

    ssm_parameters = {
        logical_id: parameter for logical_id, parameter in template.find_parameters('*').items()
        if parameter.get('Default') == test_alert_email_parameter_name
    }
    assert len(ssm_parameters) == 1, 'Expected one CloudFormation parameter for the alert email SSM parameter'
    parameter_logical_id, parameter = list(ssm_parameters.items())[0]
    assert parameter['Type'] == 'AWS::SSM::Parameter::Value<String>'

    template.resource_count_is('AWS::SNS::Subscription', 1)
    template.has_resource_properties('AWS::SNS::Subscription', {
        'Protocol': 'email',
        'Endpoint': { 'Ref': parameter_logical_id },
        'TopicArn': { 'Ref': stack.get_logical_id(failure_alerting.alert_topic.node.default_child) },
    })


def test_subscribe_alert_email_adds_filtered_subscription_with_one_ssm_parameter():
    stack, failure_alerting = make_stack(test_alert_email_parameter_name)
    other_topic = sns.Topic(stack, 'OtherTopic')
    failure_alerting.subscribe_alert_email(
        other_topic,
        filter_policy={ 'status': sns.SubscriptionFilter.string_filter(allowlist=['FAILED']) },
    )
    template = Template.from_stack(stack)

    ssm_parameters = [
        logical_id for logical_id, parameter in template.find_parameters('*').items()
        if parameter.get('Default') == test_alert_email_parameter_name
    ]
    assert len(ssm_parameters) == 1, 'Both subscriptions should share one CloudFormation parameter'

    template.resource_count_is('AWS::SNS::Subscription', 2)
    template.has_resource_properties('AWS::SNS::Subscription', {
        'Protocol': 'email',
        'Endpoint': { 'Ref': ssm_parameters[0] },
        'TopicArn': { 'Ref': stack.get_logical_id(other_topic.node.default_child) },
        'FilterPolicy': { 'status': [ 'FAILED' ] },
    })


def test_subscribe_alert_email_does_nothing_without_parameter_name():
    stack, failure_alerting = make_stack()
    other_topic = sns.Topic(stack, 'OtherTopic')
    failure_alerting.subscribe_alert_email(other_topic)
    template = Template.from_stack(stack)

    template.resource_count_is('AWS::SNS::Subscription', 0)


def test_grant_dlq_send_adds_kms_permissions_for_encrypted_queue():
    stack, failure_alerting = make_stack()
    function = _lambda.Function(
        stack,
        'TestFunction',
        runtime=_lambda.Runtime.PYTHON_3_14,
        handler='index.handler',
        code=_lambda.Code.from_inline('def handler(event, context): pass'),
        dead_letter_queue=failure_alerting.trigger_dlq,
    )
    failure_alerting.grant_dlq_send(function)
    template = Template.from_stack(stack)

    template.has_resource_properties('AWS::IAM::Policy', {
        'PolicyDocument': {
            'Statement': Match.array_with([
                Match.object_like({
                    'Effect': 'Allow',
                    'Action': 'sqs:SendMessage',
                    'Resource': get_att_arn(stack, failure_alerting.trigger_dlq),
                }),
                Match.object_like({
                    'Effect': 'Allow',
                    'Action': [ 'kms:Decrypt', 'kms:GenerateDataKey' ],
                    'Resource': get_att_arn(stack, failure_alerting.key),
                }),
            ]),
        },
    })
