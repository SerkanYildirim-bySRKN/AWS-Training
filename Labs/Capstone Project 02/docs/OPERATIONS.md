# Operations and monitoring

## AWS console inspection

- CloudFormation: verify `docflow-enterprise` stack UPDATE_COMPLETE and inspect events if a resource fails.
- GuardDuty → Malware Protection for S3: protected input bucket / incoming/ prefix, ACTIVE and tagging enabled. CloudWatch metric `CompletedScanCount` is evidence scanning occurred; choose Sum and an appropriate period for aggregate counts.
- Step Functions: look at docflow-enterprise-workflow execution status/history; distinguish validation, scan gating, and transient worker failures. Check relevant Lambda log group and document ID.
- SQS: visible = available, not visible = currently in flight; metrics approximate. A temporarily empty DLQ is not evidence that no fault occurred. On repeated intake failure, DLQ becomes visible after configured receives. Check failure root cause and stop fault injection before redrive. See the [illustrated DLQ recovery walkthrough](DEPLOYMENT.md#f06-controlled-dispatcher-fault-and-dlq-redrive).
- SNS: email subscription must be confirmed; dedicated DocFlow malware and processing failure messages carry document ID, fault code, stage, retryable, scan status. CloudWatch alarm email separately reports aggregate service metric and alarm state.

## Alarm runbook

| Alarm | Investigation / response |
|---|---|
| Workflow failed | Inspect document status, scan status and execution history. For EICAR expected; non-retryable cases require corrected input rather than repeated retries. |
| Workflow timed out | Inspect execution and Textract polling or scan latency; verify quotas and dependencies. |
| Intake queue oldest age | Inspect dispatcher errors, throttling and source in-flight count, then DLQ. |
| DLQ visible | Inspect message receive failure and restore normal processing before controlled redrive. Verify task, document completion, and both queue counts. |

CloudWatch screenshots show four OK alarms at capture time, and earlier failure/DLQ transitions and security email. The Application Signals overview showed dispatcher/worker/standalone services as uninstrumented; it is not evidence of distributed tracing or full APM instrumentation.

## Failure recovery

An application retry creates a new attempt for a retryable failed document. SQS DLQ redrive replays the original intake event after dispatcher failure (attempt remains one if workflow never started). These are intentionally different boundaries. Never redrive a suspicious or malformed object into processing by modifying scan tags or disabling access policies.

## Safe stop

Set both fault injection flags false. Confirm no active Step Functions execution, visible/in-flight intake or DLQ messages; close browser sessions and do not upload further files. For cost control beyond a short break, follow [Cleanup](CLEANUP.md). Closing CloudShell or browser does not remove provisioned AWS resources.
