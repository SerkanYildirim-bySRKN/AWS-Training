# Evidence index

[Project overview](../README.md) · **[Read the illustrated walkthrough](DEPLOYMENT.md)** · [Acceptance test matrix](TESTING.md)

The screenshots below are the actual supplied deployment and testing captures from December 25, 2026. All 65 are already embedded directly in the illustrated runbook; this index is a reference for locating a particular figure, not required reading. Figure numbering follows the action/result sequence of the walkthrough, while the recorded capture times are retained (console and email times may use different time zones). User annotations are preserved, with crops and masks applied to remove account identifiers, live endpoints, credentials and private email links.

The replacement branded dashboard was used at the operator’s request. The initial password-change capture, rejected account creation, raw email confirmation links and earlier duplicate dashboard are omitted from the public set. A general workflow alarm is distinct from the application-specific SNS alert.

## Screen recordings

All five actual screen recordings are linked beside their relevant tests in the illustrated guide:

| Recording | Walkthrough section |
|---|---|
| [Clean purchase order](../evidence/videos/01-clean-purchase-order.mp4) | [Clean PDF and JPEG](DEPLOYMENT.md#p02-and-p03-clean-pdf-and-jpeg) |
| [Clean JPEG receipt](../evidence/videos/02-clean-receipt.mp4) | [Clean PDF and JPEG](DEPLOYMENT.md#p02-and-p03-clean-pdf-and-jpeg) |
| [EICAR test blocked](../evidence/videos/03-eicar-blocked.mp4) | [Portal malware blocking](DEPLOYMENT.md#p04-portal-malware-blocking) |
| [Invalid PDF](../evidence/videos/04-invalid-document.mp4) | [Validation failure](DEPLOYMENT.md#p05-clean-scan-but-failed-document-validation) |
| [Original, text and JSON download excerpts](../evidence/videos/05-original-text-json-downloads.mp4) | [Download verification](DEPLOYMENT.md#p09-retrieve-originals-and-extraction-results) |

The GIF and MP4 under architecture are **design walkthroughs** generated from the four rendered diagrams, not recordings of live AWS activity.

## Screenshot index


### Foundation deployment and clean processing

| Figure / original image | Capture (as supplied) | Walkthrough section | Observed evidence |
|---|---|---|---|
| [01 — template validation](../evidence/screenshots/01-foundation-template-validation.webp) | 06:11:43 | [Prepare CloudShell and validate the template](DEPLOYMENT.md#prepare-cloudshell-and-validate-the-template) | CloudShell template and preflight validation. |
| [02 — first deployment rollback](../evidence/screenshots/01-foundation-first-deployment-rollback.webp) | 06:13:30 | [Deploy the foundation stack](DEPLOYMENT.md#deploy-the-foundation-stack) | Initial deployment rolled back; corrected before redeployment. |
| [03 — deploy foundation](../evidence/screenshots/01-foundation-deploy-foundation.webp) | 06:14:24 | [Deploy the foundation stack](DEPLOYMENT.md#deploy-the-foundation-stack) | CloudFormation deploy command. |
| [04 — foundation resources](../evidence/screenshots/01-foundation-foundation-resources.webp) | 06:29:12 | [Deploy the foundation stack](DEPLOYMENT.md#deploy-the-foundation-stack) | Successful stack resource creation. |
| [05 — unsigned and upload](../evidence/screenshots/01-foundation-unsigned-and-upload.webp) | 07:04:05 | [F01 and F02: API authorization and purchase order](DEPLOYMENT.md#f01-and-f02-api-authorization-and-purchase-order) | Unsigned access rejected; signed upload accepted. |
| [06 — purchase order completed](../evidence/screenshots/01-foundation-purchase-order-completed.webp) | 07:05:48 | [F01 and F02: API authorization and purchase order](DEPLOYMENT.md#f01-and-f02-api-authorization-and-purchase-order) | Purchase order completed. |
| [07 — purchase order text](../evidence/screenshots/01-foundation-purchase-order-text.webp) | 07:10:01 | [F01 and F02: API authorization and purchase order](DEPLOYMENT.md#f01-and-f02-api-authorization-and-purchase-order) | Extracted purchase-order text. |
| [08 — receipt submission](../evidence/screenshots/01-foundation-receipt-submission.webp) | 07:11:01 | [F03: JPEG receipt processing](DEPLOYMENT.md#f03-jpeg-receipt-processing) | JPEG submission. |
| [09 — receipt completed](../evidence/screenshots/01-foundation-receipt-completed.webp) | 07:11:50 | [F03: JPEG receipt processing](DEPLOYMENT.md#f03-jpeg-receipt-processing) | JPEG processing completed. |
| [10 — receipt text](../evidence/screenshots/01-foundation-receipt-text.webp) | 07:12:11 | [F03: JPEG receipt processing](DEPLOYMENT.md#f03-jpeg-receipt-processing) | Extracted receipt text. |
| [11 — sns topic](../evidence/screenshots/01-foundation-sns-topic.webp) | 07:14:21 | [Configure SNS alert delivery](DEPLOYMENT.md#configure-sns-alert-delivery) | SNS alerts topic. |
| [12 — sns subscription](../evidence/screenshots/01-foundation-sns-subscription.webp) | 07:15:10 | [Configure SNS alert delivery](DEPLOYMENT.md#configure-sns-alert-delivery) | Email subscription configuration. |
| [13 — sns confirmed](../evidence/screenshots/01-foundation-sns-confirmed.webp) | 07:16:50 | [Configure SNS alert delivery](DEPLOYMENT.md#configure-sns-alert-delivery) | Subscription confirmation. |

### Failure handling and recovery

| Figure / original image | Capture (as supplied) | Walkthrough section | Observed evidence |
|---|---|---|---|
| [14 — recovery invalid submission](../evidence/screenshots/02-failure-recovery-invalid-submission.webp) | 07:18:10 | [F04: Invalid document validation](DEPLOYMENT.md#f04-invalid-document-validation) | Invalid PDF submitted. |
| [15 — recovery invalid failed](../evidence/screenshots/02-failure-recovery-invalid-failed.webp) | 07:21:07 | [F04: Invalid document validation](DEPLOYMENT.md#f04-invalid-document-validation) | Invalid PDF: validation failure. |
| [16 — recovery invalid sns](../evidence/screenshots/02-failure-recovery-invalid-sns.webp) | 07:22:29 | [F04: Invalid document validation](DEPLOYMENT.md#f04-invalid-document-validation) | Document processing failure notification. |
| [17 — recovery invalid alarm](../evidence/screenshots/02-failure-recovery-invalid-alarm.webp) | 07:20:00 | [F04: Invalid document validation](DEPLOYMENT.md#f04-invalid-document-validation) | Workflow failure CloudWatch alarm. |
| [18 — recovery invalid retry rejected](../evidence/screenshots/02-failure-recovery-invalid-retry-rejected.webp) | 07:22:53 | [F04: Invalid document validation](DEPLOYMENT.md#f04-invalid-document-validation) | Non-retryable input rejected. |
| [19 — recovery workflow injection](../evidence/screenshots/02-failure-recovery-workflow-injection.webp) | 07:28:39 | [F05: Controlled workflow fault and application retry](DEPLOYMENT.md#f05-controlled-workflow-fault-and-application-retry) | Controlled workflow fault enabled via CloudFormation. |
| [20 — recovery injected workflow failure](../evidence/screenshots/02-failure-recovery-injected-workflow-failure.webp) | 07:32:22 | [F05: Controlled workflow fault and application retry](DEPLOYMENT.md#f05-controlled-workflow-fault-and-application-retry) | Retryable InjectedFailure. |
| [21 — recovery injected failure sns](../evidence/screenshots/02-failure-recovery-injected-failure-sns.webp) | 07:30:33 | [F05: Controlled workflow fault and application retry](DEPLOYMENT.md#f05-controlled-workflow-fault-and-application-retry) | Retryable injected failure SNS. |
| [22 — recovery injected failure alarm](../evidence/screenshots/02-failure-recovery-injected-failure-alarm.webp) | 07:31:54 | [F05: Controlled workflow fault and application retry](DEPLOYMENT.md#f05-controlled-workflow-fault-and-application-retry) | Workflow failure alarm. |
| [23 — recovery failed execution](../evidence/screenshots/02-failure-recovery-failed-execution.webp) | 07:33:48 | [F05: Controlled workflow fault and application retry](DEPLOYMENT.md#f05-controlled-workflow-fault-and-application-retry) | Step Functions execution history. |
| [24 — recovery retry success](../evidence/screenshots/02-failure-recovery-retry-success.webp) | 07:36:46 | [F05: Controlled workflow fault and application retry](DEPLOYMENT.md#f05-controlled-workflow-fault-and-application-retry) | Same document completes on attempt two. |
| [25 — recovery dispatcher injection](../evidence/screenshots/02-failure-recovery-dispatcher-injection.webp) | 07:39:06 | [F06: Controlled dispatcher fault and DLQ redrive](DEPLOYMENT.md#f06-controlled-dispatcher-fault-and-dlq-redrive) | Dispatcher fault enabled and invoice submitted. |
| [26 — recovery initial empty dlq](../evidence/screenshots/02-failure-recovery-initial-empty-dlq.webp) | 07:41:20 | [F06: Controlled dispatcher fault and DLQ redrive](DEPLOYMENT.md#f06-controlled-dispatcher-fault-and-dlq-redrive) | DLQ initially empty before receive-count exhaustion. |
| [27 — recovery source inflight](../evidence/screenshots/02-failure-recovery-source-inflight.webp) | 07:43:18 | [F06: Controlled dispatcher fault and DLQ redrive](DEPLOYMENT.md#f06-controlled-dispatcher-fault-and-dlq-redrive) | Intake message in flight, not available. |
| [28 — recovery source inflight console](../evidence/screenshots/02-failure-recovery-source-inflight-console.webp) | 07:45:03 | [F06: Controlled dispatcher fault and DLQ redrive](DEPLOYMENT.md#f06-controlled-dispatcher-fault-and-dlq-redrive) | Intake queue in-flight message in console. |
| [29 — recovery dlq visible console](../evidence/screenshots/02-failure-recovery-dlq-visible-console.webp) | 07:48:33 | [F06: Controlled dispatcher fault and DLQ redrive](DEPLOYMENT.md#f06-controlled-dispatcher-fault-and-dlq-redrive) | Dead-letter queue shows a visible message. |
| [30 — recovery dlq visible cli](../evidence/screenshots/02-failure-recovery-dlq-visible-cli.webp) | 07:49:15 | [F06: Controlled dispatcher fault and DLQ redrive](DEPLOYMENT.md#f06-controlled-dispatcher-fault-and-dlq-redrive) | DLQ visible count one. |
| [31 — recovery dlq alarm](../evidence/screenshots/02-failure-recovery-dlq-alarm.webp) | 07:50:20 | [F06: Controlled dispatcher fault and DLQ redrive](DEPLOYMENT.md#f06-controlled-dispatcher-fault-and-dlq-redrive) | DLQ alarm email. |
| [32 — recovery redrive start](../evidence/screenshots/02-failure-recovery-redrive-start.webp) | 07:51:57 | [F06: Controlled dispatcher fault and DLQ redrive](DEPLOYMENT.md#f06-controlled-dispatcher-fault-and-dlq-redrive) | Disable injection and start controlled redrive. |
| [33 — recovery redrive completed](../evidence/screenshots/02-failure-recovery-redrive-completed.webp) | 07:52:31 | [F06: Controlled dispatcher fault and DLQ redrive](DEPLOYMENT.md#f06-controlled-dispatcher-fault-and-dlq-redrive) | Same invoice succeeds after redrive, attempt one. |
| [34 — recovery queues empty console](../evidence/screenshots/02-failure-recovery-queues-empty-console.webp) | 07:53:42 | [F06: Controlled dispatcher fault and DLQ redrive](DEPLOYMENT.md#f06-controlled-dispatcher-fault-and-dlq-redrive) | Intake and DLQ empty after recovery. |
| [35 — recovery dlq empty cli](../evidence/screenshots/02-failure-recovery-dlq-empty-cli.webp) | 07:53:56 | [F06: Controlled dispatcher fault and DLQ redrive](DEPLOYMENT.md#f06-controlled-dispatcher-fault-and-dlq-redrive) | DLQ empty after redrive. |

### GuardDuty malware protection

| Figure / original image | Capture (as supplied) | Walkthrough section | Observed evidence |
|---|---|---|---|
| [36 — protection security upgrade](../evidence/screenshots/03-malware-protection-security-upgrade.webp) | 16:35:13 | [S01: Enable the malware protection plan](DEPLOYMENT.md#s01-enable-the-malware-protection-plan) | Security stack deployed; malware plan ACTIVE and tagging enabled. |
| [37 — protection guardduty active](../evidence/screenshots/03-malware-protection-guardduty-active.webp) | 16:37:18 | [S01: Enable the malware protection plan](DEPLOYMENT.md#s01-enable-the-malware-protection-plan) | GuardDuty S3 Malware Protection active for incoming prefix. |
| [38 — protection clean incident report](../evidence/screenshots/03-malware-protection-clean-incident-report.webp) | 16:39:39 | [S02: Clean document passes screening](DEPLOYMENT.md#s02-clean-document-passes-screening) | Clean incident report completed; 45 lines. |
| [39 — protection scan metric](../evidence/screenshots/03-malware-protection-scan-metric.webp) | 16:42:46 | [S02: Clean document passes screening](DEPLOYMENT.md#s02-clean-document-passes-screening) | GuardDuty CompletedScanCount visible in CloudWatch. |
| [40 — protection eicar blocked cli](../evidence/screenshots/03-malware-protection-eicar-blocked-cli.webp) | 16:47:04 | [S03 and S04: EICAR detection and S3 read denial](DEPLOYMENT.md#s03-and-s04-eicar-detection-and-s3-read-denial) | Harmless EICAR signature blocked; non-retryable MalwareDetected. |
| [41 — protection eicar tag denial](../evidence/screenshots/03-malware-protection-eicar-tag-denial.webp) | 16:49:11 | [S03 and S04: EICAR detection and S3 read denial](DEPLOYMENT.md#s03-and-s04-eicar-detection-and-s3-read-denial) | THREATS_FOUND object tag and HeadObject HTTP 403. |
| [42 — protection eicar security sns](../evidence/screenshots/03-malware-protection-eicar-security-sns.webp) | 17:16:55 | [S05: Malware security notification and workflow alarm](DEPLOYMENT.md#s05-malware-security-notification-and-workflow-alarm) | Dedicated malware alert for the CLI test. |
| [43 — protection eicar workflow alarm](../evidence/screenshots/03-malware-protection-eicar-workflow-alarm.webp) | 16:45:47 | [S05: Malware security notification and workflow alarm](DEPLOYMENT.md#s05-malware-security-notification-and-workflow-alarm) | Workflow failure alarm following CLI EICAR test. |

### Employee portal deployment

| Figure / original image | Capture (as supplied) | Walkthrough section | Observed evidence |
|---|---|---|---|
| [44 — portal portal stack updating](../evidence/screenshots/04-employee-portal-portal-stack-updating.webp) | 17:07:01 | [Deploy and publish the portal](DEPLOYMENT.md#deploy-and-publish-the-portal) | CloudFormation creates portal resources. |
| [45 — portal portal stack complete](../evidence/screenshots/04-employee-portal-portal-stack-complete.webp) | 17:18:19 | [Deploy and publish the portal](DEPLOYMENT.md#deploy-and-publish-the-portal) | Portal upgrade UPDATE_COMPLETE. |
| [46 — portal cloudfront settings](../evidence/screenshots/04-employee-portal-cloudfront-settings.webp) | 17:24:57 | [Deploy and publish the portal](DEPLOYMENT.md#deploy-and-publish-the-portal) | CloudFront portal distribution settings. |
| [47 — portal portal landing](../evidence/screenshots/04-employee-portal-portal-landing.webp) | 17:20:38 | [Deploy and publish the portal](DEPLOYMENT.md#deploy-and-publish-the-portal) | AITS-branded sign-in landing page. |
| [48 — portal cognito login](../evidence/screenshots/04-employee-portal-cognito-login.webp) | 17:21:56 | [Deploy and publish the portal](DEPLOYMENT.md#deploy-and-publish-the-portal) | Cognito hosted login. |
| [49 — portal employee created](../evidence/screenshots/04-employee-portal-employee-created.webp) | 17:28:36 | [P01: Provision the first synthetic employee](DEPLOYMENT.md#p01-provision-the-first-synthetic-employee) | Administrator-created synthetic employee, FORCE_CHANGE_PASSWORD. |
| [50 — portal employee empty workspace](../evidence/screenshots/04-employee-portal-employee-empty-workspace.webp) | 17:33:32 | [P01: Provision the first synthetic employee](DEPLOYMENT.md#p01-provision-the-first-synthetic-employee) | Signed-in employee workspace with by SRKN signature (replacement capture). |

### Employee document processing

| Figure / original image | Capture (as supplied) | Walkthrough section | Observed evidence |
|---|---|---|---|
| [51 — portal purchase order upload](../evidence/screenshots/04-employee-portal-purchase-order-upload.webp) | 17:36:20 | [P02 and P03: Clean PDF and JPEG](DEPLOYMENT.md#p02-and-p03-clean-pdf-and-jpeg) | Employee upload dialog; malware screening notice. |
| [52 — portal portal eicar blocked](../evidence/screenshots/04-employee-portal-portal-eicar-blocked.webp) | 17:54:07 | [P04: Portal malware blocking](DEPLOYMENT.md#p04-portal-malware-blocking) | Portal: EICAR threat blocked, no retry or extraction. |
| [53 — portal portal eicar sns](../evidence/screenshots/04-employee-portal-portal-eicar-sns.webp) | 17:54:44 | [P04: Portal malware blocking](DEPLOYMENT.md#p04-portal-malware-blocking) | Dedicated security alert; document ID matches portal EICAR. |
| [54 — portal portal eicar alarm](../evidence/screenshots/04-employee-portal-portal-eicar-alarm.webp) | 17:58:23 | [P04: Portal malware blocking](DEPLOYMENT.md#p04-portal-malware-blocking) | CloudWatch general workflow failure alarm after portal EICAR. |
| [55 — portal portal invalid failed](../evidence/screenshots/04-employee-portal-portal-invalid-failed.webp) | 17:57:40 | [P05: Clean scan but failed document validation](DEPLOYMENT.md#p05-clean-scan-but-failed-document-validation) | Portal: clean scan, invalid document fails validation. |
| [56 — portal portal invalid sns](../evidence/screenshots/04-employee-portal-portal-invalid-sns.webp) | 17:59:08 | [P05: Clean scan but failed document validation](DEPLOYMENT.md#p05-clean-scan-but-failed-document-validation) | ValidationFailure SNS email, same document ID. |
| [57 — portal portal final dashboard](../evidence/screenshots/04-employee-portal-portal-final-dashboard.webp) | 18:00:34 | [P06: Review the complete employee workspace](DEPLOYMENT.md#p06-review-the-complete-employee-workspace) | Five submissions: three completed, one blocked, one failed. |

### Employee ownership isolation

| Figure / original image | Capture (as supplied) | Walkthrough section | Observed evidence |
|---|---|---|---|
| [58 — isolation finance created](../evidence/screenshots/05-employee-isolation-finance-created.webp) | 18:02:28 | [P07: Provision and authenticate the finance employee](DEPLOYMENT.md#p07-provision-and-authenticate-the-finance-employee) | Second synthetic employee account created. |
| [59 — isolation finance login](../evidence/screenshots/05-employee-isolation-finance-login.webp) | 18:03:12 | [P07: Provision and authenticate the finance employee](DEPLOYMENT.md#p07-provision-and-authenticate-the-finance-employee) | Second employee Cognito login; password field omitted. |
| [60 — isolation finance empty](../evidence/screenshots/05-employee-isolation-finance-empty.webp) | 18:04:16 | [P07: Provision and authenticate the finance employee](DEPLOYMENT.md#p07-provision-and-authenticate-the-finance-employee) | Finance account initially has zero visible documents. |
| [61 — isolation finance invoice completed](../evidence/screenshots/05-employee-isolation-finance-invoice-completed.webp) | 18:05:52 | [P07: Provision and authenticate the finance employee](DEPLOYMENT.md#p07-provision-and-authenticate-the-finance-employee) | Finance invoice completed; 48 extracted lines. |
| [62 — isolation original user five](../evidence/screenshots/05-employee-isolation-original-user-five.webp) | 18:06:41 | [P08: Verify the first employee's workspace and API permissions](DEPLOYMENT.md#p08-verify-the-first-employees-workspace-and-api-permissions) | Original employee still has own five documents. |
| [63 — isolation api ownership check](../evidence/screenshots/05-employee-isolation-api-ownership-check.webp) | 18:09:05 | [P08: Verify the first employee's workspace and API permissions](DEPLOYMENT.md#p08-verify-the-first-employees-workspace-and-api-permissions) | Own record HTTP 200; finance metadata, results and source HTTP 404. |

### Monitoring and operational verification

| Figure / original image | Capture (as supplied) | Walkthrough section | Observed evidence |
|---|---|---|---|
| [64 — cloudwatch app map](../evidence/screenshots/06-monitoring-cloudwatch-app-map.webp) | 17:10:15 | [O01: Application overview and alarm health](DEPLOYMENT.md#o01-application-overview-and-alarm-health) | CloudWatch application map: services shown as uninstrumented. |
| [65 — cloudwatch alarms ok](../evidence/screenshots/06-monitoring-cloudwatch-alarms-ok.webp) | 17:10:44 | [O01: Application overview and alarm health](DEPLOYMENT.md#o01-application-overview-and-alarm-health) | Four CloudWatch alarms in OK at time of capture. |

No independent penetration testing, production security certification, verified billing-zero or cleanup evidence is claimed.
