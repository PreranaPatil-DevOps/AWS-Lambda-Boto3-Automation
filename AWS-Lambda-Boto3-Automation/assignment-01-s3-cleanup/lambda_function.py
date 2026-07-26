import os
from datetime import datetime, timezone, timedelta

import boto3

s3 = boto3.client("s3")


def lambda_handler(event, context):
    bucket = os.environ["BUCKET_NAME"]

    # Prefer minutes for testing; otherwise use days (production default = 30)
    max_age_minutes = os.environ.get("MAX_AGE_MINUTES", "").strip()
    if max_age_minutes:
        threshold = datetime.now(timezone.utc) - timedelta(minutes=int(max_age_minutes))
        print(f"Using TEST threshold: objects older than {max_age_minutes} minute(s)")
    else:
        max_age_days = int(os.environ.get("MAX_AGE_DAYS", "30"))
        threshold = datetime.now(timezone.utc) - timedelta(days=max_age_days)
        print(f"Using production threshold: objects older than {max_age_days} day(s)")

    print(f"Bucket: {bucket}")
    print(f"Cutoff (UTC): {threshold.isoformat()}")

    deleted = []
    paginator = s3.get_paginator("list_objects_v2")

    for page in paginator.paginate(Bucket=bucket):
        for obj in page.get("Contents", []):
            key = obj["Key"]
            last_modified = obj["LastModified"]  # timezone-aware from boto3

            if last_modified < threshold:
                s3.delete_object(Bucket=bucket, Key=key)
                deleted.append(key)
                print(f"Deleted: {key} (LastModified={last_modified.isoformat()})")
            else:
                print(f"Kept: {key} (LastModified={last_modified.isoformat()})")

    print(f"Total deleted: {len(deleted)}")
    return {
        "statusCode": 200,
        "bucket": bucket,
        "deleted_count": len(deleted),
        "deleted_objects": deleted,
    }
