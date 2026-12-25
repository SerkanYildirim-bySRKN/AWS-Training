# DocFlow Enterprise — illustrated deployment and validation

[Project overview](../README.md) · [Architecture guide](ARCHITECTURE.md) · [Test results](TESTING.md) · [Evidence index](EVIDENCE.md)

This is the complete chronological engineering record and reproducible deployment runbook. The commands show how to reproduce the work; the screenshots and recordings show the actual AWS deployment and tests performed on December 25, 2026 in **us-east-1**. Each action is followed by its corresponding observed result. Figure captions identify what was verified; the original sanitized image opens when clicked.

The three templates are successive versions of **one CloudFormation stack, `docflow-enterprise`**. Complete the foundation tests before the security upgrade, and complete the security tests before adding the employee portal. Existing final deployments must not be downgraded to reproduce historical fault tests.

## Contents

- [Foundation deployment and clean processing](#foundation-deployment-and-clean-processing)
- [Failure handling and recovery](#failure-handling-and-recovery)
- [GuardDuty malware protection](#guardduty-malware-protection)
- [Employee portal deployment](#employee-portal-deployment)
- [Employee document processing](#employee-document-processing)
- [Employee ownership isolation](#employee-ownership-isolation)
- [Monitoring and operational verification](#monitoring-and-operational-verification)
- [Completion and cleanup](#completion-and-cleanup)

## Foundation deployment and clean processing

The foundation establishes the IAM-authenticated API, private S3 storage, DynamoDB document state, SQS intake and DLQ, dispatcher and worker Lambda functions, Step Functions workflow, Textract processing, CloudWatch and SNS.

### Prepare CloudShell and validate the template

**Prerequisites:** Use a dedicated authorized AWS sandbox, AWS CloudShell in us-east-1, AWS CLI v2 and Python 3 with the AWS SDK. You need permissions for the project services and CloudFormation to create scoped IAM roles. Check billing and configure a budget. Do not publish account IDs, live endpoints, passwords, presigned URLs or session tokens.

Extract the package, then put the project directory (the folder containing `infrastructure/` and `application/`) in CloudShell. Use the actual directory rather than the example path below. The deployment scripts expect the three directory versions included in this package.

```bash
cd ~/capstone02  # replace with your actual extracted project directory
export PROJECT_DIR="$PWD"
export AWS_DEFAULT_REGION=us-east-1
cd "$PROJECT_DIR/infrastructure/docflow-enterprise"

aws sts get-caller-identity --query Arn --output text
python3 -c 'import boto3, botocore; print("AWS SDK: OK")'
aws cloudformation validate-template --template-body file://template.yaml
```

Review the identity output privately and verify the template is valid before provisioning.

<p align="center">
  <a href="../evidence/screenshots/01-foundation-template-validation.webp"><img src="../evidence/screenshots/01-foundation-template-validation.webp" alt="CloudShell template and preflight validation." width="880"></a>
</p>
<p><sub><strong>Screenshot 01:</strong> CloudShell template and preflight validation.</sub></p>

### Deploy the foundation stack

Use the corrected, supplied template. Both controlled-fault switches must initially be false.

```bash
aws cloudformation deploy \
    --template-file template.yaml \
    --stack-name docflow-enterprise \
    --region us-east-1 \
    --capabilities CAPABILITY_IAM \
    --parameter-overrides DeploymentName=docflow-enterprise \
      InjectDispatcherFailure=false InjectWorkflowFailure=false \
    --tags Project=DocFlow-Enterprise Capstone=02 Environment=portfolio ManagedBy=CloudFormation
```

**Historical troubleshooting:** The first attempt rolled back. The captured rollback is retained because it was part of the real deployment. The corrected template was then deployed successfully. If your own new stack rolls back, inspect its CloudFormation Events and root cause before deleting only that failed project stack and rerunning. Do not treat a failed stack as a working environment.

<p align="center">
  <a href="../evidence/screenshots/01-foundation-first-deployment-rollback.webp"><img src="../evidence/screenshots/01-foundation-first-deployment-rollback.webp" alt="Initial deployment rolled back; corrected before redeployment." width="880"></a>
</p>
<p><sub><strong>Screenshot 02:</strong> Initial deployment rolled back; corrected before redeployment.</sub></p>

The next capture records the deployment command used for the corrected stack.

<p align="center">
  <a href="../evidence/screenshots/01-foundation-deploy-foundation.webp"><img src="../evidence/screenshots/01-foundation-deploy-foundation.webp" alt="CloudFormation deploy command." width="872"></a>
</p>
<p><sub><strong>Screenshot 03:</strong> CloudFormation deploy command.</sub></p>

Confirm CloudFormation has completed, then inspect **Resources** and **Outputs**.

```bash
aws cloudformation describe-stacks --stack-name docflow-enterprise \
    --query 'Stacks[0].StackStatus' --output text
```

Expected: `CREATE_COMPLETE` or `UPDATE_COMPLETE`, depending on whether this was a create or an update. The signed CLI client discovers the API endpoint from the stack outputs automatically.

<p align="center">
  <a href="../evidence/screenshots/01-foundation-foundation-resources.webp"><img src="../evidence/screenshots/01-foundation-foundation-resources.webp" alt="Successful stack resource creation." width="880"></a>
</p>
<p><sub><strong>Screenshot 04:</strong> Successful stack resource creation.</sub></p>

### F01 and F02: API authorization and purchase order

First prove that the foundation API does not accept an unsigned submission. Use the same IAM-authenticated CloudShell client for the legitimate document upload.

```bash
python3 scripts/docflow.py unsigned
python3 scripts/docflow.py submit "$PROJECT_DIR/application/aits-demo-documents/purchase-order.pdf"
```

Expected: unsigned request rejected; the signed request creates a document record and an S3 upload returning HTTP 204. Capture the returned `documentId`; the temporary upload authorization expires in 300 seconds. Supported input extensions are PDF, PNG and JPEG (up to 10 MiB).

<p align="center">
  <a href="../evidence/screenshots/01-foundation-unsigned-and-upload.webp"><img src="../evidence/screenshots/01-foundation-unsigned-and-upload.webp" alt="Unsigned access rejected; signed upload accepted." width="880"></a>
</p>
<p><sub><strong>Screenshot 05:</strong> Unsigned access rejected; signed upload accepted.</sub></p>

Use the actual ID from your submission below. Every subsequent ID variable in this guide must similarly be set to its own returned value.

```bash
DOC_ID='REPLACE_WITH_DOCUMENT_ID'
python3 scripts/docflow.py wait "$DOC_ID"
python3 scripts/docflow.py result "$DOC_ID"
```

The workflow completed the two-page purchase order. The result command retrieves extracted page/line data and confidence values without printing the signed result URL.

<p align="center">
  <a href="../evidence/screenshots/01-foundation-purchase-order-completed.webp"><img src="../evidence/screenshots/01-foundation-purchase-order-completed.webp" alt="Purchase order completed." width="617"></a>
</p>
<p><sub><strong>Screenshot 06:</strong> Purchase order completed.</sub></p>

Review the extracted contents instead of relying only on the terminal status.

<p align="center">
  <a href="../evidence/screenshots/01-foundation-purchase-order-text.webp"><img src="../evidence/screenshots/01-foundation-purchase-order-text.webp" alt="Extracted purchase-order text." width="759"></a>
</p>
<p><sub><strong>Screenshot 07:</strong> Extracted purchase-order text.</sub></p>

**Verified:** unsigned access denied (403); the signed upload and asynchronous text extraction succeeded (2 pages, 90 lines).

### F03: JPEG receipt processing

Repeat the supported-image workflow with the synthetic receipt to test input beyond PDF.

```bash
python3 scripts/docflow.py submit "$PROJECT_DIR/application/aits-demo-documents/expense-receipt.jpg"
```

<p align="center">
  <a href="../evidence/screenshots/01-foundation-receipt-submission.webp"><img src="../evidence/screenshots/01-foundation-receipt-submission.webp" alt="JPEG submission." width="880"></a>
</p>
<p><sub><strong>Screenshot 08:</strong> JPEG submission.</sub></p>

```bash
RECEIPT_ID='REPLACE_WITH_RECEIPT_DOCUMENT_ID'
python3 scripts/docflow.py wait "$RECEIPT_ID"
python3 scripts/docflow.py result "$RECEIPT_ID"
```

<p align="center">
  <a href="../evidence/screenshots/01-foundation-receipt-completed.webp"><img src="../evidence/screenshots/01-foundation-receipt-completed.webp" alt="JPEG processing completed." width="621"></a>
</p>
<p><sub><strong>Screenshot 09:</strong> JPEG processing completed.</sub></p>

<p align="center">
  <a href="../evidence/screenshots/01-foundation-receipt-text.webp"><img src="../evidence/screenshots/01-foundation-receipt-text.webp" alt="Extracted receipt text." width="725"></a>
</p>
<p><sub><strong>Screenshot 10:</strong> Extracted receipt text.</sub></p>

**Verified:** JPEG processed successfully, with one page and 31 extracted lines.

### Configure SNS alert delivery

The following failure tests need a confirmed notification subscription. Open **Amazon SNS → Topics**, select `docflow-enterprise-alerts` and create an Email subscription. The stack also accepts an optional `AlertEmail` parameter; the live test configured the subscription in the console. Use an email address you control privately rather than adding it to committed code.

<p align="center">
  <a href="../evidence/screenshots/01-foundation-sns-topic.webp"><img src="../evidence/screenshots/01-foundation-sns-topic.webp" alt="SNS alerts topic." width="880"></a>
</p>
<p><sub><strong>Screenshot 11:</strong> SNS alerts topic.</sub></p>

Select **Email** as the protocol and enter your own authorized address.

<p align="center">
  <a href="../evidence/screenshots/01-foundation-sns-subscription.webp"><img src="../evidence/screenshots/01-foundation-sns-subscription.webp" alt="Email subscription configuration." width="880"></a>
</p>
<p><sub><strong>Screenshot 12:</strong> Email subscription configuration.</sub></p>

Confirm the subscription using the private email. Do not share its confirmation or unsubscribe links.

<p align="center">
  <a href="../evidence/screenshots/01-foundation-sns-confirmed.webp"><img src="../evidence/screenshots/01-foundation-sns-confirmed.webp" alt="Subscription confirmation." width="713"></a>
</p>
<p><sub><strong>Screenshot 13:</strong> Subscription confirmation.</sub></p>

**Checkpoint:** foundation stack exists, normal documents succeed, and the alert channel is confirmed. Continue with controlled failures using the foundation directory only.

---

## Failure handling and recovery

The following tests distinguish an invalid document (not retryable), a recoverable workflow failure (application retry), and a dispatcher failure (SQS retries and dead-letter redrive). The failures are scoped to this project and were intentionally triggered in an isolated sandbox.

### F04: Invalid document validation

Submit the included malformed PDF. It is a synthetic invalid input, not malware.

```bash
python3 scripts/docflow.py submit "$PROJECT_DIR/application/aits-demo-documents/invalid-document.pdf"
BAD_ID='REPLACE_WITH_INVALID_DOCUMENT_ID'
python3 scripts/docflow.py wait "$BAD_ID"
```

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-invalid-submission.webp"><img src="../evidence/screenshots/02-failure-recovery-invalid-submission.webp" alt="Invalid PDF submitted." width="880"></a>
</p>
<p><sub><strong>Screenshot 14:</strong> Invalid PDF submitted.</sub></p>

The application reached a terminal FAILED state with `ValidationFailure`, at `VALIDATE_OR_START`, with retry disabled.

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-invalid-failed.webp"><img src="../evidence/screenshots/02-failure-recovery-invalid-failed.webp" alt="Invalid PDF: validation failure." width="880"></a>
</p>
<p><sub><strong>Screenshot 15:</strong> Invalid PDF: validation failure.</sub></p>

The dedicated SNS notification identifies the application failure and contains the matching document details.

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-invalid-sns.webp"><img src="../evidence/screenshots/02-failure-recovery-invalid-sns.webp" alt="Document processing failure notification." width="880"></a>
</p>
<p><sub><strong>Screenshot 16:</strong> Document processing failure notification.</sub></p>

The general CloudWatch workflow alarm is separate from the application notification. It reflects the state machine failure metric.

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-invalid-alarm.webp"><img src="../evidence/screenshots/02-failure-recovery-invalid-alarm.webp" alt="Workflow failure CloudWatch alarm." width="880"></a>
</p>
<p><sub><strong>Screenshot 17:</strong> Workflow failure CloudWatch alarm.</sub></p>

Attempting to retry the same malformed document should be rejected. Submit a corrected document instead of retrying non-retryable content.

```bash
python3 scripts/docflow.py retry "$BAD_ID"
```

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-invalid-retry-rejected.webp"><img src="../evidence/screenshots/02-failure-recovery-invalid-retry-rejected.webp" alt="Non-retryable input rejected." width="596"></a>
</p>
<p><sub><strong>Screenshot 18:</strong> Non-retryable input rejected.</sub></p>

**Verified:** malformed input fails deterministically; the non-retryable record cannot be retried, and the alerts were received.

### F05: Controlled workflow fault and application retry

> [!WARNING]
> Use the foundation checkpoint only. Stop other submissions, confirm no running workflows or queued messages, and restore both fault switches to false after each test. Do not run historical templates over the final portal stack.

The injection flags are CloudFormation parameters that set the deployed Lambda functions' environment configuration. They are not Lambda CLI commands and do not simulate a real AWS infrastructure outage. Enable the workflow fault only.

```bash
aws cloudformation deploy --template-file template.yaml \
    --stack-name docflow-enterprise --region us-east-1 --capabilities CAPABILITY_IAM \
    --parameter-overrides InjectWorkflowFailure=true InjectDispatcherFailure=false
python3 scripts/docflow.py submit "$PROJECT_DIR/application/aits-demo-documents/cloud-change-request.pdf"
FAIL_ID='REPLACE_WITH_CHANGE_REQUEST_ID'
python3 scripts/docflow.py wait "$FAIL_ID"
```

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-workflow-injection.webp"><img src="../evidence/screenshots/02-failure-recovery-workflow-injection.webp" alt="Controlled workflow fault enabled via CloudFormation." width="663"></a>
</p>
<p><sub><strong>Screenshot 19:</strong> Controlled workflow fault enabled via CloudFormation.</sub></p>

The failure path is now deliberate: `InjectedFailure` at `VALIDATE_OR_START`, `retryable: true`. It differs from the earlier invalid PDF because the fault can be removed without replacing the stored source document.

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-injected-workflow-failure.webp"><img src="../evidence/screenshots/02-failure-recovery-injected-workflow-failure.webp" alt="Retryable InjectedFailure." width="641"></a>
</p>
<p><sub><strong>Screenshot 20:</strong> Retryable InjectedFailure.</sub></p>

The application reported the injected failure through SNS, and the CloudWatch failure alarm also alerted.

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-injected-failure-sns.webp"><img src="../evidence/screenshots/02-failure-recovery-injected-failure-sns.webp" alt="Retryable injected failure SNS." width="880"></a>
</p>
<p><sub><strong>Screenshot 21:</strong> Retryable injected failure SNS.</sub></p>

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-injected-failure-alarm.webp"><img src="../evidence/screenshots/02-failure-recovery-injected-failure-alarm.webp" alt="Workflow failure alarm." width="880"></a>
</p>
<p><sub><strong>Screenshot 22:</strong> Workflow failure alarm.</sub></p>

In **Step Functions → State machines → docflow-enterprise-workflow → Executions**, inspect the failed execution and retry/failure path.

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-failed-execution.webp"><img src="../evidence/screenshots/02-failure-recovery-failed-execution.webp" alt="Step Functions execution history." width="880"></a>
</p>
<p><sub><strong>Screenshot 23:</strong> Step Functions execution history.</sub></p>

Remove the injected fault, then request a new application attempt for the **same** document ID. The `--attempt 2` wait avoids returning the previous terminal failure prematurely.

```bash
aws cloudformation deploy --template-file template.yaml \
    --stack-name docflow-enterprise --region us-east-1 --capabilities CAPABILITY_IAM \
    --parameter-overrides InjectWorkflowFailure=false InjectDispatcherFailure=false
python3 scripts/docflow.py retry "$FAIL_ID"
python3 scripts/docflow.py wait "$FAIL_ID" --attempt 2
```

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-retry-success.webp"><img src="../evidence/screenshots/02-failure-recovery-retry-success.webp" alt="Same document completes on attempt two." width="880"></a>
</p>
<p><sub><strong>Screenshot 24:</strong> Same document completes on attempt two.</sub></p>

**Verified:** the same record completed on attempt 2. This is application-level retry, not SQS redrive.

### F06: Controlled dispatcher fault and DLQ redrive

A dispatcher fault occurs earlier than the workflow fault: the SQS event cannot be dispatched to Step Functions. This proves the durable intake and recovery design without changing the application document.

Enable the dispatcher fault only, and submit the service invoice.

```bash
aws cloudformation deploy --template-file template.yaml \
    --stack-name docflow-enterprise --region us-east-1 --capabilities CAPABILITY_IAM \
    --parameter-overrides InjectWorkflowFailure=false InjectDispatcherFailure=true
python3 scripts/docflow.py submit "$PROJECT_DIR/application/aits-demo-documents/service-invoice.pdf"
INVOICE_ID='REPLACE_WITH_SERVICE_INVOICE_ID'
QUEUE_URL=$(aws sqs get-queue-url --queue-name docflow-enterprise-intake --query QueueUrl --output text)
DLQ_URL=$(aws sqs get-queue-url --queue-name docflow-enterprise-intake-dlq --query QueueUrl --output text)
```

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-dispatcher-injection.webp"><img src="../evidence/screenshots/02-failure-recovery-dispatcher-injection.webp" alt="Dispatcher fault enabled and invoice submitted." width="880"></a>
</p>
<p><sub><strong>Screenshot 25:</strong> Dispatcher fault enabled and invoice submitted.</sub></p>

**Observe the message lifecycle.** The source queue has a 90-second visibility timeout and a redrive policy with five receives. While a message is being processed by a consumer, it may be in flight (not visible); a temporarily empty DLQ is normal and does not mean the fault test failed.

```bash
aws sqs get-queue-attributes --queue-url "$DLQ_URL" \
    --attribute-names ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible
```

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-initial-empty-dlq.webp"><img src="../evidence/screenshots/02-failure-recovery-initial-empty-dlq.webp" alt="DLQ initially empty before receive-count exhaustion." width="694"></a>
</p>
<p><sub><strong>Screenshot 26:</strong> DLQ initially empty before receive-count exhaustion.</sub></p>

Inspect the source queue rather than manually receiving messages to check them.

```bash
aws sqs get-queue-attributes --queue-url "$QUEUE_URL" \
    --attribute-names ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible
```

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-source-inflight.webp"><img src="../evidence/screenshots/02-failure-recovery-source-inflight.webp" alt="Intake message in flight, not available." width="649"></a>
</p>
<p><sub><strong>Screenshot 27:</strong> Intake message in flight, not available.</sub></p>

In **Amazon SQS → Queues → docflow-enterprise-intake**, the console confirms the in-flight message.

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-source-inflight-console.webp"><img src="../evidence/screenshots/02-failure-recovery-source-inflight-console.webp" alt="Intake queue in-flight message in console." width="880"></a>
</p>
<p><sub><strong>Screenshot 28:</strong> Intake queue in-flight message in console.</sub></p>

The message becomes eligible for redelivery after the visibility timeout. Wait for the configured receive threshold and check again; SQS queue counts are approximate. The live test eventually showed one available message in the DLQ.

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-dlq-visible-console.webp"><img src="../evidence/screenshots/02-failure-recovery-dlq-visible-console.webp" alt="Dead-letter queue shows a visible message." width="880"></a>
</p>
<p><sub><strong>Screenshot 29:</strong> Dead-letter queue shows a visible message.</sub></p>

```bash
aws sqs get-queue-attributes --queue-url "$DLQ_URL" \
    --attribute-names ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible
```

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-dlq-visible-cli.webp"><img src="../evidence/screenshots/02-failure-recovery-dlq-visible-cli.webp" alt="DLQ visible count one." width="880"></a>
</p>
<p><sub><strong>Screenshot 30:</strong> DLQ visible count one.</sub></p>

This availability triggered the CloudWatch DLQ alarm and SNS email.

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-dlq-alarm.webp"><img src="../evidence/screenshots/02-failure-recovery-dlq-alarm.webp" alt="DLQ alarm email." width="880"></a>
</p>
<p><sub><strong>Screenshot 31:</strong> DLQ alarm email.</sub></p>

**Repair and redrive.** Disable both fault switches before moving the message back. Resolve the source and DLQ ARNs from your own queue URLs.

```bash
aws cloudformation deploy --template-file template.yaml \
    --stack-name docflow-enterprise --region us-east-1 --capabilities CAPABILITY_IAM \
    --parameter-overrides InjectWorkflowFailure=false InjectDispatcherFailure=false
DLQ_ARN=$(aws sqs get-queue-attributes --queue-url "$DLQ_URL" \
    --attribute-names QueueArn --query Attributes.QueueArn --output text)
QUEUE_ARN=$(aws sqs get-queue-attributes --queue-url "$QUEUE_URL" \
    --attribute-names QueueArn --query Attributes.QueueArn --output text)
aws sqs start-message-move-task --source-arn "$DLQ_ARN" \
    --destination-arn "$QUEUE_ARN" --max-number-of-messages-per-second 1
```

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-redrive-start.webp"><img src="../evidence/screenshots/02-failure-recovery-redrive-start.webp" alt="Disable injection and start controlled redrive." width="880"></a>
</p>
<p><sub><strong>Screenshot 32:</strong> Disable injection and start controlled redrive.</sub></p>

A task handle indicates initiation, not completion. Verify the move task and wait for the original invoice to finish.

```bash
aws sqs list-message-move-tasks --source-arn "$DLQ_ARN"
python3 scripts/docflow.py wait "$INVOICE_ID"
```

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-redrive-completed.webp"><img src="../evidence/screenshots/02-failure-recovery-redrive-completed.webp" alt="Same invoice succeeds after redrive, attempt one." width="626"></a>
</p>
<p><sub><strong>Screenshot 33:</strong> Same invoice succeeds after redrive, attempt one.</sub></p>

The same invoice completed at **attempt 1** (1 page, 48 lines), because the dispatcher had failed before starting a workflow. Finally, inspect both queues.

```bash
aws sqs get-queue-attributes --queue-url "$QUEUE_URL" \
    --attribute-names ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible ApproximateNumberOfMessagesDelayed
aws sqs get-queue-attributes --queue-url "$DLQ_URL" \
    --attribute-names ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible ApproximateNumberOfMessagesDelayed
```

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-queues-empty-console.webp"><img src="../evidence/screenshots/02-failure-recovery-queues-empty-console.webp" alt="Intake and DLQ empty after recovery." width="880"></a>
</p>
<p><sub><strong>Screenshot 34:</strong> Intake and DLQ empty after recovery.</sub></p>

<p align="center">
  <a href="../evidence/screenshots/02-failure-recovery-dlq-empty-cli.webp"><img src="../evidence/screenshots/02-failure-recovery-dlq-empty-cli.webp" alt="DLQ empty after redrive." width="515"></a>
</p>
<p><sub><strong>Screenshot 35:</strong> DLQ empty after redrive.</sub></p>

**Verified:** the DLQ received the failed event, the alarm activated, redrive succeeded after repair, and both queues returned to zero. The application retry and SQS redrive tests prove two distinct recovery boundaries.

**Checkpoint:** both fault switches are false; there are no queued or in-flight messages and no running executions. Only then proceed to the security upgrade.

---

## GuardDuty malware protection

This is the second deployment checkpoint. It updates the existing stack rather than creating a separate application. GuardDuty Malware Protection for S3 scans the incoming prefix, writes a scan-status tag, and the application waits for the exact uploaded object's result before allowing extraction. S3 denies reads when an object is untagged or not tagged clean, except for the necessary scanner access.

### S01: Enable the malware protection plan

From CloudShell, switch to the security-upgrade package.

```bash
cd "$PROJECT_DIR/infrastructure/docflow-enterprise-security-upgrade"
bash scripts/deploy-security.sh
```

The script checks the existing stack, running workflows and both queues. It stages the larger generated template in the private output bucket and updates the same stack with malware protection scoped to `incoming/`.

<p align="center">
  <a href="../evidence/screenshots/03-malware-protection-security-upgrade.webp"><img src="../evidence/screenshots/03-malware-protection-security-upgrade.webp" alt="Security stack deployed; malware plan ACTIVE and tagging enabled." width="880"></a>
</p>
<p><sub><strong>Screenshot 36:</strong> Security stack deployed; malware plan ACTIVE and tagging enabled.</sub></p>

Open **GuardDuty → Malware Protection for S3**. Verify the protected input bucket/prefix and an ACTIVE plan with tagging enabled. The scoped S3 protection plan does not require enabling the full GuardDuty detector for this demo. Do not create extra unplanned protection features solely for screenshots.

<p align="center">
  <a href="../evidence/screenshots/03-malware-protection-guardduty-active.webp"><img src="../evidence/screenshots/03-malware-protection-guardduty-active.webp" alt="GuardDuty S3 Malware Protection active for incoming prefix." width="880"></a>
</p>
<p><sub><strong>Screenshot 37:</strong> GuardDuty S3 Malware Protection active for incoming prefix.</sub></p>

**Verified:** scoped plan ACTIVE, tagging ENABLED. Previously uploaded objects were not retroactively scanned; their untagged originals are denied by the updated read policy. Existing completed metadata/results can remain.

### S02: Clean document passes screening

Submit the synthetic incident report after the plan is ACTIVE.

```bash
python3 scripts/docflow.py submit "$PROJECT_DIR/application/aits-demo-documents/incident-report.pdf"
CLEAN_ID='REPLACE_WITH_INCIDENT_REPORT_ID'
python3 scripts/docflow.py wait "$CLEAN_ID"
```

<p align="center">
  <a href="../evidence/screenshots/03-malware-protection-clean-incident-report.webp"><img src="../evidence/screenshots/03-malware-protection-clean-incident-report.webp" alt="Clean incident report completed; 45 lines." width="880"></a>
</p>
<p><sub><strong>Screenshot 38:</strong> Clean incident report completed; 45 lines.</sub></p>

The document completed with `NO_THREATS_FOUND`, one page and 45 extracted lines. This shows that the new protection did not break the ordinary processing path.

Inspect **CloudWatch → Metrics** for GuardDuty Malware Protection's `CompletedScanCount` metric associated with the protected bucket. Use Sum and an appropriate period when measuring aggregate count; the screenshot is merely the observed scan activity, not a measured throughput benchmark.

<p align="center">
  <a href="../evidence/screenshots/03-malware-protection-scan-metric.webp"><img src="../evidence/screenshots/03-malware-protection-scan-metric.webp" alt="GuardDuty CompletedScanCount visible in CloudWatch." width="880"></a>
</p>
<p><sub><strong>Screenshot 39:</strong> GuardDuty CompletedScanCount visible in CloudWatch.</sub></p>

### S03 and S04: EICAR detection and S3 read denial

Use only the benign [EICAR standard antivirus test file](https://www.eicar.org/download-anti-malware-testfile/) in your authorized sandbox. It is a harmless standard signature, not actual malicious software. No EICAR file is distributed here. In the live test the 68-byte signature used the name `eicar-test.pdf` to meet the supported extension; do not bypass endpoint security if your test environment prohibits it.

```bash
# Replace the path with the permitted local EICAR test file.
python3 scripts/docflow.py submit "$HOME/eicar-test.pdf"
EICAR_ID='REPLACE_WITH_EICAR_DOCUMENT_ID'
python3 scripts/docflow.py wait "$EICAR_ID"
```

<p align="center">
  <a href="../evidence/screenshots/03-malware-protection-eicar-blocked-cli.webp"><img src="../evidence/screenshots/03-malware-protection-eicar-blocked-cli.webp" alt="Harmless EICAR signature blocked; non-retryable MalwareDetected." width="880"></a>
</p>
<p><sub><strong>Screenshot 40:</strong> Harmless EICAR signature blocked; non-retryable MalwareDetected.</sub></p>

The application reported `THREATS_FOUND`, `MalwareDetected`, `MALWARE_SCAN`, `retryable: false`. The source should remain in private storage but deny normal read access.

To verify the underlying storage policy, discover the project-owned input bucket from CloudFormation and inspect the exact uploaded object tag. Then attempt a metadata read using HeadObject.

```bash
INPUT_BUCKET=$(aws cloudformation describe-stacks --stack-name docflow-enterprise \
    --query "Stacks[0].Outputs[?OutputKey=='InputBucket'].OutputValue | [0]" --output text)
aws s3api get-object-tagging --bucket "$INPUT_BUCKET" \
    --key "incoming/$EICAR_ID/eicar-test.pdf"
aws s3api head-object --bucket "$INPUT_BUCKET" \
    --key "incoming/$EICAR_ID/eicar-test.pdf"
```

<p align="center">
  <a href="../evidence/screenshots/03-malware-protection-eicar-tag-denial.webp"><img src="../evidence/screenshots/03-malware-protection-eicar-tag-denial.webp" alt="THREATS_FOUND object tag and HeadObject HTTP 403." width="880"></a>
</p>
<p><sub><strong>Screenshot 41:</strong> THREATS_FOUND object tag and HeadObject HTTP 403.</sub></p>

**Verified:** the actual object tag was `THREATS_FOUND`, and HeadObject returned HTTP 403. This is direct evidence of the tested S3 read denial, not a claim of complete penetration testing or a cross-account bypass test. The application does not send blocked content to Textract.

### S05: Malware security notification and workflow alarm

The dedicated security alert identifies the affected document and exact security failure; the general workflow alarm adds an operational notification. Both are shown here with the EICAR test to which they belong (mail capture times can differ from the upload time).

<p align="center">
  <a href="../evidence/screenshots/03-malware-protection-eicar-security-sns.webp"><img src="../evidence/screenshots/03-malware-protection-eicar-security-sns.webp" alt="Dedicated malware alert for the CLI test." width="880"></a>
</p>
<p><sub><strong>Screenshot 42:</strong> Dedicated malware alert for the CLI test.</sub></p>

<p align="center">
  <a href="../evidence/screenshots/03-malware-protection-eicar-workflow-alarm.webp"><img src="../evidence/screenshots/03-malware-protection-eicar-workflow-alarm.webp" alt="Workflow failure alarm following CLI EICAR test." width="880"></a>
</p>
<p><sub><strong>Screenshot 43:</strong> Workflow failure alarm following CLI EICAR test.</sub></p>

**Checkpoint:** the clean and blocked paths both behaved as intended. Keep GuardDuty ACTIVE, leave both fault switches false, and wait for queues/workflows to finish before deploying the employee portal.

---

## Employee portal deployment

The final version adds a private S3 static site origin, CloudFront distribution, Cognito user pool/client/domain, JWT authorization and an owner index for document listing. It retains the previous event-driven processing and malware controls. The employee portal's website files live in the private S3 site bucket; CloudFront serves them over HTTPS.

### Deploy and publish the portal

```bash
cd "$PROJECT_DIR/infrastructure/docflow-enterprise-portal"
bash scripts/deploy-portal.sh
```

The script verifies the protected, quiescent stack, begins the CloudFormation update, waits for OwnerCreatedIndex and the Cognito login domain to become ACTIVE, validates the protection plan again, then publishes the portal files and configuration. CloudFront provisioning can take several minutes.

<p align="center">
  <a href="../evidence/screenshots/04-employee-portal-portal-stack-updating.webp"><img src="../evidence/screenshots/04-employee-portal-portal-stack-updating.webp" alt="CloudFormation creates portal resources." width="880"></a>
</p>
<p><sub><strong>Screenshot 44:</strong> CloudFormation creates portal resources.</sub></p>

Wait for `UPDATE_COMPLETE` and the readiness messages; do not hard-code the URL from the screenshot.

<p align="center">
  <a href="../evidence/screenshots/04-employee-portal-portal-stack-complete.webp"><img src="../evidence/screenshots/04-employee-portal-portal-stack-complete.webp" alt="Portal upgrade UPDATE_COMPLETE." width="880"></a>
</p>
<p><sub><strong>Screenshot 45:</strong> Portal upgrade UPDATE_COMPLETE.</sub></p>

Inspect **CloudFront → Distributions → Employee Portal**. The captured general settings show the distribution with `index.html` as the default root object. The private S3 origin and Origin Access Control configuration are defined in the final template; the general settings screenshot alone does not independently prove the entire bucket policy.

<p align="center">
  <a href="../evidence/screenshots/04-employee-portal-cloudfront-settings.webp"><img src="../evidence/screenshots/04-employee-portal-cloudfront-settings.webp" alt="CloudFront portal distribution settings." width="880"></a>
</p>
<p><sub><strong>Screenshot 46:</strong> CloudFront portal distribution settings.</sub></p>

Open the actual HTTPS portal URL returned by your script. The branded landing page should be reachable, while document operations require employee authentication.

<p align="center">
  <a href="../evidence/screenshots/04-employee-portal-portal-landing.webp"><img src="../evidence/screenshots/04-employee-portal-portal-landing.webp" alt="AITS-branded sign-in landing page." width="880"></a>
</p>
<p><sub><strong>Screenshot 47:</strong> AITS-branded sign-in landing page.</sub></p>

The Sign in button directs the user to the Cognito-hosted authentication flow.

<p align="center">
  <a href="../evidence/screenshots/04-employee-portal-cognito-login.webp"><img src="../evidence/screenshots/04-employee-portal-cognito-login.webp" alt="Cognito hosted login." width="385"></a>
</p>
<p><sub><strong>Screenshot 48:</strong> Cognito hosted login.</sub></p>

### P01: Provision the first synthetic employee

A reachable sign-in page does not by itself create an employee account. Use the administrative script to provision a synthetic user.

```bash
bash scripts/create-employee.sh
```

Enter `byserkan@aits.example` and a unique temporary password (minimum 12 characters, uppercase, lowercase, digit and symbol). The script accepts synthetic addresses ending in `.example`, suppresses invitation email and returns `FORCE_CHANGE_PASSWORD`. Never commit or screenshot either password.

<p align="center">
  <a href="../evidence/screenshots/04-employee-portal-employee-created.webp"><img src="../evidence/screenshots/04-employee-portal-employee-created.webp" alt="Administrator-created synthetic employee, FORCE_CHANGE_PASSWORD." width="776"></a>
</p>
<p><sub><strong>Screenshot 49:</strong> Administrator-created synthetic employee, FORCE_CHANGE_PASSWORD.</sub></p>

Sign in using the temporary password, complete the required password change, then return to the portal. The previously created IAM-client documents are not the new employee's own records.

The final branded portal includes the **by SRKN** signature. If you edit its local website assets after deployment, use the publish script to sync the site bucket and invalidate CloudFront; this is not an infrastructure upgrade.

```bash
bash scripts/publish-portal.sh
```

<p align="center">
  <a href="../evidence/screenshots/04-employee-portal-employee-empty-workspace.webp"><img src="../evidence/screenshots/04-employee-portal-employee-empty-workspace.webp" alt="Signed-in employee workspace with by SRKN signature (replacement capture)." width="880"></a>
</p>
<p><sub><strong>Screenshot 50:</strong> Signed-in employee workspace with by SRKN signature (replacement capture).</sub></p>

**Verified:** administrator-created employee authentication and signed-in workspace, initially with zero documents. The replacement screenshot is the final branded version requested for the portfolio.

---

## Employee document processing

All subsequent uploads use the employee portal rather than the IAM CLI. Its JWT-authenticated routes derive owner identity from the Cognito subject; the portal lets employees review only their own documents.

### P02 and P03: Clean PDF and JPEG

Select **Upload document**, choose `purchase-order.pdf` from the supplied synthetic documents, and select **Submit document**. The upload dialog explains malware screening and supported file types.

<p align="center">
  <a href="../evidence/screenshots/04-employee-portal-purchase-order-upload.webp"><img src="../evidence/screenshots/04-employee-portal-purchase-order-upload.webp" alt="Employee upload dialog; malware screening notice." width="880"></a>
</p>
<p><sub><strong>Screenshot 51:</strong> Employee upload dialog; malware screening notice.</sub></p>

The document advances through security screening and text extraction to completion. The actual sequential progress animation is best demonstrated by the recording, rather than fabricated intermediate screenshots.

**[Watch the clean purchase order upload and processing (28 seconds)](../evidence/videos/01-clean-purchase-order.mp4)**

Submit a second copy of the purchase order to reproduce the operator's five-record workspace, then upload `expense-receipt.jpg`. Check the result text and search controls.

**[Watch JPEG processing and text review (46 seconds)](../evidence/videos/02-clean-receipt.mp4)**

**Verified:** the original employee had two completed two-page purchase-order submissions (90 lines for the demonstrated purchase-order sample) and one completed JPEG (1 page, 31 lines). The final report below confirms the three completed records.

### P04: Portal malware blocking

If your sandbox allows the benign EICAR test fixture, select it through the employee upload dialog. The portal should display a blocked status once the GuardDuty threat result has been applied. It must not offer text extraction or retry.

**[Watch the EICAR screening and blocked result (23 seconds)](../evidence/videos/03-eicar-blocked.mp4)**

<p align="center">
  <a href="../evidence/screenshots/04-employee-portal-portal-eicar-blocked.webp"><img src="../evidence/screenshots/04-employee-portal-portal-eicar-blocked.webp" alt="Portal: EICAR threat blocked, no retry or extraction." width="880"></a>
</p>
<p><sub><strong>Screenshot 52:</strong> Portal: EICAR threat blocked, no retry or extraction.</sub></p>

Verify the dedicated SNS email matches the EICAR document ID and security state.

<p align="center">
  <a href="../evidence/screenshots/04-employee-portal-portal-eicar-sns.webp"><img src="../evidence/screenshots/04-employee-portal-portal-eicar-sns.webp" alt="Dedicated security alert; document ID matches portal EICAR." width="880"></a>
</p>
<p><sub><strong>Screenshot 53:</strong> Dedicated security alert; document ID matches portal EICAR.</sub></p>

The general workflow-failure alarm arrived separately for this test.

<p align="center">
  <a href="../evidence/screenshots/04-employee-portal-portal-eicar-alarm.webp"><img src="../evidence/screenshots/04-employee-portal-portal-eicar-alarm.webp" alt="CloudWatch general workflow failure alarm after portal EICAR." width="880"></a>
</p>
<p><sub><strong>Screenshot 54:</strong> CloudWatch general workflow failure alarm after portal EICAR.</sub></p>

**Verified:** a detected threat produces `THREATS_FOUND`, `MalwareDetected`, `MALWARE_SCAN`, no retry, and a dedicated security alert. The application is reporting a standard antivirus test, not an actual malware incident.

### P05: Clean scan but failed document validation

Upload the bundled `invalid-document.pdf` from the portal. Malware screening and format validation are independent: a clean scan does not imply a structurally valid PDF.

**[Watch the invalid document screening and failure (18 seconds)](../evidence/videos/04-invalid-document.mp4)**

<p align="center">
  <a href="../evidence/screenshots/04-employee-portal-portal-invalid-failed.webp"><img src="../evidence/screenshots/04-employee-portal-portal-invalid-failed.webp" alt="Portal: clean scan, invalid document fails validation." width="880"></a>
</p>
<p><sub><strong>Screenshot 55:</strong> Portal: clean scan, invalid document fails validation.</sub></p>

The distinct processing-failure SNS alert includes the matching document ID, `ValidationFailure`, and `VALIDATE_OR_START` rather than malware detection.

<p align="center">
  <a href="../evidence/screenshots/04-employee-portal-portal-invalid-sns.webp"><img src="../evidence/screenshots/04-employee-portal-portal-invalid-sns.webp" alt="ValidationFailure SNS email, same document ID." width="880"></a>
</p>
<p><sub><strong>Screenshot 56:</strong> ValidationFailure SNS email, same document ID.</sub></p>

**Verified:** malformed content returned `NO_THREATS_FOUND` but failed processing; retry was not allowed. The portal differentiates invalid input from a blocked threat.

### P06: Review the complete employee workspace

Close the document details and review the dashboard. The original employee's five submissions contain the two purchase orders, JPEG receipt, EICAR test and invalid PDF. The completed, blocked and failed states can be distinguished immediately.

<p align="center">
  <a href="../evidence/screenshots/04-employee-portal-portal-final-dashboard.webp"><img src="../evidence/screenshots/04-employee-portal-portal-final-dashboard.webp" alt="Five submissions: three completed, one blocked, one failed." width="880"></a>
</p>
<p><sub><strong>Screenshot 57:</strong> Five submissions: three completed, one blocked, one failed.</sub></p>

| State | Observed count |
|---|---:|
| Documents | 5 |
| In progress | 0 |
| Completed | 3 |
| Failed / blocked | 2 |

**Verified:** all submitted records reached terminal states. The blocked EICAR and invalid PDF are different failures even though the summary combines their counts.

---

## Employee ownership isolation

The portal's list view alone cannot prove authorization. The following two-user test checks the list boundary and then directly verifies the API against another employee's known, synthetic document ID.

### P07: Provision and authenticate the finance employee

Sign out from the first user. Run the same administrator script to create a second synthetic account.

```bash
bash scripts/create-employee.sh
# Enter finance@aits.example and a distinct temporary password.
```

<p align="center">
  <a href="../evidence/screenshots/05-employee-isolation-finance-created.webp"><img src="../evidence/screenshots/05-employee-isolation-finance-created.webp" alt="Second synthetic employee account created." width="800"></a>
</p>
<p><sub><strong>Screenshot 58:</strong> Second synthetic employee account created.</sub></p>

Sign in as the finance employee and complete the first-login password change.

<p align="center">
  <a href="../evidence/screenshots/05-employee-isolation-finance-login.webp"><img src="../evidence/screenshots/05-employee-isolation-finance-login.webp" alt="Second employee Cognito login; password field omitted." width="390"></a>
</p>
<p><sub><strong>Screenshot 59:</strong> Second employee Cognito login; password field omitted.</sub></p>

Despite the first employee's existing five records, the finance workspace starts with zero.

<p align="center">
  <a href="../evidence/screenshots/05-employee-isolation-finance-empty.webp"><img src="../evidence/screenshots/05-employee-isolation-finance-empty.webp" alt="Finance account initially has zero visible documents." width="880"></a>
</p>
<p><sub><strong>Screenshot 60:</strong> Finance account initially has zero visible documents.</sub></p>

Submit `service-invoice.pdf`. Wait for it to complete and open the details to confirm extracted text. Record the synthetic invoice document ID privately for the direct API verification.

<p align="center">
  <a href="../evidence/screenshots/05-employee-isolation-finance-invoice-completed.webp"><img src="../evidence/screenshots/05-employee-isolation-finance-invoice-completed.webp" alt="Finance invoice completed; 48 extracted lines." width="880"></a>
</p>
<p><sub><strong>Screenshot 61:</strong> Finance invoice completed; 48 extracted lines.</sub></p>

**Verified:** the finance employee's isolated workspace contains its own completed invoice (1 page, 48 lines) after starting with zero records.

### P08: Verify the first employee's workspace and API permissions

Sign out and return as `byserkan@aits.example`. The original employee still has five documents and does not see the finance invoice.

<p align="center">
  <a href="../evidence/screenshots/05-employee-isolation-original-user-five.webp"><img src="../evidence/screenshots/05-employee-isolation-original-user-five.webp" alt="Original employee still has own five documents." width="880"></a>
</p>
<p><sub><strong>Screenshot 62:</strong> Original employee still has own five documents.</sub></p>

A UI-only test is insufficient. From the first employee's own authorized portal, run the reviewed [owner-isolation-check.js](../application/owner-isolation-check.js) test snippet in the browser developer console of the trusted deployed portal. Supply the finance employee's actual synthetic document ID to the function. Never paste unreviewed code or disclose the authenticated token.

```javascript
// After reviewing/loading application/owner-isolation-check.js:
await verifyDocFlowOwnership("REPLACE_WITH_FINANCE_DOCUMENT_ID");
```

The script first requests an owned completed document, then asks the same API session for the other employee's metadata, extracted results and original file. The expected behavior is HTTP 200 for the owned record and HTTP 404 for each foreign-record endpoint; 404 intentionally avoids disclosing record existence.

<p align="center">
  <a href="../evidence/screenshots/05-employee-isolation-api-ownership-check.webp"><img src="../evidence/screenshots/05-employee-isolation-api-ownership-check.webp" alt="Own record HTTP 200; finance metadata, results and source HTTP 404." width="548"></a>
</p>
<p><sub><strong>Screenshot 63:</strong> Own record HTTP 200; finance metadata, results and source HTTP 404.</sub></p>

| Request using the first employee's session | Actual HTTP |
|---|---:|
| Own document | 200 |
| Finance document | 404 |
| Finance extracted results | 404 |
| Finance original file | 404 |

**Verified:** the employee ownership boundary was enforced on the backend for the three foreign-document routes tested. This is granular authorization evidence, not a guarantee that every possible attack or route has been independently tested.

### P09: Retrieve originals and extraction results

With the original employee signed in, open a completed purchase order or receipt. Use **Download original**, **Download text**, and **Download JSON**. Review the original PDF/image and extracted text, including the page and confidence information in the JSON.

**[Watch the original, text and JSON download verification (27-second selected excerpts)](../evidence/videos/05-original-text-json-downloads.mp4)**

**Verified:** the supplied recording demonstrates the download workflow, PDF and receipt inspection, text and JSON review. Not every downloaded file was opened and independently verified. Blocked and failed records are not eligible for completed-document downloads.

---

## Monitoring and operational verification

The following CloudWatch captures were recorded during the final stack upgrade, before the later portal tests. They are grouped here because they document observability rather than an individual document submission. The actual failure and malware notifications are already placed immediately beside their corresponding tests above.

### O01: Application overview and alarm health

In CloudWatch, open the overview and inspect Application Map and Services. The screenshot shows the DocFlow dispatcher, worker and standalone Lambda services listed as uninstrumented. It is not a claim of full distributed tracing or Application Signals instrumentation.

<p align="center">
  <a href="../evidence/screenshots/06-monitoring-cloudwatch-app-map.webp"><img src="../evidence/screenshots/06-monitoring-cloudwatch-app-map.webp" alt="CloudWatch application map: services shown as uninstrumented." width="880"></a>
</p>
<p><sub><strong>Screenshot 64:</strong> CloudWatch application map: services shown as uninstrumented.</sub></p>

Open the CloudWatch alarms overview. At the captured moment all four project alarms were OK (two Step Functions and two SQS); prior controlled failures had demonstrated actual alarm transitions and email delivery.

<p align="center">
  <a href="../evidence/screenshots/06-monitoring-cloudwatch-alarms-ok.webp"><img src="../evidence/screenshots/06-monitoring-cloudwatch-alarms-ok.webp" alt="Four CloudWatch alarms in OK at time of capture." width="880"></a>
</p>
<p><sub><strong>Screenshot 65:</strong> Four CloudWatch alarms in OK at time of capture.</sub></p>

**Verified:** GuardDuty scan activity, application-specific SNS notifications, CloudWatch workflow alerts and DLQ alerts were observed. The temporary OK state is a historical checkpoint, not a promise that a later alarm will never activate. See [Operations](OPERATIONS.md) for alarm interpretation, troubleshooting and safe recovery.

---

## Completion and cleanup

The live acceptance scenarios above were completed on the operator's deployed stack. The [test matrix](TESTING.md) consolidates expected and actual results and links back to the exact walkthrough sections. The [evidence index](EVIDENCE.md) preserves all 65 original sanitized screenshots and their recorded capture times, including any screenshots taken in a different order than the logical action/result sequence.

**Local verification:** the packaged three generated templates matched their rebuilt versions, with 58 total passing mocked tests (13 foundation, 18 security upgrade, 27 portal). Re-run from each version directory:

```bash
python3 scripts/build_template.py
python3 tests/check_template.py
python3 -m unittest discover -s tests -v
```

These local checks do not provision AWS resources. See [validation scope](VALIDATION.md).

**Cleanup is not yet verified.** The package records the implemented/tested architecture, not the present-day AWS account state. Stop submissions, restore both fault flags to false, and follow the dependency-aware [cleanup guide](CLEANUP.md); review the cost drivers in [Cost optimization](COST-OPTIMIZATION.md). Closing CloudShell or the browser alone is not a teardown.

[Return to project overview](../README.md) · [Test matrix](TESTING.md) · [Security design](SECURITY.md) · [Cleanup](CLEANUP.md)
