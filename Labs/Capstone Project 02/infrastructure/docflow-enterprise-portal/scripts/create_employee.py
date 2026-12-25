#!/usr/bin/env python3
"""Create one synthetic employee with an interactively entered temporary password."""
import getpass
import re
import boto3
from botocore.exceptions import ClientError

session = boto3.Session(region_name="us-east-1")
stack = session.client("cloudformation").describe_stacks(StackName="docflow-enterprise")["Stacks"][0]
outputs = {x["OutputKey"]:x["OutputValue"] for x in stack["Outputs"]}
pool = outputs.get("PortalUserPoolId")
if not pool:
    raise SystemExit("Stop: portal user pool was not found.")
email = input("Synthetic employee email (example: operations@aits.example): ").strip().lower()
if not re.fullmatch(r"[a-z0-9._+-]+@[a-z0-9.-]+\.example", email):
    raise SystemExit("For this capstone, use a synthetic .example address.")
password = getpass.getpass("Temporary password (12+ characters, uppercase, lowercase, number and symbol): ")
if (len(password) < 12 or not any(c.isupper() for c in password) or not any(c.islower() for c in password)
        or not any(c.isdigit() for c in password) or not any(not c.isalnum() and not c.isspace() for c in password)):
    raise SystemExit("Password does not meet the configured password policy.")
try:
    user = session.client("cognito-idp").admin_create_user(UserPoolId=pool, Username=email,
            UserAttributes=[{"Name":"email","Value":email},{"Name":"email_verified","Value":"true"}],
            TemporaryPassword=password, MessageAction="SUPPRESS")["User"]
except ClientError as exc:
    raise SystemExit("Employee creation failed: "+exc.response["Error"]["Code"]) from None
finally:
    del password
print("Employee account created:", user.get("UserStatus"))
print("At the first sign-in, Cognito will require a new password. No invitation was emailed.")
print("Portal:", outputs["PortalUrl"])
