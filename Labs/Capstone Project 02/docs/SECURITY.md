# Security controls and boundaries

| Area | Implemented control |
|---|---|
| Employee identity | Cognito administrator-only onboarding using synthetic .example addresses; first login password change, minimum 12 characters and complexity |
| Token flow | Authorization code + PKCE S256; short-lived access token (~30 minutes) stored in sessionStorage; dedicated docflow/documents scope; no embedded client secret and no refresh flow |
| API | API Gateway JWT validation for portal routes; separately IAM-signed operator routes; Lambda derives ownership from stable Cognito sub, not browser-supplied identity |
| Object access | S3 public access block and bucket encryption; HTTPS-only policies; portal OAC to private S3; presigned direct upload and short-lived authorized downloads; origin CORS restrictions |
| Malware gate | GuardDuty Malware Protection for S3 protects incoming/; exact-version result tag checked before extraction; non-clean/absent tags denied from reads except scoped scanner access; tagging rights restricted |
| Failure handling | Unknown/unsupported/inaccessible scan results or timeout fail closed; threat detected is non-retryable; no Textract extraction for blocked object; malformed but clean file handled independently |
| Audit and alerts | CloudWatch logs/metrics/alarms, SNS notifications for dedicated threat/failure events; no real account addresses or credentials in repository |

The malicious-looking file in evidence is the harmless EICAR standard simulation. GuardDuty returned THREATS_FOUND, the bucket's HeadObject request returned 403, and the application reported MalwareDetected with retryable false. Objects are isolated **in place** by private storage and tag-based restrictions, not physically moved to a separate quarantine bucket. GuardDuty Malware Protection only, not the full GuardDuty detector, was enabled in this demo.

The owner-index list and backend ownership checks are independent. A second account saw its own invoice only; requests by the first employee to its metadata/results/source gave 404, reducing existence disclosure. This is test evidence for the examined routes, not proof that all possible requests are secure. IAM operator paths are deliberately a separate trust boundary; permissions must be restricted to approved identities.

**Limitations:** No production accreditation, customer-managed KMS keys, VPC endpoints, enterprise SSO/MFA enforcement, WAF deployment, SIEM integration, or automated incident-response claim. Production design must assess stronger authentication, retention/legal holds, access monitoring, security scanning, quotas, backup/DR, threat model, and privacy as appropriate. Presigned URLs are bearer credentials until expiration; avoid logging/sharing them. S3 scan tags are security-relevant; do not grant users rights to alter them. Previously uploaded objects are not retroactively scanned. Review IAM and policies in the actual templates before deployment.
