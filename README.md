# AWS-Lambda-Boto3-Automation
AWS-Lambda-Boto3-Automation

# AWS Automation with Lambda & Boto3

Complete end-to-end solutions for **4 graded assignments** using Python 3.12+, Boto3, IAM least-privilege policies, and Amazon EventBridge.

| # | Assignment | Folder |
|---|------------|--------|
| 1 | Automated S3 Bucket Cleanup (objects older than 30 days) | [`AWS-Lambda-Boto3-Automation/assignment-01-s3-cleanup](assignment-01-s3-cleanup/) |
| 2 | Automated EBS Snapshot Creation and Cleanup | [`assignment-02-ebs-snapshot/`](assignment-02-ebs-snapshot/) |
| 3 | Auto-Tagging EC2 Instances on Launch | [`assignment-03-ec2-autotag/`](assignment-03-ec2-autotag/) |
| 4 | Daily AWS Cost Alert (Cost Explorer + SNS) | [`assignment-04-cost-alert/`](assignment-04-cost-alert/) |

---


## Runtime & best practices used

- Lambda runtime: **Python 3.12**
- Scheduling/events: **Amazon EventBridge**
- EC2 type for any instance work: **t3.micro**
- IAM: **inline least-privilege** policies (no `*FullAccess`)
- All functions **print/log resource IDs** for CloudWatch visibility

