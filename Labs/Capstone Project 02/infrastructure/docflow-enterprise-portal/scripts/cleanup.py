#!/usr/bin/env python3
"""Empty only this stack's verified S3 buckets, then delete this stack, including portal resources. Destructive; --confirm required."""
import argparse
import boto3

REGION = "us-east-1"


def delete_batch(s3, bucket, objects):
    if objects:
        response = s3.delete_objects(Bucket=bucket, Delete={"Objects":objects,"Quiet":True})
        if response.get("Errors"):
            raise RuntimeError("Some S3 objects could not be deleted: " + str(response["Errors"]))


def empty(s3, bucket):
    # Repeated first-page queries avoid pagination while deleting listing contents.
    while True:
        entries = s3.list_object_versions(Bucket=bucket, MaxKeys=1000)
        objects = [{"Key":x["Key"],"VersionId":x["VersionId"]}
                   for x in entries.get("Versions",[])+entries.get("DeleteMarkers",[])]
        if not objects:
            break
        delete_batch(s3, bucket, objects)
    while True:
        entries = s3.list_objects_v2(Bucket=bucket, MaxKeys=1000)
        objects = [{"Key":x["Key"]} for x in entries.get("Contents",[])]
        if not objects:
            break
        delete_batch(s3, bucket, objects)
    print("Emptied", bucket)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stack", default="docflow-enterprise")
    parser.add_argument("--confirm", action="store_true")
    args = parser.parse_args()
    session = boto3.Session(region_name=REGION)
    cfn = session.client("cloudformation")
    s3 = session.client("s3")
    sfn = session.client("stepfunctions")
    sqs = session.client("sqs")
    sts = session.client("sts")
    account = sts.get_caller_identity()["Account"]
    stack = cfn.describe_stacks(StackName=args.stack)["Stacks"][0]
    if not stack["StackStatus"].endswith("_COMPLETE"):
        raise SystemExit("Stack is not in a completed state; inspect stack events manually before cleanup.")
    outputs = {x["OutputKey"]:x["OutputValue"] for x in stack["Outputs"]}
    resources = cfn.list_stack_resources(StackName=stack["StackId"])["StackResourceSummaries"]
    physical = {x["LogicalResourceId"]:x["PhysicalResourceId"] for x in resources}
    buckets = [outputs["InputBucket"],outputs["OutputBucket"]]
    for logical, bucket in zip(("InputBucket","OutputBucket"),buckets):
        if physical.get(logical) != bucket or f"-{account}-{REGION}-" not in bucket:
            raise SystemExit("Bucket ownership/stack resource verification failed.")
    if sfn.list_executions(stateMachineArn=outputs["WorkflowArn"],statusFilter="RUNNING")["executions"]:
        raise SystemExit("There are running workflows. Wait or stop them deliberately before cleanup.")
    for q in ("IntakeQueueUrl","DLQUrl"):
        attrs = sqs.get_queue_attributes(QueueUrl=outputs[q],
                    AttributeNames=["ApproximateNumberOfMessages","ApproximateNumberOfMessagesNotVisible",
                                    "ApproximateNumberOfMessagesDelayed"])["Attributes"]
        if any(int(x) for x in attrs.values()):
            raise SystemExit(f"{q} still contains messages. Finish tests or explicitly clear the queue first.")
    if "PortalBucket" in outputs:
        site = outputs["PortalBucket"]
        if physical.get("PortalSiteBucket") != site:
            raise SystemExit("Portal bucket does not match the stack resource.")
        buckets.append(site)
    print("Verified stack buckets:", *buckets, sep="\n")
    if not args.confirm:
        print("Preview only. Save evidence first, stop submissions, then rerun with --confirm.")
        return
    # Stop employee portal use and submissions; sign out, wait for all presigned URLs and sessions to expire.
    for bucket in buckets:
        empty(s3, bucket)
    cfn.delete_stack(StackName=stack["StackId"])
    print("Stack deletion requested. Waiting...")
    cfn.get_waiter("stack_delete_complete").wait(StackName=stack["StackId"])
    print("Verified CloudFormation DELETE_COMPLETE.")


if __name__ == "__main__":
    main()
