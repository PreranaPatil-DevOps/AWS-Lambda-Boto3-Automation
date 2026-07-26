# Assignment 3 — Auto-Tagging EC2 Instances on Launch

**Goal:** When a new EC2 instance enters the **running** state, Lambda automatically tags it with `LaunchDate` and a custom tag (for example `Environment=Dev`).

---

## Part A — IAM Role

### Step 1: Create role
1. **IAM** → **Roles** → **Create role**.
2. Trusted entity: **AWS service** → **Lambda** → **Next**.
3. Skip managed policies → **Next**.
4. Role name: `lambda-ec2-autotag-role` → **Create role**.

### Step 2: Inline policy
1. Open the role → **Create inline policy** → **JSON**.
2. Paste [`iam-policy.json`](iam-policy.json).
3. Name: `ec2-autotag-inline` → **Create policy**.

### Step 3: Screenshot — IAM Role
Save as: `docs/screenshots/03-iam-role.png`

---

## Part B — Lambda function

### Step 4: Create function
1. **Lambda** → **Create function**.
2. Name: `ec2-auto-tag-on-launch`
3. Runtime: **Python 3.12**
4. Role: `lambda-ec2-autotag-role`
5. Create.

### Step 5: Paste code
1. Paste [`lambda_function.py`](lambda_function.py).
2. **Deploy**.

### Step 6: Environment variables (optional defaults)

| Key | Example value |
|-----|----------------|
| `OWNER_TAG_VALUE` | `YourName` |
| `ENVIRONMENT_TAG_VALUE` | `Dev` |

### Step 7: Screenshot — Lambda Configuration
Save as: `docs/screenshots/03-lambda-config.png`

---

## Part C — EventBridge rule (state-change event)

### Step 8: Create event rule
1. **EventBridge** → **Rules** → **Create rule**.
2. Name: `ec2-instance-running-autotag`
3. Event bus: **default**
4. Rule type: **Rule with an event pattern**
5. Event source: **AWS events** / **AWS services**
6. AWS service: **EC2**
7. Event type: **EC2 Instance State-change Notification**
8. Specific state(s): **running**
9. Or paste this event pattern manually:

```json
{
  "source": ["aws.ec2"],
  "detail-type": ["EC2 Instance State-change Notification"],
  "detail": {
    "state": ["running"]
  }
}
```

10. Target: **Lambda function** → `ec2-auto-tag-on-launch`
11. Create rule.

Reference copy: [`eventbridge-rule.json`](eventbridge-rule.json).

### Step 9: Confirm Lambda permission
EventBridge should add permission automatically. If invoke fails, Lambda → **Configuration** → **Permissions** → Resource-based policy policy should allow `events.amazonaws.com`.

---

## Part D — Test by launching an instance

### Step 10: Launch t3.micro
1. **EC2** → **Launch instance**.
2. Name: `autotag-test`
3. AMI: Amazon Linux 2023
4. Type: **t3.micro**
5. Launch.

### Step 11: Wait 30–60 seconds
EventBridge delivers the `running` event → Lambda tags the instance.

### Step 12: Verify tags
1. Open the instance → **Tags** tab.
2. Confirm tags such as:
   - `LaunchDate=2026-07-26`
   - `Owner=YourName`
   - `Environment=Dev`
   - `AutoTagged=true`

### Step 13: Manual test (optional, without launching)
1. Lambda → **Test**.
2. Paste [`test-event.json`](test-event.json).
3. Replace `i-0123456789abcdef0` with a real instance ID.
4. Click **Test**.

### Step 14: Screenshot — Test Output
Save as: `docs/screenshots/03-test-output.png`

### Step 15: Screenshot — CloudWatch Logs
Save as: `docs/screenshots/03-cloudwatch-logs.png`

### Step 16: Screenshot — Final Result (Tags)
Instance Tags tab showing auto-applied tags.

Save as: `docs/screenshots/03-final-result.png`

---

## Part E — Cleanup

1. **Terminate** the test instance immediately after screenshots.
2. Delete EventBridge rule / Lambda / IAM role when done.

---

## Bonus (interview-style, optional)

To set `Owner` from the launching IAM user, use a **CloudTrail** event pattern for `RunInstances` instead of (or in addition to) the state-change event, then read `detail.userIdentity.arn` / `userName` and apply that as the Owner tag. The base assignment only needs EventBridge EC2 state-change + CreateTags.

---

## Discussion note

Auto-tagging via EventBridge is a common FinOps / governance pattern: tags appear within seconds of launch without relying on users to remember tagging manually.
