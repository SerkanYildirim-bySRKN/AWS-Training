#!/usr/bin/env bash
# Update the verified existing DocFlow stack and publish the private-origin portal.
set -euo pipefail
export AWS_PAGER=""
export AWS_DEFAULT_REGION=us-east-1
export AWS_REGION=us-east-1
STACK=docflow-enterprise
cd "$(dirname "${BASH_SOURCE[0]}")/.."
output() {
    aws cloudformation describe-stacks --stack-name "$STACK" --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue | [0]" --output text
}
STATUS=$(aws cloudformation describe-stacks --stack-name "$STACK" --query 'Stacks[0].StackStatus' --output text)
case "$STATUS" in CREATE_COMPLETE|UPDATE_COMPLETE|UPDATE_ROLLBACK_COMPLETE) ;; *) echo "Stop: existing stack status is $STATUS"; exit 1;; esac
OUT=$(output OutputBucket)
IN=$(output InputBucket)
WORKFLOW=$(output WorkflowArn)
PLAN=$(output MalwareProtectionPlanId)
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
[[ "$IN" == "docflow-enterprise-$ACCOUNT-us-east-1-input" && "$OUT" == "docflow-enterprise-$ACCOUNT-us-east-1-output" && "$WORKFLOW" != None && "$PLAN" != None ]] || { echo "Stop: verified security stack not found."; exit 1; }
SCAN=$(aws guardduty get-malware-protection-plan --malware-protection-plan-id "$PLAN" --query Status --output text)
[[ "$SCAN" == ACTIVE ]] || { echo "Stop: Malware Protection plan is $SCAN."; exit 1; }
[[ "$(aws stepfunctions list-executions --state-machine-arn "$WORKFLOW" --status-filter RUNNING --query 'length(executions)' --output text)" == 0 ]] || { echo "Stop: running document workflows found."; exit 1; }
for OUTPUT_KEY in IntakeQueueUrl DLQUrl; do
    Q=$(output "$OUTPUT_KEY")
    COUNTS=$(aws sqs get-queue-attributes --queue-url "$Q" --attribute-names ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible ApproximateNumberOfMessagesDelayed --query 'Attributes.*' --output json)
    [[ "$(printf '%s' "$COUNTS" | python3 -c 'import json,sys; print(sum(map(int,json.load(sys.stdin))))')" == 0 ]] || { echo "Stop: $OUTPUT_KEY has messages."; exit 1; }
done
DOMAIN=$(aws cloudformation describe-stacks --stack-name "$STACK" --query "Stacks[0].Parameters[?ParameterKey=='PortalDomainPrefix'].ParameterValue | [0]" --output text)
if [[ "$DOMAIN" == None || -z "$DOMAIN" ]]; then
    DOMAIN="aits-docflow-$(python3 -c 'import secrets; print(secrets.token_hex(6))')"
fi
echo "Preflight passed: protected stack, empty queues, no active executions."
echo "Updating existing $STACK with the employee portal. CloudFront creation can take several minutes."
aws cloudformation deploy \
  --template-file template.yaml \
  --stack-name "$STACK" \
  --region us-east-1 \
  --s3-bucket "$OUT" \
  --s3-prefix cloudformation-updates/portal \
  --capabilities CAPABILITY_IAM \
  --parameter-overrides InjectDispatcherFailure=false InjectWorkflowFailure=false PortalDomainPrefix="$DOMAIN" \
  --no-fail-on-empty-changeset
TABLE=$(output DocumentsTable)
echo "Waiting for the employee document index to become ACTIVE..."
INDEX=""
for ((i=0;i<120;i++)); do
    INDEX=$(aws dynamodb describe-table --table-name "$TABLE" --query "Table.GlobalSecondaryIndexes[?IndexName=='OwnerCreatedIndex'].IndexStatus | [0]" --output text)
    [[ "$INDEX" == ACTIVE ]] && break
    sleep 10
done
[[ "$INDEX" == ACTIVE ]] || { echo "Stop: index not active yet. Rerun the script once ACTIVE."; exit 1; }
echo "Waiting for the Cognito login domain..."
DOMAIN_STATUS=""
for ((i=0;i<60;i++)); do
    DOMAIN_STATUS=$(aws cognito-idp describe-user-pool-domain --domain "$DOMAIN" --query 'DomainDescription.Status' --output text)
    [[ "$DOMAIN_STATUS" == ACTIVE ]] && break
    sleep 10
done
[[ "$DOMAIN_STATUS" == ACTIVE ]] || { echo "Stop: login domain not active yet. Rerun when ACTIVE."; exit 1; }
SCAN=$(aws guardduty get-malware-protection-plan --malware-protection-plan-id "$PLAN" --query Status --output text)
[[ "$SCAN" == ACTIVE ]] || { echo "Stop: Malware Protection plan is $SCAN after update."; exit 1; }
echo "Publishing application assets to the private portal bucket..."
bash scripts/publish-portal.sh
echo "Deployment verification:"
aws cloudformation describe-stacks --stack-name "$STACK" --query 'Stacks[0].StackStatus' --output text
echo "GuardDuty: $SCAN | OwnerCreatedIndex: $INDEX | Cognito domain: $DOMAIN_STATUS"
echo "Portal URL: $(output PortalUrl)"
echo "Next: create an employee account with bash scripts/create-employee.sh"
