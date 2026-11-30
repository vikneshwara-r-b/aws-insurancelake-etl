# SPDX-License-Identifier: MIT-0
import aws_cdk as cdk
from constructs import Construct
import aws_cdk.aws_cloudwatch as cloudwatch
import aws_cdk.aws_cloudwatch_actions as cloudwatch_actions
import aws_cdk.aws_iam as iam
import aws_cdk.aws_kms as kms
import aws_cdk.aws_lambda as _lambda
import aws_cdk.aws_sns as sns
import aws_cdk.aws_sns_subscriptions as subscriptions
import aws_cdk.aws_sqs as sqs
import aws_cdk.aws_ssm as ssm


class FailureAlerting(Construct):
    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        target_environment: str,
        logical_id_prefix: str,
        resource_name_prefix: str,
        removal_policy: cdk.RemovalPolicy,
        alert_email_parameter_name: str = '',
    ):
        """Dead-letter queue, alarm and alert topic so that a failed ETL trigger reaches a person

        Creates a customer-managed KMS key used by both the queue and the topic. CloudWatch
        alarms can only publish to an encrypted SNS topic when the key policy allows
        cloudwatch.amazonaws.com to use the key, which is why the shared data lake key is
        not reused.

        Parameters
        ----------
        scope
            Parent of this construct, usually the Step Functions stack
        construct_id
            The construct ID of this construct
        target_environment
            The target environment, used in names and logical IDs
        logical_id_prefix
            Prefix for logical IDs
        resource_name_prefix
            Prefix for physical resource names
        removal_policy
            Removal policy for the key and the queue
        alert_email_parameter_name: optional
            Name of an SSM String parameter in the target account that holds the alert email
            address. CloudFormation reads it at deploy time, so manual and pipeline deploys use
            the same value and no address is stored in the repository or the template. If empty,
            the topic gets no email subscription.
        """
        super().__init__(scope, construct_id)

        stack = cdk.Stack.of(self)
        name_prefix = f'{target_environment.lower()}-{resource_name_prefix}'
        id_prefix = f'{target_environment}{logical_id_prefix}'
        self._name_prefix = name_prefix
        self._id_prefix = id_prefix
        self._alert_email_parameter_name = alert_email_parameter_name
        alarm_arn_pattern = f'arn:{stack.partition}:cloudwatch:{stack.region}:{stack.account}:alarm:*'

        self.key = kms.Key(
            self,
            f'{id_prefix}FailureAlertingKey',
            description='Encrypts the ETL trigger dead-letter queue and the ETL failure alert topic',
            alias=f'alias/{name_prefix}-etl-failure-alerting',
            enable_key_rotation=True,
            removal_policy=removal_policy,
        )
        # Required for CloudWatch alarms to publish to a topic encrypted with this key
        self.key.add_to_resource_policy(iam.PolicyStatement(
            sid='AllowCloudWatchAlarmsToUseKeyForAlertTopic',
            principals=[iam.ServicePrincipal('cloudwatch.amazonaws.com')],
            actions=[
                'kms:Decrypt',
                'kms:GenerateDataKey*',
            ],
            resources=['*'],
            conditions={
                'StringEquals': {'aws:SourceAccount': stack.account},
                'ArnLike': {'aws:SourceArn': alarm_arn_pattern},
            },
        ))

        self.trigger_dlq = sqs.Queue(
            self,
            f'{id_prefix}EtlTriggerDeadLetterQueue',
            queue_name=f'{name_prefix}-etl-trigger-dlq',
            encryption=sqs.QueueEncryption.KMS,
            encryption_master_key=self.key,
            enforce_ssl=True,
            retention_period=cdk.Duration.days(14),
            removal_policy=removal_policy,
        )

        self.alert_topic = sns.Topic(
            self,
            f'{id_prefix}EtlFailureAlertTopic',
            topic_name=f'{name_prefix}-etl-failure-alerts',
            display_name='InsuranceLake ETL Failure Alerts',
            master_key=self.key,
            enforce_ssl=True,
        )
        # The SSL policy replaces the default topic policy, so allow CloudWatch alarms explicitly
        self.alert_topic.add_to_resource_policy(iam.PolicyStatement(
            sid='AllowCloudWatchAlarmsToPublish',
            principals=[iam.ServicePrincipal('cloudwatch.amazonaws.com')],
            actions=['sns:Publish'],
            resources=[self.alert_topic.topic_arn],
            conditions={
                'StringEquals': {'aws:SourceAccount': stack.account},
            },
        ))

        self.trigger_dlq_alarm = cloudwatch.Alarm(
            self,
            f'{id_prefix}EtlTriggerDeadLetterQueueAlarm',
            alarm_name=f'{name_prefix}-etl-trigger-dlq-not-empty',
            alarm_description=(
                'An uploaded file could not start the ETL workflow after all retries. '
                'The S3 event is in the ETL trigger dead-letter queue; fix the cause, then replay it.'
            ),
            metric=self.trigger_dlq.metric_approximate_number_of_messages_visible(
                period=cdk.Duration.minutes(1),
                statistic=cloudwatch.Stats.MAXIMUM,
            ),
            threshold=0,
            comparison_operator=cloudwatch.ComparisonOperator.GREATER_THAN_THRESHOLD,
            evaluation_periods=1,
            datapoints_to_alarm=1,
            treat_missing_data=cloudwatch.TreatMissingData.NOT_BREACHING,
        )
        self.trigger_dlq_alarm.add_alarm_action(cloudwatch_actions.SnsAction(self.alert_topic))

        if alert_email_parameter_name:
            self.subscribe_alert_email(self.alert_topic)
        else:
            cdk.Annotations.of(self).add_info(
                'No failure alert email parameter configured; the failure alert topic has no email subscription.'
            )

    def subscribe_alert_email(self, topic: sns.ITopic, filter_policy: dict = None):
        """Subscribes the alert email address to a topic, if an address parameter is configured

        The address is read from the same SSM parameter at deploy time; CloudFormation gets one
        parameter for it however many topics are subscribed. Does nothing when no parameter name
        is configured (Test and Prod by default).

        Parameters
        ----------
        topic
            The topic to subscribe the alert email address to
        filter_policy: optional
            SNS subscription filter policy on message attributes; without one, every message is sent
        """
        if not self._alert_email_parameter_name:
            return
        alert_email = ssm.StringParameter.value_for_string_parameter(self, self._alert_email_parameter_name)
        topic.add_subscription(subscriptions.EmailSubscription(alert_email, filter_policy=filter_policy))

    def add_alarm(
        self,
        logical_id_suffix: str,
        alarm_name_suffix: str,
        alarm_description: str,
        metric: cloudwatch.IMetric,
        evaluation_periods: int = 1,
    ) -> cloudwatch.Alarm:
        """Alarms when the metric is at least 1 in any period of the window, and notifies the alert topic

        Missing data is not breaching, so periods without datapoints count as healthy.

        Parameters
        ----------
        logical_id_suffix
            Suffix for the alarm's logical ID
        alarm_name_suffix
            Suffix for the alarm name, after the environment and resource name prefix
        alarm_description
            What went wrong and what to do, shown in the alert email
        metric
            The metric to alarm on, with its period and statistic already set
        evaluation_periods: optional
            Number of periods in the evaluation window; one breaching period in the window is
            enough to alarm, and the alarm returns to OK only after a full window without one

        Returns
        -------
        cloudwatch.Alarm
            The alarm, with the alert topic as its alarm action
        """
        alarm = cloudwatch.Alarm(
            self,
            f'{self._id_prefix}{logical_id_suffix}',
            alarm_name=f'{self._name_prefix}-{alarm_name_suffix}',
            alarm_description=alarm_description,
            metric=metric,
            threshold=1,
            comparison_operator=cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD,
            evaluation_periods=evaluation_periods,
            datapoints_to_alarm=1,
            treat_missing_data=cloudwatch.TreatMissingData.NOT_BREACHING,
        )
        alarm.add_alarm_action(cloudwatch_actions.SnsAction(self.alert_topic))
        return alarm

    def grant_dlq_send(self, function: _lambda.IFunction):
        """Allows a Lambda function to write to the encrypted dead-letter queue

        CDK grants only sqs:SendMessage when a dead-letter queue is attached; writing to a
        queue encrypted with a customer-managed key also needs these KMS permissions.

        Parameters
        ----------
        function
            The Lambda function that uses the dead-letter queue
        """
        self.key.grant(function, 'kms:Decrypt', 'kms:GenerateDataKey')
