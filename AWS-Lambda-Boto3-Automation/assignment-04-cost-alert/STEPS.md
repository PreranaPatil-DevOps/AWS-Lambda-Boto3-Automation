# Assignment 4 — Daily AWS Cost Alert (Cost Explorer + SNS)

**Goal:** Query month-to-date UnblendedCost with Cost Explorer (`ce:GetCostAndUsage`). If spend exceeds a threshold, publish an SNS email alert.

> Cost Explorer API costs ~₹1 per call. Test only a few times. Do **not** leave aggressive schedules running during practice.

---

## Part A — SNS setup

### Step 1: Create SNS topic
1. Region: **us-east-1**.
2. Search **SNS** → **Topics** → **Create topic**.
3. Type: **Standard**
4. Name: `aws-daily-cost-alerts`
5. Create topic.
6. Copy the **Topic ARN** (example: `arn:aws:sns:us-east-1:123456789012:aws-daily-cost-alerts`).

### Step 2: Email subscription
1. Open the topic → **Create subscription**.
2. Protocol: **Email**
3. Endpoint: your email address
4. Create subscription.
5. Open your inbox → click **Confirm subscription**.
6. SNS subscription status must become **Confirmed**.

---

## Part B — IAM Role

### Step 3: Create role
1. **IAM** → **Roles** → **Create role**.
2. Trusted entity: **AWS service** → **Lambda** → **Next**.
3. Skip managed policies → **Next**.
4. Role name: `lambda-cost-alert-role` → **Create role**.

### Step 4: Inline policy
1. Open role → **Create inline policy** → **JSON**.
2. Paste [`iam-policy.json`](iam-policy.json).
3. Replace `YOUR-SNS-TOPIC-ARN` with your real topic ARN.
4. Policy name: `cost-alert-inline` → **Create policy**.

### Step 5: Screenshot — IAM Role
Save as: `docs/screenshots/04-iam-role.png`

---

## Part C — Enable Cost Explorer (first-time only)

### Step 6: Open Cost Explorer
1. Search **Cost Explorer** (or Billing → Cost Explorer).
2. If prompted, click **Enable Cost Explorer**.
3. Note: cost data can take up to **24 hours** to appear the first time. For testing with a tiny threshold, even `$0.00` / very small spend still exercises the API and SNS path if you set threshold to `$0.01` after some usage, or compare `>= 0` carefully.

> Tip for forced alert during testing: set `COST_THRESHOLD_USD=0.01` (or `0`) so almost any account with tiny usage will alert. If MTD cost is still `0`, temporarily change the code comparison to always publish once for a demo, then revert — or wait until Cost Explorer shows data.

---

## Part D — Lambda function

### Step 7: Create function
1. **Lambda** → **Create function**.
2. Name: `daily-aws-cost-alert`
3. Runtime: **Python 3.12**
4. Role: `lambda-cost-alert-role`
5. Create.

### Step 8: Paste code
1. Paste [`lambda_function.py`](lambda_function.py).
2. **Deploy**.

### Step 9: Environment variables

| Key | Testing value | Notes |
|-----|---------------|-------|
| `SNS_TOPIC_ARN` | your topic ARN | required |
| `COST_THRESHOLD_USD` | `0.01` | low value forces alert |
| `AWS_ACCOUNT_CURRENCY` | `USD` | optional label only |

### Step 10: Timeout
Timeout: **30 seconds** is enough.

### Step 11: Screenshot — Lambda Configuration
Save as: `docs/screenshots/04-lambda-config.png`

---

## Part E — EventBridge daily schedule

### Step 12: Create schedule
1. **EventBridge** → **Rules** → **Create rule**.
2. Name: `daily-cost-alert`
3. Rule type: **Schedule**
4. Rate: **1 day** (or cron `cron(0 8 * * ? *)` = 08:00 UTC daily)
5. Target: Lambda `daily-aws-cost-alert`
6. Create.

Reference: [`eventbridge-rule.json`](eventbridge-rule.json).

> After your graded screenshots, **disable** this rule so Cost Explorer is not called every day during idle time.

---

## Part F — Test

### Step 13: Manual invoke
1. Lambda → **Test** → use [`test-event.json`](test-event.json).
2. Click **Test**.
3. Check logs for printed month-to-date amount.
4. Check email for the SNS alert (if threshold exceeded).

### Step 14: Screenshot — Test Output
Save as: `docs/screenshots/04-test-output.png`

### Step 15: Screenshot — CloudWatch Logs
Save as: `docs/screenshots/04-cloudwatch-logs.png`

### Step 16: Screenshot — Final Result
Capture the SNS email alert and/or SNS topic “Published” confirmation / inbox screenshot.

Save as: `docs/screenshots/04-final-result.png`

---

## Part G — Cleanup

1. **Disable/delete** the EventBridge schedule immediately after testing.
2. Delete SNS subscription/topic if unused.
3. Delete Lambda + IAM role when finished.
4. Do not spam Cost Explorer API calls.

---

## Discussion point (include in your write-up)

**AWS Budgets vs custom Lambda**

AWS Budgets is the managed way to alert when spend crosses a limit. Prefer Budgets for simple account/service budgets. Use Lambda + Cost Explorer when you need **custom logic** such as per-service breakdowns in the message, delivery to **Slack/Teams**, or **anomaly-style rules** beyond a fixed dollar threshold.
