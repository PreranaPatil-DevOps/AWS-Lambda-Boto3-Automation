"""
Assignment 4: Daily AWS Cost Alert using Cost Explorer + SNS
Runtime: Python 3.12+
Queries month-to-date UnblendedCost and alerts if above threshold.
"""

import os
from datetime import datetime, timezone, timedelta
from decimal import Decimal

import boto3

ce = boto3.client("ce")
sns = boto3.client("sns")


def lambda_handler(event, context):
    topic_arn = os.environ["SNS_TOPIC_ARN"]
    threshold = Decimal(os.environ.get("COST_THRESHOLD_USD", "50"))

    today = datetime.now(timezone.utc).date()
    start = today.replace(day=1).isoformat()
    # Cost Explorer End is exclusive; use tomorrow
    end = (today + timedelta(days=1)).isoformat()

    print(f"Querying Cost Explorer from {start} to {end} (End exclusive)")

    response = ce.get_cost_and_usage(
        TimePeriod={"Start": start, "End": end},
        Granularity="MONTHLY",
        Metrics=["UnblendedCost"],
    )

    amount_str = (
        response["ResultsByTime"][0]["Total"]["UnblendedCost"]["Amount"]
    )
    unit = response["ResultsByTime"][0]["Total"]["UnblendedCost"]["Unit"]
    amount = Decimal(amount_str)

    print(f"Month-to-date UnblendedCost: {amount} {unit}")
    print(f"Threshold: {threshold} {unit}")

    alerted = False
    if amount >= threshold:
        subject = f"AWS Cost Alert: MTD spend {amount} {unit}"
        message = (
            f"AWS Cost Explorer alert\n\n"
            f"Month-to-date UnblendedCost: {amount} {unit}\n"
            f"Threshold: {threshold} {unit}\n"
            f"Period: {start} to {end} (End exclusive)\n"
            f"Action: Review Cost Explorer / Cost Allocation Tags.\n"
        )
        publish = sns.publish(
            TopicArn=topic_arn,
            Subject=subject[:100],
            Message=message,
        )
        alerted = True
        print(f"SNS published. MessageId={publish['MessageId']}")
    else:
        print("Spend is below threshold. No SNS alert sent.")

    return {
        "statusCode": 200,
        "amount": str(amount),
        "unit": unit,
        "threshold": str(threshold),
        "alerted": alerted,
    }
