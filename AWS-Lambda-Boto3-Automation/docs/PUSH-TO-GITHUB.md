# How to Push This Project to GitHub

Follow these small steps after you finish AWS testing and add screenshots.

## Step 1 — Create a GitHub repository
1. Open [https://github.com/new](https://github.com/new)
2. Repository name: `AWS-Lambda-Boto3-Automation` (or any name you like)
3. Keep it **Public** (unless instructor says otherwise)
4. Do **not** initialize with README (this folder already has one)
5. Click **Create repository**

## Step 2 — Open terminal in this folder
```powershell
cd "c:\Users\patpre01\Devapps\AWS-Lambda-Boto3-Automation"
```

## Step 3 — Initialize git and commit
```powershell
git init
git add .
git commit -m "Add AWS Lambda Boto3 automation assignments 1-4 with step guides"
```

## Step 4 — Connect remote and push
Replace `PreranaPatil-DevOps` with yours:

```powershell
git branch -M main
git remote add origin https://github.com/PreranaPatil-DevOps/AWS-Lambda-Boto3-Automation.git
git push -u origin main
```

## Step 5 — Share the link
Copy the repo URL, for example:

`https://github.com/YOUR_GITHUB_USERNAME/AWS-Lambda-Boto3-Automation`

Include this URL in your certification submission along with screenshots and `docs/SUBMISSION-DOCUMENT.md`.

## Step 6 — Add screenshots before final push
1. Put PNGs into `docs/screenshots/`
2. Commit again:
```powershell
git add docs/screenshots
git commit -m "Add assignment screenshots for submission"
git push
```
