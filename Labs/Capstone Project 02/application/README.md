# Application and demo documents

The deployable HTML, CSS and JavaScript live in [the final infrastructure's web directory](../infrastructure/docflow-enterprise-portal/web/). Do not edit generated configuration containing live environment values in the public repo. The [synthetic documents](aits-demo-documents/) include purchase order, receipt JPEG, incident report, cloud change request, service invoice and an intentionally malformed PDF. The EICAR file is not shipped; see the [illustrated EICAR and storage-denial test](../docs/DEPLOYMENT.md#s03-and-s04-eicar-detection-and-s3-read-denial).

The [ownership-check script](owner-isolation-check.js) is an optional test snippet for the operator's own portal. Only run code you have reviewed in your own lab, on the deployed trusted origin, with two synthetic accounts. Supply a finance document ID via the function argument.
