# Application source

[← Project README](../README.md)

`app.py` is extracted verbatim from the `APP_PY` heredoc in the CloudFormation launch template. `requirements.txt` records the dependency version ranges used by User Data. This folder is for source review; the deployment installs the embedded application and configures systemd, IAM, networking and logging through the template. The app depends on environment variables `AWS_REGION`, `TABLE_NAME`, `ATTACHMENT_BUCKET`, and optional `INSTANCE_LABEL`, along with authorized AWS credentials (normally the EC2 instance profile). It is a restricted synthetic-data demo and must not be exposed as a standalone public application. No credentials or deployment-specific parameter file are included. The extracted source was syntax checked, not redeployed or independently runtime tested.
