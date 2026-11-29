# Copyright Amazon.com and its affiliates; all rights reserved. This file is Amazon Web Services Content and may not be duplicated or distributed without permission.
# SPDX-License-Identifier: MIT-0
import pytest
import aws_cdk as cdk
import aws_cdk.aws_s3 as s3
from aws_cdk.assertions import Template, Match

import lib.tagging as tagging
from aws_cdk.assertions import Annotations
from lib.tagging import (
	COST_CENTER, TAG_ENVIRONMENT, TEAM, APPLICATION, OWNER, EXPIRES_ON
)
import lib.configuration as configuration
from lib.configuration import (
	ENVIRONMENT, DEPLOYMENT, DEV, PROD, TEST
)
from test.boto_mocking_helper import mock_boto3_client

test_environment = DEPLOYMENT
test_id_prefix = 'TestPrefix'
test_resource_prefix = 'testprefix'

def mock_get_all_configurations():
	return { test_environment: {
				ENVIRONMENT: test_environment
			}
		}

def mock_get_logical_id_prefix():
	return test_id_prefix

def mock_get_resource_name_prefix():
	return test_resource_prefix


def test_get_tag(monkeypatch):
	monkeypatch.setattr(tagging, 'get_all_configurations', mock_get_all_configurations)
	monkeypatch.setattr(tagging, 'get_logical_id_prefix', mock_get_logical_id_prefix)
	monkeypatch.setattr(tagging, 'get_resource_name_prefix', mock_get_resource_name_prefix)

	test_tags = tagging.get_tag(APPLICATION, test_environment)
	assert f'{test_id_prefix}Etl' in test_tags

	test_tags = tagging.get_tag(TAG_ENVIRONMENT, test_environment)
	assert test_environment in test_tags


def test_get_tag_missing_environment_error(monkeypatch):
	monkeypatch.setattr(tagging, 'get_all_configurations', mock_get_all_configurations)
	monkeypatch.setattr(tagging, 'get_logical_id_prefix', mock_get_logical_id_prefix)
	monkeypatch.setattr(tagging, 'get_resource_name_prefix', mock_get_resource_name_prefix)

	with pytest.raises(AttributeError) as e_info:
		tagging.get_tag(APPLICATION, 'BadEnvironment')

	assert e_info.match('not found in environment configurations'), \
		'Expected Attribute Error for missing environment not raised'


def test_tagging_stack_resource(monkeypatch):
	monkeypatch.setattr(tagging, 'get_all_configurations', mock_get_all_configurations)
	monkeypatch.setattr(tagging, 'get_logical_id_prefix', mock_get_logical_id_prefix)
	monkeypatch.setattr(tagging, 'get_resource_name_prefix', mock_get_resource_name_prefix)

	app = cdk.App()
	stack = cdk.Stack(app, 'StackForTests')
	s3.Bucket(stack, 'BucketForTests')
	tagging.tag(stack, test_environment)

	template = Template.from_stack(stack)
	template.has_resource_properties(
		'AWS::S3::Bucket',
		Match.object_like(
			{
				"Tags": [
					{
						"Key": f"{test_resource_prefix}:application",
						"Value": f"{test_id_prefix}Etl"
					},
					{
						"Key": f"{test_resource_prefix}:cost-center",
						"Value": f"{test_id_prefix}Etl"
					},
					{
						"Key": f"{test_resource_prefix}:environment",
						"Value": test_environment
					},
					{
						"Key": f"{test_resource_prefix}:team",
						"Value": f"{test_id_prefix}Admin"
					}
				]
			}
		)
	)


test_owner = 'TestPlatformEngineer'
test_expires_on = '2030-01-31'

def mock_get_all_configurations_with_owner_and_expiry():
	return { test_environment: {
				ENVIRONMENT: test_environment,
				configuration.TAG_OWNER: test_owner,
				configuration.TAG_EXPIRES_ON: test_expires_on,
			}
		}

def mock_get_all_configurations_with_empty_owner_and_expiry():
	return { test_environment: {
				ENVIRONMENT: test_environment,
				configuration.TAG_OWNER: '',
				configuration.TAG_EXPIRES_ON: '',
			}
		}

def make_tagged_bucket_stack(monkeypatch, get_all_configurations) -> cdk.Stack:
	monkeypatch.setattr(tagging, 'get_all_configurations', get_all_configurations)
	monkeypatch.setattr(tagging, 'get_logical_id_prefix', mock_get_logical_id_prefix)
	monkeypatch.setattr(tagging, 'get_resource_name_prefix', mock_get_resource_name_prefix)

	app = cdk.App()
	stack = cdk.Stack(app, 'StackForTests')
	s3.Bucket(stack, 'BucketForTests')
	tagging.tag(stack, test_environment)
	return stack


def test_get_owner_and_expires_on_tags_from_configuration(monkeypatch):
	monkeypatch.setattr(tagging, 'get_all_configurations', mock_get_all_configurations_with_owner_and_expiry)
	monkeypatch.setattr(tagging, 'get_logical_id_prefix', mock_get_logical_id_prefix)
	monkeypatch.setattr(tagging, 'get_resource_name_prefix', mock_get_resource_name_prefix)

	assert tagging.get_tag(OWNER, test_environment) == [ f'{test_resource_prefix}:owner', test_owner ]
	assert tagging.get_tag(EXPIRES_ON, test_environment) == [ f'{test_resource_prefix}:expires-on', test_expires_on ]


def test_tagging_stack_resource_with_owner_and_expires_on(monkeypatch):
	stack = make_tagged_bucket_stack(monkeypatch, mock_get_all_configurations_with_owner_and_expiry)

	template = Template.from_stack(stack)
	template.has_resource_properties(
		'AWS::S3::Bucket',
		{
			"Tags": [
				{ "Key": f"{test_resource_prefix}:application", "Value": f"{test_id_prefix}Etl" },
				{ "Key": f"{test_resource_prefix}:cost-center", "Value": f"{test_id_prefix}Etl" },
				{ "Key": f"{test_resource_prefix}:environment", "Value": test_environment },
				{ "Key": f"{test_resource_prefix}:expires-on", "Value": test_expires_on },
				{ "Key": f"{test_resource_prefix}:owner", "Value": test_owner },
				{ "Key": f"{test_resource_prefix}:team", "Value": f"{test_id_prefix}Admin" },
			]
		}
	)
	assert Annotations.from_stack(stack).find_warning('*', Match.any_value()) == []


def test_missing_owner_and_expires_on_warn_and_are_not_applied(monkeypatch):
	# Simulates a configuration.py copied from the Infrastructure repository, without the tag keys
	stack = make_tagged_bucket_stack(monkeypatch, mock_get_all_configurations)

	template = Template.from_stack(stack)
	tags = list(template.find_resources('AWS::S3::Bucket').values())[0]['Properties']['Tags']
	assert [ tag['Key'] for tag in tags ] == [
		f'{test_resource_prefix}:application',
		f'{test_resource_prefix}:cost-center',
		f'{test_resource_prefix}:environment',
		f'{test_resource_prefix}:team',
	]
	for configuration_key in [ configuration.TAG_OWNER, configuration.TAG_EXPIRES_ON ]:
		warnings = Annotations.from_stack(stack).find_warning(
			'*', Match.string_like_regexp(f'.*{configuration_key} is missing.*'))
		assert len(warnings) == 1, configuration_key


def test_empty_owner_and_expires_on_are_not_applied_without_warning(monkeypatch):
	stack = make_tagged_bucket_stack(monkeypatch, mock_get_all_configurations_with_empty_owner_and_expiry)

	template = Template.from_stack(stack)
	tags = list(template.find_resources('AWS::S3::Bucket').values())[0]['Properties']['Tags']
	assert f'{test_resource_prefix}:owner' not in [ tag['Key'] for tag in tags ]
	assert f'{test_resource_prefix}:expires-on' not in [ tag['Key'] for tag in tags ]
	assert Annotations.from_stack(stack).find_warning('*', Match.any_value()) == []


def test_tag_configuration_keys_match_configuration_constants():
	assert tagging.OWNER_CONFIGURATION_KEY == configuration.TAG_OWNER
	assert tagging.EXPIRES_ON_CONFIGURATION_KEY == configuration.TAG_EXPIRES_ON


def test_owner_and_expires_on_values_per_environment(monkeypatch):
	monkeypatch.setattr(configuration.boto3, 'client', mock_boto3_client)
	all_configurations = configuration.get_all_configurations()

	for environment in [ DEPLOYMENT, DEV, TEST, PROD ]:
		assert all_configurations[environment][configuration.TAG_OWNER] == 'InsuranceLakePlatformEngineer', environment
	assert all_configurations[DEV][configuration.TAG_EXPIRES_ON] == '2026-12-31'
	for environment in [ DEPLOYMENT, TEST, PROD ]:
		assert all_configurations[environment][configuration.TAG_EXPIRES_ON] == 'never', environment
