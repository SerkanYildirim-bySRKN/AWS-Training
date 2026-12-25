#!/usr/bin/env bash
# Upgrade the existing capstone stack only. Do not run with uploads in progress.
set -euo pipefail
export AWS_PAGER=""
export AWS_DEFAULT_REGION=us-east-1
STACK=docflow-enterprise
cd "$(dirname "${BASH_SOURCE[0]}")/.."
stack_output() {
    aws cloudformation describe-stacks --stack-name "$STACK" --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue | [0]" --output text
}
STATUS=$(aws cloudformation describe-stacks --stack-name "$STACK" --query 'Stacks[0].StackStatus' --output text)
case "$STATUS" in
  CREATE_COMPLETE|UPDATE_COMPLETE|UPDATE_ROLLBACK_COMPLETE) ;;
  *) echo "Stop: existing stack status is $STATUS"; exit 1;;
esac
OUT=$(stack_output OutputBucket)
IN=$(stack_output InputBucket)
WORKFLOW=$(stack_output WorkflowArn)
[[ -n "$OUT" && "$OUT" != None && -n "$IN" && "$IN" != None && "$WORKFLOW" != None ]] || { echo "Stop: existing DocFlow outputs not found."; exit 1; }
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
[[ "$IN" == "docflow-enterprise-$ACCOUNT-us-east-1-input" && "$OUT" == "docflow-enterprise-$ACCOUNT-us-east-1-output" ]] || { echo "Stop: unexpected project bucket names."; exit 1; }
RUNNING=$(aws stepfunctions list-executions --state-machine-arn "$WORKFLOW" --status-filter RUNNING --query 'length(executions)' --output text)
[[ "$RUNNING" == 0 ]] || { echo "Stop: running workflows found ($RUNNING)."; exit 1; }
for OUTPUT_KEY in IntakeQueueUrl DLQUrl; do
  QUEUE=$(stack_output "$OUTPUT_KEY")
  COUNTS=$(aws sqs get-queue-attributes --queue-url "$QUEUE" --attribute-names ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible ApproximateNumberOfMessagesDelayed --query 'Attributes.*' --output json)
  [[ "$(printf '%s' "$COUNTS" | python3 -c 'import json,sys; print(sum(map(int,json.load(sys.stdin))))')" == 0 ]] || { echo "Stop: $OUTPUT_KEY has messages."; exit 1; }
done
echo "Preflight passed: existing stack found; no running workflows or queued messages."
echo "Updating $STACK with malware protection only for incoming/."
aws cloudformation deploy \
  --template-file template.yaml \
  --stack-name "$STACK" \
  --region us-east-1 \
  --s3-bucket "$OUT" \
  --s3-prefix cloudformation-updates/security \
  --capabilities CAPABILITY_IAM \
  --parameter-overrides InjectDispatcherFailure=false InjectWorkflowFailure=false \
  --no-fail-on-empty-changeset
PLAN=$(stack_output MalwareProtectionPlanId)
echo "Malware Protection plan ID: $PLAN"
aws guardduty get-malware-protection-plan --malware-protection-plan-id "$PLAN" \
  --query '{Status:Status,StatusReasons:StatusReasons,ProtectedResource:ProtectedResource,Actions:Actions}' --output json
echo "Wait for plan Status ACTIVE before submitting new files."
