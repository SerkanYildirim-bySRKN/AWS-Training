<p align="center">
  <img src="assets/banner.png" alt="AITS DocFlow Enterprise — Capstone 02, by SRKN" width="100%">
</p>

# Capstone Project 02 — DocFlow Enterprise

**AITS · Secure serverless document processing and employee portal on AWS**

DocFlow Enterprise was implemented for the fictional Awesome IT Support (AITS) organization. It replaces manual document intake with a serverless workflow that authenticates employees, accepts PDF and image uploads, screens files for malware, extracts text, and returns the original file, text and JSON to the correct owner. Invalid input and suspicious content follow separate, controlled failure paths.

**Implemented and tested in us-east-1 on December 25, 2026.** All employee identities and business documents are synthetic. The captured deployment is a reproducible portfolio project, not a production security certification.

**[Start the complete illustrated deployment and validation guide](docs/DEPLOYMENT.md)** — the chronological record containing commands, all 65 real screenshots in context, and the five actual demo recordings.

## Contents

- [Architecture](#architecture)
- [Business objectives and technical design](#business-objectives-and-technical-design)
- [Implementation and validation story](#implementation-and-validation-story)
- [Results](#results)
- [Repository map and reproducibility](#repository-map-and-reproducibility)
- [Operational decisions and limitations](#operational-decisions-and-limitations)

## Architecture

<p align="center">
  <a href="https://serkanyildirim-bysrkn.github.io/AWS-Training/Labs/Capstone%20Project%2002/architecture/">
    <img src="architecture/DocFlow-AWS-Architecture.gif" alt="DocFlow Enterprise architecture walkthrough — overview, processing, secure access and reliability" width="100%">
  </a>
</p>
<p><sub><strong>Architecture walkthrough:</strong> The four rendered AWS-icon views explain the deployed service design, document processing, security and recovery paths. These are explanatory diagrams, not AWS console screenshots.</sub></p>

**[Launch Interactive Architecture Explorer](https://serkanyildirim-bysrkn.github.io/AWS-Training/Labs/Capstone%20Project%2002/architecture/)** · [Video walkthrough](architecture/DocFlow-AWS-Architecture.mp4) · [Static architecture overview](architecture/overview.png) · [Design guide](docs/ARCHITECTURE.md) · [All diagrams](docs/DIAGRAMS.md)

The explorer opens offline through [architecture/index.html](architecture/index.html); the GitHub Pages link works after the project is published there, if Pages is configured. The animated GIF and MP4 cycle through the four project-specific rendered views. The actual deployed AWS portal URL is not published in this package.

## Business objectives and technical design

| Objective | Implementation and validation |
|---|---|
| Secure employee intake | Cognito authorization code + PKCE, API Gateway JWT validation, backend owner checks |
| Private website and files | CloudFront with a private S3 origin/OAC; private input and output buckets and limited presigned access |
| Reliable document processing | SQS intake, dispatcher and worker Lambda, Step Functions, Amazon Textract; DynamoDB records |
| Malware screening | GuardDuty Malware Protection for S3, exact-version scan-result gating and tag-based read denial |
| Failure resilience | Bounded retry, deliberate application-level retry and controlled SQS DLQ redrive |
| Monitoring and alerting | CloudWatch metrics and alarms, dedicated application SNS notifications |
| Repeatable infrastructure | One CloudFormation stack, deployed in three successive checkpoints; 58 passing local mocked tests |

## Implementation and validation story

The same stack evolved in three stages: foundation, malware protection and employee portal. Before adding the next layer, the previous checkpoint was validated. The selected captures here summarize the project; the linked illustrated walkthrough contains the entire action/result sequence.

### Foundation and reliable processing

CloudFormation provisioned the corrected foundation stack. IAM-signed submissions processed PDFs and JPEGs; an unsigned request was rejected. An intentionally invalid document failed without retry.

<p align="center">
  <a href="evidence/screenshots/01-foundation-foundation-resources.webp"><img src="evidence/screenshots/01-foundation-foundation-resources.webp" alt="CloudFormation foundation stack resources and successful resource creation" width="880"></a>
</p>
<p><sub><strong>Observed deployment:</strong> Foundation stack resource creation after the corrected deployment.</sub></p>

The actual fault-injection test showed a retryable workflow fault and recovery on attempt two. A separate intentionally injected dispatcher fault exhausted SQS receives, moved to the dead-letter queue, and was redriven after the fault was disabled.

<p align="center">
  <a href="evidence/screenshots/02-failure-recovery-redrive-completed.webp"><img src="evidence/screenshots/02-failure-recovery-redrive-completed.webp" alt="Recovered service invoice completed after the SQS redrive" width="626"></a>
</p>
<p><sub><strong>Observed recovery:</strong> The same invoice completed on attempt one after redrive, because the dispatcher had failed before starting the workflow.</sub></p>

[Foundation deployment and processing](docs/DEPLOYMENT.md#foundation-deployment-and-clean-processing) · [Controlled workflow fault and DLQ recovery](docs/DEPLOYMENT.md#failure-handling-and-recovery)

### Malware protection and fail-closed storage

GuardDuty Malware Protection scans newly uploaded input objects. The clean incident report completed normally; the benign EICAR test signature was detected, and a normal read attempt on the blocked object was denied. A dedicated SNS alert identified the security failure.

<p align="center">
  <a href="evidence/screenshots/03-malware-protection-eicar-tag-denial.webp"><img src="evidence/screenshots/03-malware-protection-eicar-tag-denial.webp" alt="GuardDuty THREATS_FOUND tag and S3 HeadObject HTTP 403" width="880"></a>
</p>
<p><sub><strong>Observed security control:</strong> THREATS_FOUND on the stored test object, followed by HTTP 403 from HeadObject.</sub></p>

[GuardDuty activation, clean test, EICAR detection, and alert sequence](docs/DEPLOYMENT.md#guardduty-malware-protection)

### Employee portal and working business flow

A branded static website hosted in private S3 is served via CloudFront. Employees sign in with administrator-provisioned Cognito accounts, upload documents and review results. The original employee submitted two purchase orders, a JPEG receipt, the harmless EICAR test and an invalid PDF.

<p align="center">
  <a href="evidence/screenshots/04-employee-portal-portal-final-dashboard.webp"><img src="evidence/screenshots/04-employee-portal-portal-final-dashboard.webp" alt="AITS employee dashboard with three completed and two failed or blocked records" width="880"></a>
</p>
<p><sub><strong>Observed employee workspace:</strong> Five submissions, zero in progress, three completed, one threat blocked and one malformed document failed.</sub></p>

[Portal deployment and sign-in](docs/DEPLOYMENT.md#employee-portal-deployment) · [Complete portal processing sequence](docs/DEPLOYMENT.md#employee-document-processing) · [Clean document demo video](evidence/videos/01-clean-purchase-order.mp4) · [Malware blocked demo video](evidence/videos/03-eicar-blocked.mp4)

### Employee ownership isolation

A second synthetic finance user entered an empty workspace and completed its own invoice. The original user still had only five documents. An authenticated direct API test checked the second employee's known synthetic document ID across metadata, result and source routes.

<p align="center">
  <a href="evidence/screenshots/05-employee-isolation-api-ownership-check.webp"><img src="evidence/screenshots/05-employee-isolation-api-ownership-check.webp" alt="Backend authorization check: HTTP 200 for own document, HTTP 404 for three foreign-document endpoints" width="548"></a>
</p>
<p><sub><strong>Observed authorization:</strong> Own document HTTP 200; finance document, extracted result and original file HTTP 404. The tested backend routes enforce the ownership boundary.</sub></p>

[Two-employee isolation and direct API check](docs/DEPLOYMENT.md#employee-ownership-isolation) · [Download verification](docs/DEPLOYMENT.md#p09-retrieve-originals-and-extraction-results)

## Results

| Scenario | Observed outcome |
|---|---|
| Clean PDF | Completed; two pages, 90 extracted lines for the demonstrated purchase order |
| Clean JPEG | Completed; one page, 31 extracted lines |
| Harmless EICAR test signature | Blocked; THREATS_FOUND, MalwareDetected, not retryable; malware-specific SNS alert |
| Invalid PDF | ValidationFailure, not retryable; in the final portal the scan itself was clean |
| Controlled workflow fault | Same document completed on attempt 2 after repair |
| Controlled dispatcher fault | Message moved to DLQ after receive retries; redrive succeeded; queues returned to zero |
| Two employees | Separate lists; own record HTTP 200, other employee’s metadata/results/source HTTP 404 |
| Download outputs | Original, TXT and JSON download workflow demonstrated |
| Monitoring | Four alarms, GuardDuty scan metric, dedicated security and failure notifications |
| Cleanup | Not yet verified |

**[Complete acceptance test matrix](docs/TESTING.md)** · [Illustrated walkthrough](docs/DEPLOYMENT.md) · [Evidence index](docs/EVIDENCE.md) · [All actual recordings](evidence/videos/README.md)

## Repository map and reproducibility

| Path | Purpose |
|---|---|
| [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) | **Start here:** chronological commands, real inline screenshots, verification results and videos |
| [docs/TESTING.md](docs/TESTING.md) | Acceptance matrix with expected/actual result, evidence and status |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Architecture and service relationships |
| [infrastructure/](infrastructure/README.md) | Three successive CloudFormation versions, source, build scripts and tests |
| [application/](application/README.md) | Synthetic documents and portal ownership test client |
| [architecture/](architecture/index.html) | Four editable AWS-icon diagrams, animated preview, video and standalone explorer |
| [docs/SECURITY.md](docs/SECURITY.md) | Authentication, authorization, malware gate and limitations |
| [docs/OPERATIONS.md](docs/OPERATIONS.md) | Metrics, alarms, troubleshooting and redrive |
| [docs/COST-OPTIMIZATION.md](docs/COST-OPTIMIZATION.md) | Cost drivers and safe idle-state practices |
| [docs/CLEANUP.md](docs/CLEANUP.md) | Safe resource teardown and verification |
| [docs/VALIDATION.md](docs/VALIDATION.md) | Local package and real evidence validation scope |
| [docs/EVIDENCE.md](docs/EVIDENCE.md) | Ordered screenshot references and video index |
| [docs/PUBLICATION.md](docs/PUBLICATION.md) | GitHub publication instructions |
| [docs/REFERENCES.md](docs/REFERENCES.md) | Official AWS documentation and icon attribution |

Use an authorized AWS sandbox, AWS CloudShell in us-east-1, AWS CLI v2 and Python 3. Follow the [illustrated runbook](docs/DEPLOYMENT.md) in order. Each version updates the **same** project stack; do not apply an older foundation template to the finished portal. Local mocked tests passed (13 + 18 + 27); generated templates matched their rebuilds.

## Operational decisions and limitations

The project intentionally avoids continuous compute instances, NAT gateways and database servers; consumption-based services can still charge for requests, object versions, pages scanned, logs and alarms. Review the [cost guide](docs/COST-OPTIMIZATION.md) and actual billing. The [cleanup guide](docs/CLEANUP.md) gives scoped teardown steps; neither current live resource state nor zero remaining cost was verified during package assembly.

The project demonstrates reproducible infrastructure, OCR integration, asynchronous workflows, scoped malware controls, individual authorization, controlled resilience testing, and operational diagnosis. Production use would require additional environment-specific review and controls. The [security guide](docs/SECURITY.md) and [operations guide](docs/OPERATIONS.md) discuss the implemented boundaries.

**Designed and implemented by SRKN · Awesome IT Support (AITS)**
