# Assignment 2 — Automated EBS Snapshot Creation and Cleanup

**Goal:** Create a snapshot of a given EBS volume, tag it, then delete snapshots older than 30 days that were created by this Lambda.

> For testing cleanup, set `RETENTION_MINUTES=2` temporarily. Final code uses **30 days**.

---

## Part A — EBS volume setup

### Step 1: Open EC2
1. AWS Console → region **us-east-1**.
2. Search **EC2** → open **EC2**.

### Step 2: Find or create a volume
**Option A — Use an existing volume**
1. Left menu → **Elastic Block Store** → **Volumes**.
2. Copy a **Volume ID** (example: `vol-0abc123...`).

**Option B — Launch a cheap instance (creates a root volume)**
1. **Instances** → **Launch instance**.
2. Name: `ebs-snapshot-demo`
3. AMI: Amazon Linux 2023
4. Instance type: **t3.micro**
5. Key pair: create/select any (or proceed without if allowed)
6. Network: default VPC/subnet is fine
7. Launch → wait until **running**
8. Open the instance → **Storage** tab → copy the **Volume ID**

### Step 3: Note the Volume ID
You will put it in the Lambda environment variable `VOLUME_ID`.

---

## Part B — IAM Role

### Step 4: Create role
1. **IAM** → **Roles** → **Create role**.
2. Trusted entity: **AWS service** → **Lambda** → **Next**.
3. Skip managed policies → **Next**.
4. Role name: `lambda-ebs-snapshot-role` → **Create role**.

### Step 5: Inline policy
1. Open the role → **Add permissions** → **Create inline policy** → **JSON**.
2. Paste [`iam-policy.json`](iam-policy.json).
3. Policy name: `ebs-snapshot-inline` → **Create policy**.

### Step 6: Screenshot — IAM Role
Save as: `docs/screenshots/02-iam-role.png`

---

## Part C — Lambda function

### Step 7: Create function
1. **Lambda** → **Create function**.
2. Name: `ebs-snapshot-backup-cleanup`
3. Runtime: **Python 3.12**
4. Existing role: `lambda-ebs-snapshot-role`
5. Create.

### Step 8: Paste code
1. Paste [`lambda_function.py`](lambda_function.py).
2. **Deploy**.

### Step 9: Environment variables

| Key | Testing | Final |
|-----|---------|-------|
| `VOLUME_ID` | `vol-xxxxxxxx` | same |
| `RETENTION_DAYS` | `30` | `30` |
| `RETENTION_MINUTES` | `2` | *(remove)* |
| `SNAPSHOT_TAG_KEY` | `CreatedBy` | same |
| `SNAPSHOT_TAG_VALUE` | `Lambda-Backup` | same |

### Step 10: Timeout
Set timeout to **2 minutes** (snapshot create + describe can take a moment).

### Step 11: Screenshot — Lambda Configuration
Save as: `docs/screenshots/02-lambda-config.png`

---

## Part D — EventBridge weekly schedule

### Step 12: Create schedule rule
1. Search **EventBridge** → **Rules** → **Create rule**.
2. Name: `weekly-ebs-snapshot`
3. Event bus: **default**
4. Rule type: **Schedule**
5. Schedule pattern: **A schedule that runs at a regular rate**
6. Rate: **7 days** (or cron: `cron(0 3 ? * SUN *)` = every Sunday 03:00 UTC)
7. Target: **AWS Lambda** → select `ebs-snapshot-backup-cleanup`
8. Create.

Alternatively use the JSON pattern notes in [`eventbridge-rule.json`](eventbridge-rule.json).

---

## Part E — Test

### Step 13: Manual test
1. Lambda → **Test** → create event from [`test-event.json`](test-event.json).
2. Click **Test**.
3. In the output / logs, note:
   - Created snapshot ID (`snap-...`)
   - Any deleted snapshot IDs

### Step 14: Screenshot — Test Output
Save as: `docs/screenshots/02-test-output.png`

### Step 15: CloudWatch Logs
**Monitor** → **View CloudWatch logs** → latest stream.

### Step 16: Screenshot — CloudWatch Logs
Save as: `docs/screenshots/02-cloudwatch-logs.png`

### Step 17: Final Result (EC2 console)
1. EC2 → **Snapshots**.
2. Filter by tag `CreatedBy = Lambda-Backup`.
3. Confirm the new snapshot exists.
4. Screenshot.

Save as: `docs/screenshots/02-final-result.png`

---

## Part F — Cleanup (important for cost)

1. Delete test snapshots you created.
2. **Stop or terminate** the demo EC2 instance.
3. Delete unused volumes if they are not needed.
4. Optionally delete the Lambda + EventBridge rule + IAM role after screenshots.

---

## Discussion point (include in your write-up)

**When is Lambda better than AWS Data Lifecycle Manager (DLM)?**

DLM is preferred for standard scheduled EBS backups and simple retention. Use Lambda when you need **custom retention logic** (for example keep Monday snapshots longer), **cross-account/cross-region copy** with extra checks, or **notifications / ticketing** after each backup or cleanup.
