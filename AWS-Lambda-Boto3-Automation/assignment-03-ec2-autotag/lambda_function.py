"""
Assignment 3: Auto-Tagging EC2 Instances on Launch
Runtime: Python 3.12+
Triggered by EventBridge: EC2 Instance State-change Notification (state=running)
"""

import os
from datetime import datetime, timezone

import boto3

ec2 = boto3.client("ec2")


def lambda_handler(event, context):
    print(f"Received event: {event}")

    # EventBridge EC2 state-change shape: detail.instance-id
    detail = event.get("detail", {})
    instance_id = detail.get("instance-id")

    if not instance_id:
        raise ValueError("No instance-id found in event.detail")

    launch_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    owner = os.environ.get("OWNER_TAG_VALUE", "Student")
    environment = os.environ.get("ENVIRONMENT_TAG_VALUE", "Dev")

    tags = [
        {"Key": "LaunchDate", "Value": launch_date},
        {"Key": "Owner", "Value": owner},
        {"Key": "Environment", "Value": environment},
        {"Key": "AutoTagged", "Value": "true"},
    ]

    ec2.create_tags(Resources=[instance_id], Tags=tags)

    message = (
        f"Tagged instance {instance_id} with "
        f"LaunchDate={launch_date}, Owner={owner}, Environment={environment}"
    )
    print(message)

    return {
        "statusCode": 200,
        "instance_id": instance_id,
        "tags": {t["Key"]: t["Value"] for t in tags},
        "message": message,
    }
