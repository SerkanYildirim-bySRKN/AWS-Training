# Security and access governance

[Project overview](../README.md) · [Validation](VALIDATION.md)

## Trust boundaries

- **Identity:** employee authentication is established by the existing Cognito user pool and API Gateway JWT routes. Backend authorization checks active profiles and current group membership.
- **Object identity:** classification applies to the exact analyzed document version, not an arbitrary replacement with the same filename. Completed results are explicitly reconciled; absent findings do not imply safety.
- **Business policy:** an explicit policy controls company-catalogue visibility, viewer entitlement and export access, independent of the stored classification.
- **Content:** source and results remain private. Confidential content is served through the protected-preview route only for an authorized viewer; normal source and result download routes deny both demonstrated roles.
- **Operations:** the application publishes qualifying notices to the designated Sentinel topic using scoped permission. The receiving mailbox needs appropriately authorized subscribers.

## Demonstrated policy

| Control | Confidential company document | Shared no-match control |
|---|---|---|
| Catalogue | Visible to authenticated employees | Visible to authenticated employees |
| Content entitlement | Explicit Finance group | Authorized shared access |
| Unauthorized employee | Limited catalogue metadata only | Normal shared access |
| Original and extracted text | Protected in-dialog page views for Finance | Existing normal details and export controls |
| Source/results export | Denied to both demonstrated roles | Allowed |
| Activity alerts | Qualifying metadata, preview and denied-export requests | Excluded from confidentiality alerts |

Finance and IT are tested synthetic personas; HR is configured but not tested. The confidential report was initially assigned to a departmental workspace, then published to the company catalogue with Finance as the authorized viewer group. This distinguishes discoverability from permission.

## Security limitations

- No-match means no match for the configured custom identifier within the selected scope and analyzed version. It does not certify a file as public, malware-free or safe to disclose. Publication is a separate explicit decision.
- This demonstration did not enable continuous classification or enforce confidential rules proactively on every new upload. Existing private, unclassified documents retain their baseline owner access.
- In-dialog rendering and removal of download controls reduce ordinary exports, but authorized browser users could capture displayed content. This is not DRM.
- The application-level deny is demonstrated on authenticated API routes, not every possible privileged AWS access path. Privileged IAM/S3 access must be governed separately.
- A generated preview does not prove reading; denied downloads are attempts, not successful disclosure. SNS delivery is best effort; publication and receipt are separate observations.
- Classification and access policy do not automatically change or quarantine business objects on a Macie finding. Limited sandbox containment was demonstrated separately; broader incident response and recovery are intentionally outside this project.

No production security certification, penetration-test assurance or large-scale performance claim is made.
