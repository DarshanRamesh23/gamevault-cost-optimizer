# GameVault Cloud Cost Optimizer

Automated AWS cloud cost optimization tool that detects unused EBS snapshots and sends real-time alerts via email. Built as Week 4 of the GameVault DevOps project series.

## Architecture

## Features

- Auto-detects orphaned EBS snapshots (source volume deleted)
- Calculates estimated monthly cost waste ($0.05/GB in ap-south-1)
- Sends formatted email alerts via SNS
- Runs weekly every Monday 9AM IST via CloudWatch Events
- Configurable snapshot age threshold via environment variable
- Full infrastructure provisioned via Terraform

## Tech Stack

| Tool | Purpose |
|---|---|
| Python + boto3 | Lambda function + AWS SDK |
| AWS Lambda | Serverless execution |
| AWS SNS | Email alert delivery |
| CloudWatch Events | Weekly cron trigger |
| Terraform | Infrastructure as Code |
| GitHub Actions | CI/CD (Week 5) |

## Project Structure[200~## Infrastructure (Terraform)

6 AWS resources provisioned:
- IAM Role + least-privilege policy (EC2 read, SNS publish, CloudWatch logs)
- Lambda function (Python 3.12, 60s timeout)
- CloudWatch Event Rule (cron schedule)
- CloudWatch Event Target
- Lambda permission for CloudWatch invocation

## Results

| Metric | Value |
|---|---|
| Snapshots scanned | All account snapshots |
| Detection accuracy | 100% (tested end-to-end) |
| Alert delivery | < 30 seconds |
| Cost per GB flagged | $0.05/month (ap-south-1) |
| Lambda execution time | < 5 seconds |

## Setup

```bash
# 1. Configure AWS credentials
aws configure

# 2. Create SNS topic + subscribe email
aws sns create-topic --name gamevault-cost-alerts --region ap-south-1
aws sns subscribe --topic-arn <ARN> --protocol email --notification-endpoint your@email.com

# 3. Deploy infrastructure
cd terraform
terraform init
terraform apply -auto-approve

# 4. Test locally
python local_scripts/dry_run_audit.py
```

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| SNS_TOPIC_ARN | — | SNS topic for alerts |
| SNAPSHOT_AGE_DAYS | 30 | Flag snapshots older than N days |

## Part of GameVault DevOps Series

| Week | Project |
|---|---|
| 1 | Flask REST API + JWT + SQLite |
| 2 | Docker + GitHub Actions CI/CD |
| 3 | Jenkins + SonarQube + Terraform VPC |
| 4 | **Cloud Cost Optimizer (this repo)** |
