# Selected Infrastructure as Code examples

The public portfolio contains two sanitized CloudFormation examples to illustrate architectural decisions. They are newly authored, independent excerpts, not copies of the full deployment templates or a reproducible installation of Sentinel.

| Example | Pattern demonstrated |
|---|---|
| [Security foundation](examples/security-foundation.example.yaml) | Private, versioned, encrypted S3 storage; TLS enforcement; independently retained DynamoDB policy storage. |
| [Security monitoring](examples/security-monitoring.example.yaml) | Scoped Macie finding matching using account, region, bucket and prefix; exact-topic SNS publish permission. The example rule is disabled. |

The examples omit the actual stack names, resource names, deployment locations, application source, full IAM roles and policies, real event-target configuration, native rendering package, scripts and operational configuration. The example table's key is simplified and the example event target differs from the private deployment. These examples have been checked locally as YAML and reviewed for the intended patterns, not deployed to AWS. Do not apply them against the live environment; they are not a replacement for the original deployment artifacts.

The full source, templates, scripts and validation records belong to the separate private engineering archive. Keeping an archive private is a deliberate publication decision, not a claim that hiding IaC alone makes a system secure.

Official AWS references: [CloudFormation template anatomy](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/template-anatomy.html), [S3 bucket resource](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-s3-bucket.html), [DynamoDB table resource](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-dynamodb-table.html), [EventBridge rule resource](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-events-rule.html), [IAM policy resource](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-iam-policy.html).
