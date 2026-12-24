import os, uuid, logging
from datetime import datetime, timezone
from io import BytesIO
import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError
from flask import Flask, request, redirect, url_for, render_template_string, send_file, abort
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024
logging.basicConfig(level=logging.INFO)
region = os.environ['AWS_REGION']
table = boto3.resource('dynamodb', region_name=region).Table(os.environ['TABLE_NAME'])
s3 = boto3.client('s3', region_name=region)
bucket = os.environ['ATTACHMENT_BUCKET']
node = os.environ.get('INSTANCE_LABEL', 'unknown')
statuses = ('Open', 'In progress', 'Resolved')
priorities = ('Low', 'Medium', 'High', 'Critical')
page = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AITS | CloudOps Enterprise</title><style>
body{margin:0;background:#f1f5f9;color:#17283b;font:15px system-ui,sans-serif}header{background:#232f3e;color:white;padding:24px 5%;border-bottom:4px solid #ff9900}header strong{color:#ffb54c}header h1{margin:6px 0}main{max-width:1100px;margin:24px auto;padding:0 16px}.panel{background:white;border-radius:8px;padding:20px;margin-bottom:18px}h2{font-size:18px}label{display:block;font-weight:600;margin:10px 0 4px}input,select,textarea,button{font:inherit;padding:8px;border:1px solid #bbc7d4;border-radius:5px;max-width:100%;box-sizing:border-box}input[type=text],textarea{width:100%}button{background:#ff9900;font-weight:700;cursor:pointer;border:0}table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:8px;border-bottom:1px solid #e4e9ee;overflow-wrap:anywhere}.scroll{overflow:auto}.muted{color:#53677b;font-size:13px}.critical{color:#b42318}form.inline{display:flex;gap:6px;align-items:center}
</style></head><body><header><strong>AWESOME IT SUPPORT / AITS</strong><h1>CloudOps Enterprise</h1><div>IT service requests & incident management</div></header><main><p class="muted">Training environment • Synthetic data only • Serving instance: {{node}} • Region: {{region}}</p>
<section class="panel"><h2>Create a service request</h2><form method="post" action="{{url_for('create_ticket')}}" enctype="multipart/form-data"><label for="title">Issue title</label><input id="title" name="title" type="text" maxlength="120" required><label for="description">Description (optional)</label><textarea id="description" name="description" maxlength="1000" rows="3"></textarea><div class="grid"><div><label for="priority">Priority</label><select id="priority" name="priority">{% for p in priorities %}<option {% if p=='Medium' %}selected{% endif %}>{{p}}</option>{% endfor %}</select></div><div><label for="attachment">Attachment (optional; max request 5 MiB)</label><input id="attachment" name="attachment" type="file"></div></div><p><button type="submit">Create ticket</button></p></form></section>
<section class="panel"><h2>Service requests</h2><form class="inline" method="get"><label for="status">Status:</label><select id="status" name="status">{% for s in statuses %}<option {% if s==status %}selected{% endif %}>{{s}}</option>{% endfor %}</select><button>Filter</button></form><p class="muted">Most recent 50 matching records. DynamoDB index updates are eventually consistent.</p><div class="scroll"><table><thead><tr><th>Ticket / time</th><th>Issue</th><th>Priority</th><th>Status / update</th><th>File</th></tr></thead><tbody>{% for t in tickets %}<tr><td>{{t.TicketID}}<br><span class="muted">{{t.CreatedAt}}</span></td><td>{{t.Title}}<br><span class="muted">{{t.Description}}</span></td><td class="priority {% if t.Priority=='Critical' %}critical{% endif %}">{{t.Priority}}</td><td><form class="inline" method="post" action="{{url_for('update_ticket',ticket_id=t.TicketID)}}"><select name="status" aria-label="New status">{% for s in statuses %}<option {% if s==t.TicketStatus %}selected{% endif %}>{{s}}</option>{% endfor %}</select><button>Save</button></form></td><td>{% if t.AttachmentKey %}<a href="{{url_for('download_attachment',ticket_id=t.TicketID)}}">Download</a>{% else %}—{% endif %}</td></tr>{% else %}<tr><td colspan="5">No tickets in this status.</td></tr>{% endfor %}</tbody></table></div></section><footer class="muted">AITS capstone • EC2 + ALB + Auto Scaling + DynamoDB + S3</footer></main></body></html>'''

@app.after_request
def headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Cache-Control'] = 'no-store'
    response.headers['Referrer-Policy'] = 'no-referrer'
    return response

@app.get('/health')
def health():
    return {'status': 'ok', 'instance': node, 'region': region}

@app.get('/')
def index():
    status = request.args.get('status', 'Open')
    if status not in statuses:
        abort(400)
    result = table.query(IndexName='StatusCreatedIndex', KeyConditionExpression=Key('TicketStatus').eq(status), ScanIndexForward=False, Limit=50)
    return render_template_string(page, tickets=result.get('Items', []), node=node, region=region, statuses=statuses, priorities=priorities, status=status)

@app.post('/tickets')
def create_ticket():
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    priority = request.form.get('priority', '')
    if not title or len(title)>120 or len(description)>1000 or priority not in priorities:
        abort(400)
    ticket_id = 'AITS-' + uuid.uuid4().hex[:12].upper()
    now = datetime.now(timezone.utc).isoformat(timespec='seconds')
    item = {'TicketID':ticket_id,'Title':title,'Description':description,'Priority':priority,'TicketStatus':'Open','CreatedAt':now,'UpdatedAt':now}
    upload = request.files.get('attachment')
    if upload and upload.filename:
        name = secure_filename(upload.filename)[:150] or 'attachment.bin'
        key = 'attachments/' + ticket_id + '/' + name
        s3.put_object(Bucket=bucket, Key=key, Body=upload.read(), ContentType='application/octet-stream')
        item.update(AttachmentKey=key, AttachmentName=name)
    try:
        table.put_item(Item=item, ConditionExpression='attribute_not_exists(TicketID)')
    except Exception:
        if item.get('AttachmentKey'):
            try: s3.delete_object(Bucket=bucket, Key=item['AttachmentKey'])
            except ClientError: app.logger.exception('Attachment cleanup failed')
        raise
    app.logger.info('Created ticket %s, priority %s', ticket_id, priority)
    return redirect(url_for('index'), code=303)

@app.post('/tickets/<ticket_id>/status')
def update_ticket(ticket_id):
    status = request.form.get('status', '')
    if status not in statuses:
        abort(400)
    try:
        table.update_item(Key={'TicketID':ticket_id}, UpdateExpression='SET TicketStatus=:s, UpdatedAt=:t', ConditionExpression='attribute_exists(TicketID)', ExpressionAttributeValues={':s':status, ':t':datetime.now(timezone.utc).isoformat(timespec='seconds')})
    except ClientError as exc:
        if exc.response['Error']['Code']=='ConditionalCheckFailedException': abort(404)
        raise
    app.logger.info('Updated ticket %s to %s',ticket_id,status)
    return redirect(url_for('index', status=status), code=303)

@app.get('/tickets/<ticket_id>/attachment')
def download_attachment(ticket_id):
    item = table.get_item(Key={'TicketID':ticket_id}, ConsistentRead=True).get('Item', {})
    if not item.get('AttachmentKey'): abort(404)
    obj = s3.get_object(Bucket=bucket, Key=item['AttachmentKey'])
    return send_file(BytesIO(obj['Body'].read()), as_attachment=True, download_name=item['AttachmentName'], mimetype='application/octet-stream', max_age=0)
