# Assignment 1 — Automated S3 Bucket Cleanup

**Goal:** Delete objects older than 30 days from a specific S3 bucket using Lambda + Boto3.

> For testing, we temporarily use **2 minutes** as the age threshold, then set the code back to **30 days** for the final submission.

---

## Part A — S3 Setup

### Step 1: Open S3
1. Sign in to the [AWS Console](https://console.aws.amazon.com/).
2. Region = **us-east-1** (top-right).
3. Search for **S3** → open **Amazon S3**.

### Step 2: Create a bucket
1. Click **Create bucket**.
2. **Bucket name:** `yourname-lambda-s3-cleanup-demo` (must be globally unique).
3. **AWS Region:** `us-east-1`.
4. Leave **Block Public Access** enabled (recommended).
5. Click **Create bucket**.

### Step 3: Upload test files
1. Open your new bucket.
2. Click **Upload** → **Add files**.
3. Upload 3–5 small files (for example `old1.txt`, `old2.txt`, `new1.txt`).
4. Click **Upload**.

> You cannot easily make objects “30 days old”. That is why the Lambda uses a short test threshold first.

### Step 4: Note your bucket name
Write it down — you will use it in the Lambda environment variable `BUCKET_NAME`.

---

## Part B — IAM Role (least privilege)

### Step 5: Create the role
1. Search **IAM** → open **IAM**.
2. Left menu → **Roles** → **Create role**.
3. Trusted entity: **AWS service**.
4. Use case: **Lambda** → **Next**.

### Step 6: Skip managed policies
1. On **Add permissions**, do **not** attach `AmazonS3FullAccess`.
2. Click **Next** (you will add an inline policy after the role is created).

### Step 7: Name the role
1. Role name: `lambda-s3-cleanup-role`
2. Click **Create role**.

### Step 8: Add inline policy
1. Open role `lambda-s3-cleanup-role`.
2. **Add permissions** → **Create inline policy** → **JSON** tab.
3. Paste the contents of [`iam-policy.json`](iam-policy.json).
4. Replace `YOUR-BUCKET-NAME` with your real bucket name (in **both** Resource lines).
5. Click **Next** → Policy name: `s3-cleanup-inline` → **Create policy**.

### Step 9: Screenshot — IAM Role
Capture the role page showing:
- Role name
- Trusted entity = Lambda
- Your inline policy attached

Save as: `docs/screenshots/01-iam-role.png`

---

## Part C — Create the Lambda function

### Step 10: Create function
1. Search **Lambda** → **Create function**.
2. Choose **Author from scratch**.
3. Function name: `s3-bucket-cleanup`
4. Runtime: **Python 3.12**
5. Architecture: **x86_64**
6. Permissions → **Use an existing role** → select `lambda-s3-cleanup-role`
7. Click **Create function**.

### Step 11: Paste the code
1. Open the **Code** tab.
2. Replace the default code with [`lambda_function.py`](lambda_function.py).
3. Click **Deploy**.

### Step 12: Set environment variables
1. **Configuration** → **Environment variables** → **Edit**.
2. Add:

| Key | Value (testing) | Value (final) |
|-----|-----------------|---------------|
| `BUCKET_NAME` | your bucket name | same |
| `MAX_AGE_MINUTES` | `2` | *(delete this key)* |
| `MAX_AGE_DAYS` | `30` | `30` |

3. For first test, set `MAX_AGE_MINUTES=2` so recently uploaded files can be deleted after waiting 2+ minutes.
4. Save.

### Step 13: Increase timeout (optional but recommended)
1. **Configuration** → **General configuration** → **Edit**.
2. Timeout: **1 min**
3. Save.

### Step 14: Screenshot — Lambda Configuration
Capture:
- Function name
- Runtime Python 3.12
- Role name
- Environment variables

Save as: `docs/screenshots/01-lambda-config.png`

---

## Part D — Test

### Step 15: Wait and invoke
1. Wait at least **2 minutes** after uploading files (if using `MAX_AGE_MINUTES=2`).
2. Open the **Test** tab.
3. Create a test event:
   - Event name: `ManualCleanupTest`
   - Template: **hello-world** (or paste [`test-event.json`](test-event.json))
4. Click **Test**.

### Step 16: Screenshot — Test Invocation / Output
Capture the green success box and the logged deleted object names.

Save as: `docs/screenshots/01-test-output.png`

### Step 17: CloudWatch Logs
1. On the Lambda page → **Monitor** → **View CloudWatch logs**.
2. Open the latest log stream.
3. Confirm prints like:
   - `Bucket: ...`
   - `Deleted: old1.txt`
   - `Total deleted: N`

### Step 18: Screenshot — CloudWatch Logs
Save as: `docs/screenshots/01-cloudwatch-logs.png`

### Step 19: Final Result (S3 console)
1. Open the bucket again.
2. Confirm old objects are gone (with the short threshold) or remain as expected.
3. Screenshot the bucket object list.

Save as: `docs/screenshots/01-final-result.png`

---

## Part E — Finalise code for submission

### Step 20: Restore 30-day retention
1. In Lambda code / env vars:
   - Remove `MAX_AGE_MINUTES` (or leave empty).
   - Keep `MAX_AGE_DAYS=30`.
2. Deploy again.
3. Push the **30-day** version of `lambda_function.py` to GitHub.

---

## Part F — Cleanup (cost control)

1. Empty and delete the test bucket (or keep it empty).
2. Delete the Lambda function if you no longer need it.
3. Delete the IAM role (after deleting the function).

---

## Discussion point (include in your write-up)

**When would you use Lambda instead of S3 Lifecycle Rules?**

S3 Lifecycle Rules are the default for simple “delete after N days” retention. Use Lambda when you need **conditional logic** (for example delete only objects matching a name pattern or prefix), when cleanup must **call another service** (SNS, DynamoDB, ticket system), or when deletion depends on **tags / metadata / external state** that Lifecycle Rules cannot express.
