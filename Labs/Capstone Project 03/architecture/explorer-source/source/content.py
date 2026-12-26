"""Sentinel component details. Reference links explain the AWS capabilities."""
DOCS={
 's3':'https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html',
 'trail':'https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-concepts.html',
 'macie':'https://docs.aws.amazon.com/macie/latest/user/what-is-macie.html',
 'kms':'https://docs.aws.amazon.com/kms/latest/developerguide/overview.html',
 'eb':'https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-what-is.html',
 'sqs':'https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/welcome.html',
 'lambda':'https://docs.aws.amazon.com/lambda/latest/dg/welcome.html',
 'ddb':'https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html',
 'cognito':'https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools.html',
 'api':'https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html',
 'cloudfront':'https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html',
 'guard':'https://docs.aws.amazon.com/guardduty/latest/ug/malware-protection-s3.html',
 'sfn':'https://docs.aws.amazon.com/step-functions/latest/dg/welcome.html',
 'textract':'https://docs.aws.amazon.com/textract/latest/dg/what-is.html',
 'cw':'https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html',
 'sns':'https://docs.aws.amazon.com/sns/latest/dg/welcome.html',
 'iam':'https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html',
 'cfn':'https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html'}
aliases={
 's3':['Amazon S3','S3'],'trail':['AWS CloudTrail','CloudTrail'],'macie':['Amazon Macie','Macie'],
 'kms':['AWS KMS','KMS'],'eb':['Amazon EventBridge','EventBridge'],'sqs':['Amazon SQS','SQS','dead-letter queue'],
 'lambda':['AWS Lambda','Lambda'],'ddb':['Amazon DynamoDB','DynamoDB'],'cognito':['Amazon Cognito','Cognito'],
 'api':['Amazon API Gateway','API Gateway'],'cloudfront':['Amazon CloudFront','CloudFront'],
 'guard':['GuardDuty Malware Protection for S3','GuardDuty'],'sfn':['AWS Step Functions','Step Functions'],
 'textract':['Amazon Textract','Textract'],'cw':['Amazon CloudWatch','CloudWatch'],
 'sns':['Amazon SNS','SNS'],'iam':['AWS IAM','IAM'],'cfn':['AWS CloudFormation','CloudFormation']}
DOC_TERMS={v:DOCS[k] for k,vs in aliases.items() for v in vs}
D={}
def comp(k,title,category,icon,doc,overview,purpose,config,how,security=None):
 D[k]=dict(title=title,category=category,icon=icon,docs=DOCS[doc] if doc else None,overview=overview,purpose=purpose,config=config,how=how,security=security)
comp('employee','Employee workspace','Business application','users',None,
 'The DocFlow employee portal is the existing business application. It makes documents discoverable and delivers the functions authorized for the authenticated employee.',
 'Provide one company document catalogue with role-specific content access.',
 [['Personas','Finance and IT'],['Shared catalogue','One document record'],['Access','Authenticated employees']],
 ['Sign in through the established Cognito user pool.','Request catalogue metadata and authorized content using the portal.','Receive protected pages or restricted metadata according to the document policy.'],
 'The user interface reflects permissions; the backend still authorizes every content route.')
comp('admin','Security administrator','Security operations','users',None,
 'The authorized security administrator reviews sensitive-data findings and application activity records. The role is distinct from an ordinary employee viewer.',
 'Investigate security-relevant activity and review deliberate data-governance assignments.',
 [['Notifications','Authorized SNS email recipients'],['Investigation','CloudWatch Logs Insights'],['Classification','Reviewed administrator reconciliation']],
 ['Receive identified security event notices.','Correlate the event identifier, principal reference and action in CloudWatch.','Review applicable document policy or discovery scope without granting additional access.'])
comp('operator','AWS activity','Audit source','users',None,
 'Authorized operators and AWS services invoke management APIs as part of administering the environment.',
 'Provide recorded management activity that can be reviewed during security investigations.',
 [['Scope','Management events'],['Workload','Existing AWS environment']],
 ['An authorized request performs a management operation.','The trail records in-scope events and delivers log files to its audit repository.'])
comp('cloudfront','Amazon CloudFront','Existing portal delivery','cloudfront','cloudfront',
 'CloudFront distributes static application assets over HTTPS while keeping the portal origin private through origin access control.',
 'Retain the completed DocFlow employee experience while the security layer evolves.',
 [['Origin','Private S3 portal assets'],['Access','HTTPS'],['Role','Existing workload']],
 ['Deliver the existing workspace to the browser.','Serve the updated navigation and protected-view interface without replacing the business processing workflow.'])
comp('cognito','Amazon Cognito','Employee identity','cognito','cognito',
 'Cognito user pools manage application identities and authorize sign-in. User pool groups model business roles independently of storage permissions.',
 'Distinguish Finance, IT and HR membership while retaining the existing employee directory.',
 [['Existing users','Finance and IT validated'],['New groups','Finance, IT, HR'],['Lookup','Current profile and group membership']],
 ['Authenticate the employee and provide a token for the API.','The backend verifies the active user and current groups through Cognito.','Verified profile identity supplies the activity notification; group membership does not replace document-specific policy.'],
 'Do not trust client-selected roles, guessed document IDs or editable browser claims.')
comp('api','Amazon API Gateway','API trust boundary','api','api',
 'API Gateway exposes HTTP API routes and validates configured JWT authorization before forwarding requests to the application backend.',
 'Maintain authenticated access for document details, page previews and export routes.',
 [['API','HTTP API'],['Authorization','Cognito JWT routes'],['Added route','Protected page preview']],
 ['Validate the presented token and applicable scopes.','Invoke the API Lambda with authenticated request context.','Return the backend outcome, including HTTP 403 for denied content.'])
comp('docapi','AWS Lambda · DocFlow API','Business authorization','lambda','lambda',
 'Lambda evaluates application requests using identity and document-specific state. API authorization determines whether a caller can receive metadata, preview content or retrieve normal exports.',
 'Enforce confidentiality in the backend rather than relying on hidden buttons.',
 [['Policy','Exact-version classification + grant'],['Known confidential','Protected pages only for authorized viewers'],['Audit','Structured events and exact-topic SNS publish']],
 ['Verify the active Cognito employee and membership.','Read the current classification, document version and access policy.','Return limited metadata, an authorized protected page or a denied content response.','Log relevant decisions and publish a best-effort confidentiality notice.'],
 'Confidential source and result routes return 403 for both authorized and unauthorized viewers. Displayed content is not DRM.')
comp('input','Amazon S3 · Business input','Existing private storage','s3','s3',
 'S3 stores private immutable document versions. The existing processing pipeline uses malware screening before reading an approved version for extraction.',
 'Allow independent Macie discovery on selected documents without replacing document intake.',
 [['Storage','Private versioned input'],['Discovery scope','Approved synthetic document prefixes'],['Baseline','Existing malware gate']],
 ['Store the uploaded object version in private S3.','The existing pipeline screens and extracts content.','A deliberately scoped Macie job independently analyzes selected objects.'],
 'Malware-clean does not mean free of confidential business information.')
comp('guard','GuardDuty Malware Protection','Existing malware gate','guard','guard',
 'GuardDuty Malware Protection for S3 screens supported objects for malicious content and provides scan-result information for gating the existing workflow.',
 'Preserve the existing malware screening capability. Macie is a separate sensitive-data discovery service.',
 [['Scope','Existing DocFlow input'],['Outcome','Clean or blocked'],['Relationship','Independent classification']],
 ['Screen the uploaded input version.','Allow the existing pipeline to proceed only through its established clean-result gate.'])
comp('workflow','AWS Step Functions','Existing orchestration','sfn','sfn',
 'Step Functions coordinates the event-driven document processing workflow, invoking the existing worker tasks and tracking the processing state.',
 'Keep the existing document pipeline intact while adding classification and governance.',
 [['Workload','Existing serverless processing'],['Processing','SQS, Lambda and Step Functions'],['Output','Private document results']],
 ['Coordinate the approved clean input processing path.','Invoke the extraction worker and persist the resulting state.'])
comp('textract','Amazon Textract','Existing text extraction','textract','textract',
 'Textract extracts document text from supported files. DocFlow uses results from the established text detection workflow.',
 'Preserve text extraction for business documents; authorize retrieval separately.',
 [['Processing','Existing OCR workflow'],['Outputs','Original, extracted text and results'],['Protected access','Page-wise text preview']],
 ['The existing worker invokes text detection for a clean valid object.','Results are stored privately and later accessed according to the final policy.'])
comp('docs','DynamoDB · Document records','Existing operational metadata','dynamodb','ddb',
 'DynamoDB stores document state and immutable source-version metadata needed to connect processing with security governance.',
 'Provide the authoritative link between the application record and its S3 object version.',
 [['Records','File, version, state'],['Access','Existing scoped application API'],['Reconciliation','Compare exact source identity']],
 ['Persist existing processing status and source version.','Supply authoritative version metadata to the classification reconciliation and access checks.'])
comp('trail','AWS CloudTrail','Cloud activity auditing','trail','trail',
 'CloudTrail records AWS API activity according to the configured trail scope, enabling investigation of management events rather than every possible data access.',
 'Establish independent audit evidence for the existing cloud environment.',
 [['Scope','Regional management events'],['Integrity','Log file validation'],['Destination','Private versioned audit S3']],
 ['Record in-scope management events.','Deliver log files to the audit bucket for authorized review.'],
 'The selected management-event trail is not comprehensive S3 object-access telemetry.')
comp('auditbucket','Amazon S3 · Audit repository','Retained audit evidence','s3','s3',
 'A dedicated private S3 bucket separates management-event evidence from business documents and sensitive discovery results.',
 'Preserve audit log files independently of the application lifecycle.',
 [['Storage','Private and versioned'],['Encryption','SSE-S3'],['Transport','TLS only']],
 ['Receive CloudTrail log delivery.','Retain the audit objects for authorized investigation.'])
comp('macie','Amazon Macie','Sensitive data discovery','macie','macie',
 'Macie analyzes selected S3 objects for configured sensitive data identifiers, producing detailed individual discovery results and findings when applicable.',
 'Identify confidential AITS business references with a deliberately scoped custom identifier.',
 [['Jobs','One-time, selected synthetic objects'],['Identifier','Fictional AITS confidential pattern'],['Results','Positive and completed no-match records']],
 ['Analyze the approved sandbox or business document scope.','Export individual discovery results to the encrypted repository.','Emit a genuine finding for the positive confidential object.'],
 'A no-match result applies only to the selected identifier and exact analyzed version; no automatic scan of every upload was implemented.')
comp('results','Amazon S3 · Macie results','Discovery evidence','s3','s3',
 'A separate S3 repository retains detailed Macie analysis records, including completed results for objects without a sensitive-data finding.',
 'Support explicit confirmation of both confidential and no-match document classifications.',
 [['Storage','Private, KMS-encrypted repository'],['Records','Individual object results'],['Access','Approved reconciliation']],
 ['Receive encrypted detailed Macie results.','Use individual records as source evidence for exact-version classification.'])
comp('kms','AWS Key Management Service','Discovery-result encryption','kms','kms',
 'KMS provides managed cryptographic keys used by AWS services to encrypt and decrypt protected data.',
 'Protect the Macie detailed-results repository with a dedicated customer-managed key.',
 [['Key','Customer-managed'],['Usage','Macie exports and authorized access'],['Retention','Review dependencies before removal']],
 ['Authorize Macie to encrypt result objects within the configured scope.','Allow only approved consumers to read and decrypt required evidence.'])
comp('eb','Amazon EventBridge','Scoped finding routing','eb','eb',
 'EventBridge rules match events and route them to targets without making the originating service depend on the receiving application.',
 'Separate sandbox findings from the monitor-only DocFlow path.',
 [['Event source','Amazon Macie'],['Scope','Account, region, selected bucket and prefix'],['Destination','Sentinel security event queue']],
 ['Match genuine classification-finding envelopes for the configured scope.','Deliver the selected event to the security queue.'],
 'The DocFlow route records findings without mutating document objects.')
comp('queue','Amazon SQS · Security queue','Finding delivery','sqs','sqs',
 'SQS buffers security events between routing and processing so that the finding handler runs independently from the discovery service.',
 'Provide a bounded asynchronous path for scoped findings.',
 [['Queue','FIFO'],['Reliability','Bounded retries and separate dead-letter queues'],['Consumer','Sentinel Lambda']],
 ['Receive matching events from EventBridge.','Deliver messages to the Sentinel handler for canonical verification and recording.'])
comp('handler','AWS Lambda · Sentinel handler','Finding processing','lambda','lambda',
 'The finding handler validates the canonical Macie finding and expected scope before recording the outcome and issuing a notification.',
 'Preserve monitoring of DocFlow without modifying the existing document pipeline.',
 [['DocFlow mode','MONITOR_ONLY; action NONE'],['Sandbox','Isolated exact-version restriction demonstrated'],['Output','Registry and SNS']],
 ['Verify the event against canonical finding details.','Record the observed outcome in the registry.','Publish the security alert to the authorized topic.'],
 'Broad automated response, incident recovery and alarm/redrive activation are reserved for a separate project.')
comp('registry','DynamoDB · Finding registry','Security event record','dynamodb','ddb',
 'The finding registry persists processing outcomes so the security handler can distinguish recorded events and notification state.',
 'Maintain durable finding context independently from document permissions.',
 [['Purpose','Finding and processing status'],['Scope','Sentinel findings'],['DocFlow branch','Monitor-only']],
 ['Record the verified finding and its outcome.','Retain the recorded notification state for operator review.'])
comp('sync','Administrator reconciliation','Classification verification','users',None,
 'The reconciliation step is an administrator-operated application component. It validates detailed Macie records against stored document versions before committing classification.',
 'Expose valid positive and negative discovery results to DocFlow.',
 [['Mode','Dry-run review then explicit apply'],['Identity','Exact bucket, key, version and byte count'],['Data','Verified individual completed results']],
 ['Read the detailed discovery records and current document metadata.','Verify the individual result and identifier against the actual source version.','Commit only the reviewed matching classifications.'],
 'Not a scheduled per-upload scanner or automatic inference from missing findings.')
comp('class','DynamoDB · Classification','Data governance','dynamodb','ddb',
 'The classification table keeps discovery evidence separate from both the existing document records and the access-policy grants.',
 'Associate a verified classification with an exact document version.',
 [['States','Confidential, No matches, unclassified'],['Evidence','Completed object result'],['Write path','Administrator reconciliation']],
 ['Store the reviewed result for the matching object version.','Supply classification evidence to the API policy evaluation.'])
comp('policy','DynamoDB · Access policy','Business entitlement','dynamodb','ddb',
 'The policy table represents explicit document-level business permissions separately from sensitive data discovery and storage ownership.',
 'Allow a single company catalogue with selective content access.',
 [['Grant','Version-bound document policy'],['Confidential example','Finance protected viewer'],['Other employees','Limited metadata only']],
 ['Assign the document to the shared company catalogue with an approved viewer group.','Evaluate current identity and the exact-version policy on each content request.'],
 'Cognito membership does not by itself grant access to every document; policy assignments are operator reviewed.')
comp('sns','Amazon SNS · Security alerts','Operational notification','sns','sns',
 'SNS delivers notifications to confirmed subscription endpoints. A common security topic can receive both verified Macie findings and application-generated activity notices.',
 'Provide security administrators with relevant finding and employee activity events.',
 [['Recipients','Authorized security administrator'],['Producer','Sentinel handler and DocFlow API'],['Payload','Identity, action, outcome and time']],
 ['Receive a scoped finding or confidentiality event from an authorized publisher.','Deliver the notice to confirmed recipient endpoints.'],
 'Publication acceptance is not proof of inbox delivery; keep identified metadata in authorized destinations.')
comp('cw','Amazon CloudWatch','Security observability','cloudwatch','cw',
 'CloudWatch stores structured service and application logs, supports querying through Logs Insights and evaluates configured alarms.',
 'Correlate allowed previews, denied requests and alert publication outcomes.',
 [['Audit','Pseudonymous principal references'],['Investigation','Logs Insights'],['Scope','Recorded application events']],
 ['Record the application authorization decision and publication outcome.','Query by event identifier, document reference and action.'],
 'Audit logs omit protected content and tokens; preview generation is not proof that a person read a document.')
comp('iam','AWS IAM','Service authorization','iam','iam',
 'IAM policies constrain which AWS API operations a role can perform and which resources it can access.',
 'Separate discovery, audit and business roles; allow the DocFlow API to publish only to the existing security topic.',
 [['Policy','Least privilege'],['SNS publish','Exact topic ARN'],['Business grants','Application policy, not AWS user roles']],
 ['Authorize each AWS service role only for required resources and operations.','Keep administrative policy changes separate from employee API decisions.'])
comp('cfn','AWS CloudFormation','Infrastructure as Code','cfn','cfn',
 'CloudFormation declares infrastructure and change sets make proposed updates reviewable before execution.',
 'Evolve Sentinel and the existing DocFlow stack without replacing the existing business workload.',
 [['Stacks','Separate Sentinel and DocFlow'],['Updates','Reviewed change sets'],['Portfolio','Illustrative sanitized examples']],
 ['Define security infrastructure independently.','Review targeted additions and updates before applying them to the existing application.'])
