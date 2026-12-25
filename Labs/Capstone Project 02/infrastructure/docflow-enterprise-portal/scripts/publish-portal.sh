#!/usr/bin/env bash
# Re-publish static assets and generated public deployment configuration.
set -euo pipefail
export AWS_PAGER=""
export AWS_DEFAULT_REGION=us-east-1
export AWS_REGION=us-east-1
STACK=docflow-enterprise
cd "$(dirname "${BASH_SOURCE[0]}")/.."
output() { aws cloudformation describe-stacks --stack-name "$STACK" --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue | [0]" --output text; }
SITE=$(output PortalBucket); API=$(output ApiEndpoint); PORTAL=$(output PortalUrl); AUTH=$(output PortalAuthUrl); CLIENT=$(output PortalClientId)
DIST=$(output PortalDistributionId)
[[ -n "$SITE" && "$SITE" != None && "$API" == https://* && "$PORTAL" == https://* && "$AUTH" == https://* && "$CLIENT" != None && "$DIST" != None ]] || { echo "Stop: portal stack outputs are missing."; exit 1; }
PHYSICAL=$(aws cloudformation describe-stack-resource --stack-name "$STACK" --logical-resource-id PortalSiteBucket --query 'StackResourceDetail.PhysicalResourceId' --output text)
[[ "$SITE" == "$PHYSICAL" ]] || { echo "Stop: portal bucket verification failed."; exit 1; }
TMP=$(mktemp)
trap 'rm -f "$TMP"' EXIT
python3 - "$API" "$PORTAL" "$AUTH" "$CLIENT" > "$TMP" <<'PY'
import json, sys
api, portal, auth, client = sys.argv[1:]
print("window.DOCFLOW_CONFIG = "+json.dumps({"apiUrl":api.rstrip("/"),"portalUrl":portal,"authUrl":auth.rstrip("/"),"clientId":client})+";")
PY
aws s3 cp web/styles.css "s3://$SITE/styles.css" --content-type 'text/css; charset=utf-8' --cache-control 'no-cache'
aws s3 cp web/app.js "s3://$SITE/app.js" --content-type 'application/javascript; charset=utf-8' --cache-control 'no-cache'
aws s3 cp web/aits-logo.webp "s3://$SITE/aits-logo.webp" --content-type image/webp --cache-control 'public, max-age=3600'
aws s3 cp "$TMP" "s3://$SITE/config.js" --content-type 'application/javascript; charset=utf-8' --cache-control 'no-store'
aws s3 cp web/index.html "s3://$SITE/index.html" --content-type 'text/html; charset=utf-8' --cache-control 'no-store'
aws cloudfront wait distribution-deployed --id "$DIST"
echo "Portal published. Open: $PORTAL"
