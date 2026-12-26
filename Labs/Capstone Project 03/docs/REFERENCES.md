# Official AWS references

The implementation uses AWS service documentation for deployment, scope, results, retry behavior and pricing. Consult current documentation before changing service configuration.

- [CloudTrail trails](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-concepts.html), [log file integrity validation](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-validation-intro.html)
- [Macie getting started](https://docs.aws.amazon.com/macie/latest/user/getting-started.html)
- [Macie custom data identifiers](https://docs.aws.amazon.com/macie/latest/user/custom-data-identifiers.html)
- [Macie discovery jobs](https://docs.aws.amazon.com/macie/latest/user/discovery-jobs.html)
- [Macie discovery results repository](https://docs.aws.amazon.com/macie/latest/user/discovery-results-repository-s3.html)
- [Macie discovery results](https://docs.aws.amazon.com/macie/latest/user/discovery-jobs-manage-results.html)
- [Macie GetFindings API](https://docs.aws.amazon.com/macie/latest/APIReference/findings-describe.html)
- [Macie classification job API](https://docs.aws.amazon.com/macie/latest/APIReference/jobs-jobid.html)
- [EventBridge Macie findings](https://docs.aws.amazon.com/macie/latest/user/findings-publish-event-schemas.html), [event patterns](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-event-patterns.html), [DLQs](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-rule-dlq.html)
- [Lambda with SQS](https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html), [event source configuration](https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.html)
- [S3 object tag access policies](https://docs.aws.amazon.com/AmazonS3/latest/userguide/tagging-and-policies.html)
- [CloudFormation change sets](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-cfn-updating-stacks-changesets.html), [DeletionPolicy](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-attribute-deletionpolicy.html)
- [GuardDuty Malware Protection for S3](https://docs.aws.amazon.com/guardduty/latest/ug/malware-protection-s3.html)
- [DynamoDB encryption at rest](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/EncryptionAtRest.html)
- [AWS pricing](https://aws.amazon.com/pricing/): [Macie](https://aws.amazon.com/macie/pricing/), [CloudTrail](https://aws.amazon.com/cloudtrail/pricing/), [S3](https://aws.amazon.com/s3/pricing/), [KMS](https://aws.amazon.com/kms/pricing/), [CloudWatch](https://aws.amazon.com/cloudwatch/pricing/), [Lambda](https://aws.amazon.com/lambda/pricing/), [SQS](https://aws.amazon.com/sqs/pricing/), [EventBridge](https://aws.amazon.com/eventbridge/pricing/), [DynamoDB](https://aws.amazon.com/dynamodb/pricing/), [SNS](https://aws.amazon.com/sns/pricing/)

- [API Gateway JWT authorizers](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html), [Cognito AdminGetUser](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_AdminGetUser.html), [Cognito AdminListGroupsForUser](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_AdminListGroupsForUser.html)
- [SNS Publish API](https://docs.aws.amazon.com/sns/latest/api/API_Publish.html), [SNS email subscriptions](https://docs.aws.amazon.com/sns/latest/dg/sns-email-notifications.html), [CloudWatch Logs Insights](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/AnalyzingLogData.html)
- [AWS architecture icons](https://aws.amazon.com/architecture/icons/) (provided archive); [pypdfium2](https://github.com/pypdfium2-team/pypdfium2) and [Pillow](https://python-pillow.org/) for synthetic original-page rendering.
