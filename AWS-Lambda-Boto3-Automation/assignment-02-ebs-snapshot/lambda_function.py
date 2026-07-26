"""
Assignment 2: Automated EBS Snapshot Creation and Cleanup
Runtime: Python 3.12+
Creates a snapshot of VOLUME_ID, tags it, then deletes old tagged snapshots.
"""

import os
from datetime import datetime, timezone, timedelta

import boto3

ec2 = boto3.client("ec2")


def lambda_handler(event, context):
    volume_id = os.environ["VOLUME_ID"]
    tag_key = os.environ.get("SNAPSHOT_TAG_KEY", "CreatedBy")
    tag_value = os.environ.get("SNAPSHOT_TAG_VALUE", "Lambda-Backup")

    retention_minutes = os.environ.get("RETENTION_MINUTES", "").strip()
    if retention_minutes:
        cutoff = datetime.now(timezone.utc) - timedelta(minutes=int(retention_minutes))
        print(f"TEST retention: {retention_minutes} minute(s)")
    else:
        retention_days = int(os.environ.get("RETENTION_DAYS", "30"))
        cutoff = datetime.now(timezone.utc) - timedelta(days=retention_days)
        print(f"Production retention: {retention_days} day(s)")

    print(f"Volume ID: {volume_id}")
    print(f"Cutoff (UTC): {cutoff.isoformat()}")

    # 1) Create snapshot and tag it
    create_resp = ec2.create_snapshot(
        VolumeId=volume_id,
        Description=f"Automated backup of {volume_id} by Lambda",
        TagSpecifications=[
            {
                "ResourceType": "snapshot",
                "Tags": [
                    {"Key": tag_key, "Value": tag_value},
                    {"Key": "SourceVolume", "Value": volume_id},
                ],
            }
        ],
    )
    created_id = create_resp["SnapshotId"]
    print(f"Created snapshot: {created_id}")

    # 2) Find tagged snapshots owned by this account and delete old ones
    snapshots = ec2.describe_snapshots(
        OwnerIds=["self"],
        Filters=[{"Name": f"tag:{tag_key}", "Values": [tag_value]}],
    )["Snapshots"]

    deleted = []
    for snap in snapshots:
        snap_id = snap["SnapshotId"]
        start_time = snap["StartTime"]  # timezone-aware

        # Do not delete the snapshot we just created in this run
        if snap_id == created_id:
            continue

        if start_time < cutoff:
            ec2.delete_snapshot(SnapshotId=snap_id)
            deleted.append(snap_id)
            print(f"Deleted snapshot: {snap_id} (StartTime={start_time.isoformat()})")
        else:
            print(f"Kept snapshot: {snap_id} (StartTime={start_time.isoformat()})")

    print(f"Created: {created_id}")
    print(f"Deleted count: {len(deleted)}")
    print(f"Deleted IDs: {deleted}")

    return {
        "statusCode": 200,
        "created_snapshot": created_id,
        "deleted_snapshots": deleted,
    }
