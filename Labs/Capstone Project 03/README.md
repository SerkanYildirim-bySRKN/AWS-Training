<p align="center"><img src="assets/banner.png" alt="AITS Sentinel Cloud Security — Capstone Project 03, by SRKN" width="100%"></p>

# Capstone Project 03 — AITS Sentinel Cloud Security

**AWS Security Monitoring, Data Classification & Access Governance**

## Project overview

AITS (Awesome IT Support) introduced DocFlow Enterprise to manage employee document submissions, malware screening, text extraction and retrieval. The preceding [Capstone 02 project](../Capstone%20Project%2002/README.md) established this business platform. As employees began using it for shared business records, the organization needed to know whether its cloud activity could be investigated, whether stored documents contained confidential information and whether employees were accessing that information appropriately.

My initial objective was to build an independent AWS security layer around DocFlow, named **Sentinel**. I designed a regional audit foundation with AWS CloudTrail, a sensitive-data discovery capability with Amazon Macie and an event-driven pipeline that records findings and informs the security team. This kept security monitoring separate from the existing document processing workflow.

The discovery tests revealed a second business requirement: identifying a confidential document did not prevent an employee from downloading it. AITS needed a central company document catalogue that everyone could discover, without granting everyone access to the contents. I extended the solution with department-based identity, document-specific authorization and protected original and extracted-text views. Finance could read an approved confidential report; IT could see only that it existed. Neither could use the normal download or export routes. Ordinary shared documents retained their existing functionality.

The final requirement was accountability. AITS wanted the security team to know who requested confidential information, which action was attempted and whether access was allowed or denied. I integrated employee-specific security notifications and CloudWatch audit records into the existing Sentinel monitoring design. The resulting solution demonstrates how audit visibility, data classification, application authorization and security operations work together to address evolving enterprise requirements, without attempting to build an entire commercial SIEM or SOAR product.

## Final architecture

<p align="center"><a href="https://serkanyildirim-bysrkn.github.io/AWS-Training/Labs/Capstone%20Project%2003/architecture/"><img src="architecture/Sentinel-AWS-Architecture.gif" alt="Animated overview of the final Sentinel AWS architecture and its six detailed views" width="100%"></a></p>

**[Launch the interactive architecture explorer](https://serkanyildirim-bysrkn.github.io/AWS-Training/Labs/Capstone%20Project%2003/architecture/)** · [Offline HTML explorer](architecture/index.html) · [Static overview](architecture/diagrams/overview.png)

Explore the six views: Overview, Audit, Data Discovery, DocFlow Integration, Identity & Access, and Monitoring. Select any component to highlight its connected flow and see its purpose, configuration, security considerations and relevant AWS documentation. The explorer uses the same interface and visual conventions as the earlier AITS capstone architectures.

## From the original requirement to the final solution

### Phase 1 — Design the security foundation

The initial business requirements were to retain independent evidence of cloud activity, discover confidential data in approved document storage and notify a security administrator of relevant findings. I proposed a security architecture alongside the existing DocFlow deployment rather than replacing it.

<p align="center"><a href="architecture/diagrams/proposed.png"><img src="architecture/diagrams/proposed.png" alt="Initial proposed Sentinel architecture with audit, data discovery and security event processing" width="100%"></a></p>

*Reconstructed planning diagram showing the original security concept. The final architecture above reflects the additional governance requirements.*

| Requirement | Architecture decision | Reason |
|---|---|---|
| Investigate cloud activity | CloudTrail with dedicated private S3 audit storage | Preserve a separate record of in-scope AWS management events. |
| Discover confidential information | Macie, custom data identifier and encrypted detailed-results repository | Identify defined business-sensitive patterns independently of malware screening. |
| Record and notify on findings | EventBridge, SQS, Lambda, DynamoDB and SNS | Decouple discovery from processing, retain finding context and alert authorized administrators. |
| Protect existing business operations | Separate security stack and monitor-only DocFlow event branch | Add security visibility without automatically changing business documents. |

#### Audit visibility

I configured CloudTrail to deliver regional management-event records into a dedicated, private, encrypted and versioned S3 repository. Actual delivery was verified. This provides an evidence source for investigating management activity; it is not a claim that every object access or suspicious action is automatically detected.

<p align="center"><a href="evidence/02-audit-log-delivery.png"><img src="evidence/02-audit-log-delivery.png" alt="CloudTrail audit files delivered to S3" width="900"></a></p>

*Verified delivery of CloudTrail audit files to the separate S3 repository.*

#### Sensitive-data discovery

A malware-clean document can still contain sensitive information. I used Macie to analyze a selected set of synthetic business documents against a custom AITS confidential identifier. A separate S3 repository encrypted with a customer-managed KMS key stores detailed discovery results.

<p align="center"><a href="evidence/13-custom-identifier.webp"><img src="evidence/13-custom-identifier.webp" alt="Macie custom data identifier for AITS confidential references" width="900"></a></p>

*The custom identifier detects the defined synthetic confidentiality pattern.*

A genuine classification finding enters Sentinel through a scoped EventBridge rule, an SQS queue and a Lambda handler. The handler records the event in DynamoDB and sends an SNS notification. The DocFlow branch intentionally takes no action against the source object. A limited sandbox containment proof was also tested independently, but broader incident response and recovery are reserved for a separate project.

<p align="center"><a href="evidence/43-monitor-only-notification.webp"><img src="evidence/43-monitor-only-notification.webp" alt="Sentinel notification confirming monitor-only handling of a DocFlow finding" width="900"></a></p>

*The genuine DocFlow finding was recorded and notified without modifying the document.*

### Phase 2 — Apply classification and governance to the business application

#### Requirement 1: Make classification meaningful in DocFlow

Macie findings provide security context, but a missing finding is not enough to establish that a particular file was analyzed without matches. I used completed detailed discovery results to verify the exact stored object version before projecting classification into DynamoDB. This is a deliberately approved reconciliation workflow, not automatic classification of every upload.

| Selected business document | Custom identifier matches | Classification |
|---|---:|---|
| AITS Confidential Customer Report.pdf | 3 | Confidential |
| AITS Public Service Overview.pdf | 0 | No matches |

<p align="center"><a href="evidence/50-live-docflow-classification.webp"><img src="evidence/50-live-docflow-classification.webp" alt="DocFlow displays the confidential and no-match classification results" width="100%"></a></p>

*The original application now displays the classification of both analyzed documents.*

**Architectural finding:** the existing owner-based retrieval model still allowed the original uploader to download the classified report. The classification label informed employees, but it did not enforce a business access decision. This made a separate authorization policy necessary.

#### Requirement 2: Separate document discovery from content access

The organization wanted a company-wide document catalogue, not separate copies of a confidential report for each department. I retained the existing Cognito employee identities and introduced department groups. The document's classification and its explicit access policy are distinct records: one describes the analyzed information; the other determines who may view or export it.

<p align="center"><a href="evidence/60-cognito-department-groups.webp"><img src="evidence/60-cognito-department-groups.webp" alt="Cognito Finance, HR and IT department groups" width="900"></a></p>

*Finance and IT were assigned to separate groups for the access demonstration. HR was defined for future use.*

The confidential report is visible in **Company documents** to both authenticated employees, but only the approved Finance group can retrieve its protected contents. IT receives restricted catalogue metadata. The report's original uploader receives no exception from that policy.

#### Requirement 3: Provide protected viewing without normal exports

Finance needed to work with the report without using the normal file downloads. I introduced a protected in-dialog viewer for the original document and extracted text. The API evaluates the document's classification, exact-version policy and current authenticated employee group on each content request. It returns only an authorized page representation to Finance, never a confidential original download URL. Both employees receive HTTP 403 if they attempt the application's source or result export endpoints.

<table>
<tr><th>Finance — authorized protected view</th><th>IT — restricted catalogue information</th></tr>
<tr><td><a href="evidence/62-finance-confidential-preview.webp"><img src="evidence/62-finance-confidential-preview.webp" alt="Finance sees the protected original in the company catalogue"></a></td><td><a href="evidence/61-it-confidential-restricted.webp"><img src="evidence/61-it-confidential-restricted.webp" alt="IT sees only confidential classification and restricted access"></a></td></tr>
</table>

Both roles continue to see the normal download controls for the explicitly shared, no-match public document.

<p align="center"><a href="evidence/63-finance-public-download-controls.webp"><img src="evidence/63-finance-public-download-controls.webp" alt="Normal original, text and JSON download controls for public shared document" width="100%"></a></p>

*The public control remains available to authenticated employees; it is not published to the internet.*

This is application-level view-only control, not digital rights management. A browser must receive a representation of authorized content to display it; screenshots or other capture methods cannot be guaranteed to be prevented.

#### Requirement 4: Identify confidential access activity

The final business requirement extended prevention into operational monitoring. The security team needed to know who requested confidential content, which action occurred and whether it was allowed. I integrated the DocFlow API with Sentinel's existing SNS security topic and verified employee identity and current group membership through Cognito.

For known confidential documents, the API produces notifications for qualifying metadata requests, protected-page requests and denied exports. The notice identifies the employee, group, document, requested action, outcome, HTTP status and UTC timestamp. CloudWatch retains correlated pseudonymous principal references for investigation. No confidential page contents, credentials or download links are included.

<table>
<tr><th>Finance — original preview allowed</th><th>IT — original download denied</th></tr>
<tr><td><a href="evidence/68-finance-preview-email.webp"><img src="evidence/68-finance-preview-email.webp" alt="SNS notice for Finance original preview HTTP 200"></a></td><td><a href="evidence/70-it-denied-download-email.webp"><img src="evidence/70-it-denied-download-email.webp" alt="SNS notice for IT original download HTTP 403"></a></td></tr>
</table>

*Actual security notifications distinguish an authorized preview from an unsuccessful download attempt.*

## Business validation

The final demonstration used the same two documents and two employee personas to test the business policy rather than relying on hidden user-interface controls.

| Tested action | Finance | IT |
|---|---|---|
| Confidential catalogue listing | Visible | Visible — limited metadata |
| Original protected preview | Allowed · HTTP 200 | Denied · HTTP 403 |
| Extracted-text protected preview | Allowed · HTTP 200 | Denied · HTTP 403 |
| Confidential original download | Denied · HTTP 403 | Denied · HTTP 403 |
| Confidential result export | Denied · HTTP 403 | Denied · HTTP 403 |
| Shared public document | Normal access | Normal access |
| Confidential activity notification | Identifies request and outcome | Identifies request and outcome |

<table>
<tr><th>Finance — backend authorization</th><th>IT — backend authorization</th></tr>
<tr><td><a href="evidence/66-finance-api-authorization.webp"><img src="evidence/66-finance-api-authorization.webp" alt="Direct API checks for Finance"></a></td><td><a href="evidence/65-it-api-authorization.webp"><img src="evidence/65-it-api-authorization.webp" alt="Direct API checks for IT"></a></td></tr>
</table>

*All ten direct HTTP checks matched the intended policy. Live API endpoint identifiers are redacted.*

CloudWatch Logs Insights independently confirmed that seven confidentiality notifications were published in the selected 30-minute test window, with no matching publication failures in that window. Actual emails were received for allowed Finance preview, restricted IT metadata and denied original-download requests by both employees.

<p align="center"><a href="evidence/72-cloudwatch-alert-publication.webp"><img src="evidence/72-cloudwatch-alert-publication.webp" alt="CloudWatch Logs Insights results showing seven published confidential activity alerts" width="100%"></a></p>

*Server-side audit evidence confirms the observed notification publication events. A preview request does not prove a human read the document; an HTTP 403 records a denied attempt, not a successful download.*

## Outcome

Sentinel extends the existing business platform from malware screening and private employee document storage to a governed company document catalogue with sensitive-data visibility, department-specific access, enforced export restrictions and identifiable security activity. The final design preserves ordinary document access, separates discovery from authorization, and provides administrators with evidence to investigate the demonstrated activity.

The project demonstrates enterprise security architecture decisions using a controlled AWS environment. It does not claim production readiness, continuous classification of every upload, universal activity detection or complete data-loss prevention. A future capstone will separately address incident response, containment strategy and recovery.

## Supporting architecture documentation

- [Architecture and AWS service decisions](docs/ARCHITECTURE.md) — responsibilities, integration boundaries and design trade-offs.
- [Security and governance model](docs/SECURITY.md) — catalogue policy, protected previews and limitations.
- [Validation and evidence](docs/VALIDATION.md) — actual tests, evidence links and technical context.
- [Operational considerations](docs/OPERATIONS.md) — monitoring, retention, costs and future improvements.
- [Selected infrastructure examples](infrastructure/README.md) — sanitized CloudFormation excerpts illustrating design patterns, not deployment instructions.
- [AWS references](docs/REFERENCES.md) — official service documentation.

*This project is presented as an architectural case study. Full deployment packages, application source, account-specific configuration and engineering troubleshooting records are maintained separately from the public portfolio.*
