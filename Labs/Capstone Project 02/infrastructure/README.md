# Infrastructure source

All three versions are included to reproduce the observed deployment chronology. Each includes the readable template base, generated deployable template, Lambda implementation, scripts, and mocked local tests. Use one stack name, `docflow-enterprise`, in us-east-1.

| Folder | Phase | Defined template resources | Workflow states |
|---|---|---:|---:|
| `docflow-enterprise` | Foundation + IAM client, controlled fault injection | 39 | 14 |
| `docflow-enterprise-security-upgrade` | GuardDuty S3 malware protection and fail-closed scan gate | 41 | 22 |
| `docflow-enterprise-portal` | Final endpoint, Cognito, private S3 portal, CloudFront and owner checks | 58 | 22 |

See [deployment](../docs/DEPLOYMENT.md). Resource counts are definitions in the supplied templates; actual created counts depend on conditions. The final version includes four IAM routes and six JWT routes. The older versions are retained for education only; do not downgrade a live completed stack.
