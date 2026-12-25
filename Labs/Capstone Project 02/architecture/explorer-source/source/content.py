"""Editorial content for the DocFlow architecture explorer.

The Overview explains the AWS service, Purpose explains its role in this
project, Configuration lists the actual deployment settings, and How it works
describes the integration. Security is included only when it adds context.
The official AWS documentation links are destinations, not runtime dependencies.
"""
DOCS={
 'cloudfront':'https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html',
 's3':'https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html',
 'cognito':'https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools.html',
 'api':'https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api.html',
 'lambda':'https://docs.aws.amazon.com/lambda/latest/dg/welcome.html',
 'ddb':'https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html',
 'guard':'https://docs.aws.amazon.com/guardduty/latest/ug/gdu-malware-protection-s3.html',
 'eb':'https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-what-is.html',
 'sqs':'https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/welcome.html',
 'dlq':'https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html',
 'sfn':'https://docs.aws.amazon.com/step-functions/latest/dg/welcome.html',
 'textract':'https://docs.aws.amazon.com/textract/latest/dg/what-is.html',
 'cw':'https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html',
 'sns':'https://docs.aws.amazon.com/sns/latest/dg/welcome.html',
 'iam':'https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html',
 'cfn':'https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html',
}
ALIASES={
 'cloudfront':['Amazon CloudFront','CloudFront'],
 's3':['Amazon Simple Storage Service','Amazon S3','S3'],
 'cognito':['Amazon Cognito','Cognito'],
 'api':['Amazon API Gateway','API Gateway'],
 'lambda':['AWS Lambda','API Lambda','Dispatcher Lambda','Worker Lambda','Lambda'],
 'ddb':['Amazon DynamoDB','DynamoDB'],
 'guard':['GuardDuty Malware Protection for S3','Malware Protection for S3','Amazon GuardDuty','GuardDuty'],
 'eb':['Amazon EventBridge','EventBridge'],
 'sqs':['Amazon Simple Queue Service','Amazon SQS','SQS'],
 'dlq':['SQS dead-letter queue','dead-letter queues','dead-letter queue','SQS DLQ','DLQ'],
 'sfn':['AWS Step Functions','Step Functions'],
 'textract':['Amazon Textract','Textract'],
 'cw':['Amazon CloudWatch','CloudWatch'],
 'sns':['Amazon Simple Notification Service','Amazon SNS','SNS'],
 'iam':['AWS Identity and Access Management','AWS IAM','IAM'],
 'cfn':['AWS CloudFormation','CloudFormation'],
}
DOC_TERMS={term:DOCS[key] for key,terms in ALIASES.items() for term in terms}
D={}
def comp(key,title,category,icon,doc,overview,purpose,config,how,security=None):
    D[key]=dict(title=title,category=category,icon=icon,docs=DOCS[doc] if doc else None,
        overview=overview,purpose=purpose,config=config,how=how,security=security)

comp('employee','Employee browser','Employee access','users',None,
 'The employee browser is the client application, not an AWS service. It renders the workspace, lets users choose files and calls the application API over HTTPS. The browser can use a temporary access token to identify a signed-in employee and a presigned storage request to transfer a file without possessing AWS account credentials.',
 'Provide one workspace for employees to submit business documents, monitor security screening and extraction, and retrieve their own results.',
 [['Identity','Cognito user pool'],['Accepted files','PDF, JPEG, PNG · up to 10 MB'],['Access token','30 minutes'],['Upload method','Direct presigned S3 POST']],
 ['Load the branded portal from CloudFront and authenticate using Cognito hosted sign-in.','Send the access token to API Gateway to create a document submission.','Upload the file directly to S3 using the returned presigned POST.','Check the document status. Download results only when processing is completed and the document belongs to the signed-in employee.'],
 'A browser is untrusted: the server verifies the token and checks ownership independently. A user cannot authorize access simply by modifying the page or a request.')

comp('cloudfront','Amazon CloudFront','Global delivery','cloudfront','cloudfront',
 'Amazon CloudFront is a content delivery network (CDN). It delivers content from a distributed network of edge locations and can cache repeated requests near users. It supports HTTPS, different types of origins, and access controls that let a website use private origin storage instead of exposing the storage directly.',
 'Publish the DocFlow employee portal at one HTTPS address while keeping its static S3 origin private. CloudFront serves the user interface, not the employee document-processing API.',
 [['Origin','Private S3 regional endpoint'],['Origin access','Origin Access Control (OAC)'],['Default root','index.html'],['Viewer protocol','HTTPS'],['Scope','Global distribution']],
 ['The employee requests the portal URL.','CloudFront delivers the available cached assets or requests them from the private S3 origin.','The loaded application makes separate requests to Cognito and API Gateway.'],
 'Origin Access Control signs requests to the bucket. Its policy limits origin access to the intended distribution; employee identity and document permissions are enforced separately.')

comp('site','Amazon S3 · Portal','Static storage','s3','s3',
 'Amazon S3 is managed object storage. Files are stored as objects identified by keys within a bucket, rather than as a conventional web server filesystem. S3 can store HTML, JavaScript, stylesheets and images; when paired with CloudFront, those assets can be delivered from a private origin.',
 'Store the portal front-end assets separately from business documents and extraction results, eliminating the need to maintain a dedicated website server.',
 [['Contents','HTML, CSS, JavaScript, branding'],['Public access','Blocked'],['Encryption','SSE-S3 (AES-256)'],['Authorized origin','CloudFront OAC']],
 ['The deployment publishes the portal files to the bucket.','CloudFront retrieves objects through its signed origin requests.','The browser executes the static application. Document uploads and processing use other services.'],
 'This is a private S3 REST origin, not public S3 website hosting. No employee documents are stored in the portal bucket.')

comp('cognito','Amazon Cognito','Identity','cognito','cognito',
 'Amazon Cognito provides managed authentication and identity for web and mobile applications. A user pool stores application users and supports sign-in, password policies and standards-based tokens. Applications can use those tokens to prove a user’s identity to an API without directly handling AWS IAM credentials.',
 'Give DocFlow employees individual sign-in accounts and a stable identity that the backend can use to isolate their documents.',
 [['Onboarding','Administrator-created users'],['Sign-in flow','OAuth authorization code + PKCE S256'],['Access token','30 minutes'],['Password policy','12+ characters, complexity'],['API scope','docflow/documents']],
 ['The browser redirects the employee to Cognito hosted sign-in.','Cognito authenticates the employee and returns an authorization code.','The browser exchanges the code using PKCE and receives an access token.','API Gateway validates the token on employee routes; the backend uses its subject identifier for ownership checks.'],
 'The public browser client has no embedded client secret. PKCE protects the code exchange, and first-time users must replace their temporary password.')

comp('api','Amazon API Gateway','API entry','api','api',
 'Amazon API Gateway provides a managed entry point for application APIs. It accepts HTTP requests, applies configured authorization rules, and routes requests to a backend such as AWS Lambda. An HTTP API is useful when an application needs straightforward request routing and authentication without operating a dedicated API server.',
 'Expose document submission, status, listing and retrieval actions through one API while keeping employee and operator authorization separate.',
 [['API type','HTTP API'],['Employee routes','JWT authorizer + dedicated scope'],['Operator routes','IAM / SigV4'],['Backend integration','API Lambda']],
 ['An employee sends a request bearing a Cognito access token. An approved operator instead signs the operator request with IAM credentials.','API Gateway applies the authorization rules for the requested route.','Accepted requests reach API Lambda, which validates input and checks document ownership.'],
 'A valid token provides access to the API, not automatic access to every document. Per-document authorization remains a backend responsibility.')

comp('apiworker','AWS Lambda · API','Serverless API logic','lambda','lambda',
 'AWS Lambda runs application code on demand without a dedicated server. It can be called synchronously by API Gateway, return an HTTP response and communicate with other AWS services using its execution role. Separating request handling from long-running processing lets a web application respond quickly instead of holding a connection open until a background job finishes.',
 'Handle document submissions, owner-authorized queries and temporary upload or retrieval permissions; leave extraction to the asynchronous pipeline.',
 [['Runtime','Python 3.12'],['Execution limits','15s · 256 MB'],['Upload limit','10 MB · 300s presigned POST'],['Metadata','DynamoDB + owner index'],['Retrieval','Short-lived authorized URLs']],
 ['Validate the content type and size, and create a pending document record in DynamoDB.','Return a presigned S3 POST so the browser uploads bytes without passing them through Lambda.','For later requests, verify the employee owns the document, then return its state or the authorized download link.'],
 'The backend derives the owner from the verified identity instead of trusting a supplied owner field. A clean, completed record is required for result retrieval; presigned URLs are temporary bearer permissions.')

comp('ddb','Amazon DynamoDB','Document metadata','dynamodb','ddb',
 'Amazon DynamoDB is a fully managed NoSQL database for key-value and document-style records. It supports queries using primary keys and secondary indexes, so an application can retrieve data efficiently by the access patterns it actually needs. On-demand capacity is well suited to workloads that receive requests at varying rates.',
 'Maintain the document lifecycle and each employee’s document list without putting uploaded files or extracted text into the database.',
 [['Capacity mode','On-demand'],['Partition key','documentId'],['Owner index','OwnerCreatedIndex'],['Index keys','owner / createdAt'],['State','Status, scan result, attempt, output references']],
 ['The API creates a PENDING_UPLOAD item with the document owner.','Worker Lambda updates scan, processing and terminal state.','The portal reads the owner index for its dashboard; a request for a specific item is checked against its stored owner.'],
 'The owner index supports efficient lists, but it is not an authorization boundary by itself. The API separately verifies ownership of every requested employee record.')

comp('input','Amazon S3 · Input','Private document storage','s3','s3',
 'Amazon S3 provides durable object storage with support for version identifiers, metadata, object tags, encryption and event notifications. Versioning lets an application distinguish different uploaded versions of a key. Events can initiate downstream work, while tags and bucket policies can help restrict how an object is used.',
 'Receive files directly from employees and establish a storage boundary where newly uploaded documents stay unreadable to the application until screening succeeds.',
 [['Upload location','incoming/<documentId>/…'],['Versioning','Enabled'],['Encryption','SSE-S3 (AES-256)'],['Event destinations','SQS and EventBridge'],['Allowed application read','NO_THREATS_FOUND']],
 ['The browser posts the file directly to the private bucket using a presigned upload.','S3 sends the intake notification to SQS and exposes the upload event used by GuardDuty through EventBridge.','GuardDuty scans the new version and applies the scan-result tag.','Worker Lambda checks that exact version’s tag before validating or extracting the file; non-clean versions remain blocked.'],
 'Bucket policy denies application reads of non-clean or untagged objects, with scoped scanner exceptions. The threat stays isolated in private input storage; there is no separate quarantine bucket.')

comp('guard','Amazon GuardDuty','Malware protection','guard','guard',
 'Amazon GuardDuty helps detect potential security threats in AWS environments. Its Malware Protection for S3 feature automatically scans new objects or object versions in selected buckets and prefixes. The capability can be enabled independently of the broader GuardDuty detector, and can apply a result tag to scanned objects.',
 'Make malware screening a mandatory stage before document content can reach validation and text extraction, without operating our own antivirus servers.',
 [['Feature','Standalone Malware Protection for S3'],['Protected scope','Input bucket / incoming/'],['Result tag','GuardDutyMalwareScanStatus'],['Clean result','NO_THREATS_FOUND'],['Threat result','THREATS_FOUND']],
 ['An S3 upload event reaches the managed GuardDuty scan path via EventBridge.','The service scans the uploaded object version and records the result in its tag.','Worker Lambda waits for a clean result. A threat, unsupported, unsuccessful or timed-out scan cannot advance to Textract.','For a detected threat, the application records MalwareDetected and sends an SNS security notification.'],
 'The exact-version check is reinforced by the bucket’s tag-based read policy. Untagged or non-clean versions are denied. Malware screening is a risk-reduction control, not proof that all possible threats have been eliminated.')

comp('eb','Amazon EventBridge','Event routing','eb','eb',
 'Amazon EventBridge routes events between applications and AWS services. Producers emit events, and rules can match those events and send them to the appropriate destinations. This makes it possible to start multiple independent actions from the same underlying change without coupling them to one application server.',
 'Provide the S3 object-created event path used by GuardDuty Malware Protection for S3; the application’s intake queue receives a separate direct S3 notification.',
 [['Event source','Amazon S3'],['Event type','Object Created'],['Consumer','GuardDuty-managed event path'],['Separate intake','Direct S3 event to SQS']],
 ['A new object is uploaded to the input bucket.','S3 sends an object-created event on the EventBridge path used by GuardDuty.','The managed protection service starts the scan. Independently, the SQS notification initiates the document workflow.','The workflow waits for a valid result tag instead of treating event delivery as proof that a document is clean.'])

comp('intake','Amazon SQS · Intake','Event queue','sqs','sqs',
 'Amazon Simple Queue Service (Amazon SQS) is a managed message queue. It buffers work between producers and consumers, letting the two operate at different speeds. Receiving a message makes it temporarily invisible to other consumers; if the consumer fails before successful completion, the message can become available again.',
 'Decouple S3 uploads from workflow initiation and retain intake messages long enough to recover from dispatcher failures.',
 [['Queue type','Standard'],['Visibility timeout','90 seconds'],['Message retention','4 days'],['Redrive threshold','5 receives'],['Consumer','Dispatcher Lambda']],
 ['S3 places the upload notification in the intake queue.','The Lambda event source mapping invokes Dispatcher Lambda with the message.','A successful dispatch starts the Step Functions workflow. Failed messages become eligible for another receive.','After the configured receive threshold, SQS moves a repeatedly failing message to the dead-letter queue.'],
 'The queue accepts input notifications from the intended S3 bucket; a queued message cannot bypass malware screening.')

comp('dispatch','AWS Lambda · Dispatcher','Event consumer','lambda','lambda',
 'AWS Lambda can consume messages from a queue through an event source mapping. The mapping polls Amazon SQS and invokes the function as work becomes available. This gives asynchronous systems a small event-driven entry point that can retry intake independently of the longer business process it starts.',
 'Transform an S3 object-created notification into an individual Step Functions execution while keeping queue intake separate from document extraction.',
 [['Trigger','SQS intake event source mapping'],['Runtime','Python 3.12'],['Execution limits','15s · 256 MB'],['Action','Start Step Functions execution']],
 ['Receive and parse the object event from SQS.','Identify the document and start its workflow execution; duplicate intake is handled by the application.','If the dispatcher cannot start the workflow, the message is retried through SQS and may move to the dead-letter queue.','After fixing the dispatcher, redrive the original message rather than creating a new document attempt.'])

comp('sfn','AWS Step Functions','Workflow orchestration','sfn','sfn',
 'AWS Step Functions coordinates services through workflows called state machines. Each state represents a task, decision, wait or other control step, and an execution tracks the progress of an individual workflow. It can implement conditional branching, timed waits and retries without keeping one Lambda function running throughout a long process.',
 'Manage the complete DocFlow processing lifecycle, enforcing security screening and validation before starting text extraction and coordinating the recording of success or failure.',
 [['Workflow type','Standard'],['Execution timeout','20 minutes'],['Trigger','Dispatcher Lambda'],['Task execution','Worker Lambda'],['Scan recheck','10 seconds while pending']],
 ['Dispatcher Lambda starts the workflow for the uploaded document.','Ask Worker Lambda to check the exact object version’s scan tag; wait and recheck while the result is pending.','For a clean document, coordinate validation, start Amazon Textract, and poll its asynchronous job.','Finalize outputs and DynamoDB state on success. Stop on malware or invalid input; record the failure and send the appropriate alert.','Retry configured transient task errors. A permitted application retry starts a separate document attempt, while malware and invalid-input failures are not retryable.'],
 'The workflow enforces the order of operations; the worker and S3 policy also enforce the exact-version clean-result requirement independently.')

comp('worker','AWS Lambda · Worker','Document processor','lambda','lambda',
 'AWS Lambda runs bounded units of processing in response to a trigger. A state machine can invoke the same function with different actions across several states, enabling separate checks, API calls and finalization steps. This pattern works well for asynchronous jobs that require time between requests instead of a continuously running server.',
 'Implement security checking, document validation, text extraction requests, result persistence and application-level failure recording for the pipeline.',
 [['Invoker','Step Functions'],['Runtime','Python 3.12'],['Execution limits','90s · 512 MB'],['Extraction','Textract asynchronous text detection'],['Results','S3 TXT / JSON and DynamoDB metadata']],
 ['Read the GuardDuty tag for the exact S3 version and return its status to the workflow.','Verify the clean document is supported and valid; start the asynchronous Textract job.','Poll the job when the workflow requests it, collect text and page results, then write the output files and completion state.','When a document fails, persist the reason and send the appropriate SNS alert. Only explicitly retryable failures can receive a new attempt.'],
 'Worker permissions are limited to the intended resources and operations. Reading or extracting unscanned or non-clean content is blocked; clean files still require format validation.')

comp('textract','Amazon Textract','Text extraction','textract','textract',
 'Amazon Textract is a managed document analysis service that can extract printed text, handwriting, and other structured document information. Its optical character recognition (OCR) and asynchronous APIs let applications work with scanned images or multi-page PDFs without building their own recognition engine. DocFlow uses text detection rather than form or table analysis.',
 'Convert validated, clean business documents into text that employees can read, search and download.',
 [['API','StartDocumentTextDetection'],['Result API','GetDocumentTextDetection'],['Processing','Asynchronous'],['Input','Clean validated PDF, JPEG, PNG'],['Output','Detected lines and page information']],
 ['Worker Lambda submits the clean S3 object version for text detection.','Step Functions coordinates polling until the job reaches a terminal state.','The worker gathers the text and page information and writes the JSON and plain-text output to S3.','If the job fails or times out, the workflow records a failure rather than publishing an incomplete extraction as successful.'])

comp('output','Amazon S3 · Output','Private result storage','s3','s3',
 'Amazon S3 can store generated application artifacts independently of their input objects. Each artifact can be addressed by an object key and protected by encryption and access policies. An application can grant limited-time retrieval of specific objects through presigned URLs without making the bucket publicly accessible.',
 'Separate reusable extraction results from the original documents and provide authorized downloads only after processing succeeds.',
 [['Artifacts','TXT and JSON'],['Writer','Worker Lambda'],['Public access','Blocked'],['Encryption','SSE-S3 (AES-256)'],['Retrieval','Owner-authorized temporary URL']],
 ['Worker Lambda writes the extracted text and JSON to the output bucket.','DynamoDB records completion and output references.','The portal requests the results through API Lambda; after verifying ownership and completed clean status, the backend provides limited-time access.'],
 'Failed or blocked documents are not eligible for extraction downloads. The output bucket also stages deployment templates; neither use requires public object access.')

comp('dlq','Amazon SQS · Dead-letter queue','Intake recovery','sqs','dlq',
 'A dead-letter queue (DLQ) is an Amazon SQS queue used to isolate messages that a source queue repeatedly cannot deliver successfully to a working consumer. Keeping failed messages separate makes investigation possible without indefinitely disrupting normal intake. Redrive can return selected messages to the source queue after the root cause is corrected.',
 'Retain failed DocFlow intake events so an operator can diagnose dispatcher faults, receive alerts and recover the original event without losing the submission.',
 [['Source','SQS intake'],['Receive threshold','5'],['Retention','14 days'],['Encryption','SQS-managed SSE'],['Recovery','Operator-controlled redrive']],
 ['The intake message is received repeatedly without successful dispatch.','SQS moves it into the dead-letter queue after the receive threshold.','CloudWatch detects a visible dead-letter message and SNS can notify the operator.','After the dispatcher problem is repaired, redrive returns the original message to intake. This is different from retrying a failed document workflow.'],
 'Redrive is limited to the authorized source and operators. It is not a mechanism to override the malware or validation gate.')

comp('cw','Amazon CloudWatch','Monitoring','cloudwatch','cw',
 'Amazon CloudWatch collects metrics and logs from AWS resources and applications. Metrics show how a system behaves over time, while logs give context about individual operations. Alarms evaluate configured metric thresholds and can notify operators when a condition changes, providing a way to detect faults without manually watching every resource.',
 'Monitor DocFlow processing, queue health and scan activity; notify operators when configured failure or delay thresholds are reached.',
 [['Application log retention','7 days'],['Workflow alarms','Failed and timed-out executions'],['Queue alarms','Oldest-message age and DLQ visible'],['Scan metric','CompletedScanCount'],['Notification target','SNS']],
 ['Lambda functions publish logs; Step Functions, SQS and GuardDuty expose service metrics.','CloudWatch evaluates the workflow and queue alarms. Operators can inspect the scan metric and application logs to investigate events.','When an alarm changes to its configured alert state, the notification is published to SNS.','An operator combines the alarm with the document state and execution history to diagnose the problem.'])

comp('sns','Amazon SNS','Notifications','sns','sns',
 'Amazon Simple Notification Service (Amazon SNS) is a managed publish/subscribe messaging service. Publishers send a message to a topic, and SNS delivers it to configured subscribers such as email recipients, queues or functions. The publisher does not need to know each recipient, which separates application events from the alert delivery mechanism.',
 'Deliver DocFlow security and processing alerts, as well as broader CloudWatch alarm notifications, to the operator’s confirmed email subscription.',
 [['Topic','DocFlow enterprise alerts'],['Delivery','Confirmed email subscription'],['Application event','document_failed'],['Alert types','Malware / processing failure / metric alarm']],
 ['When the workflow records a document failure, Worker Lambda publishes the relevant application event to SNS.','CloudWatch independently publishes alarm-state notifications to the same topic.','SNS delivers messages to the confirmed subscriber, who can distinguish a specific document problem from an aggregate monitoring alarm.'],
 'Notifications include document identifiers, scan status and failure metadata, not the uploaded document or extracted content.')

comp('iam','AWS Identity and Access Management','Operator and service permissions','iam','iam',
 'AWS Identity and Access Management (IAM) controls which identities and services can perform actions on AWS resources. Policies define permitted or denied operations, and roles provide scoped permissions to trusted users or workloads. For an application running on AWS, roles are an alternative to embedding long-lived access keys in its code.',
 'Authorize approved operator requests and the service-to-service actions DocFlow needs, while keeping employee login independent through Cognito.',
 [['Operator authentication','IAM / SigV4'],['Employee authentication','Cognito JWT (not IAM users)'],['Workload access','Scoped execution roles'],['Scanner access','Restricted scanning and tagging rights']],
 ['Approved operators use IAM-signed requests to separately authorized API routes.','Lambda and Step Functions assume their configured service roles to perform the actions required for each task.','GuardDuty uses its scoped scanner permissions; bucket policies independently protect object reads and tags.'],
 'Permissions are defined per resource and operation, with separate trust boundaries for operators, employees and application components. IAM does not grant employee ownership of a document.')

comp('cfn','AWS CloudFormation','Deployment and configuration','cfn','cfn',
 'AWS CloudFormation provisions and manages infrastructure from declarative templates. A template describes resources, settings and dependencies; a stack represents the managed deployment of those resources. Updating the template allows infrastructure changes to be reviewed, reproduced and applied as a group rather than manually configuring each service.',
 'Build the DocFlow foundation and progressively add malware screening and employee portal capabilities through updates to the same infrastructure stack.',
 [['Stack','docflow-enterprise'],['Region','us-east-1 · CloudFront global'],['Template format','CloudFormation YAML'],['Deployment phases','Foundation → scan gate → portal'],['Controlled recovery options','Test-only fault flags']],
 ['Create the foundation stack with queues, functions, storage, API and workflow.','Update the stack to add GuardDuty malware protection and exact-version read restrictions.','Update the same stack again to add Cognito, CloudFront and the employee portal.','Manage configuration changes through the template; review stack events if an update fails, and reset controlled test fault settings before recovery.'],
 'Access policies and roles are versioned with the infrastructure. The template does not contain employee credentials; recovery controls must not disable the security gate.')
