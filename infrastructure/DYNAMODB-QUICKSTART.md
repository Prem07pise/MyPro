# DynamoDB Quick Start Guide

This guide will help you quickly set up the DynamoDB tables for the DevSprint AI platform.

## Prerequisites

- AWS CLI installed and configured
- AWS account with DynamoDB permissions
- Completed Task 9.1 (Cognito setup)

## Quick Setup (5 minutes)

### Step 1: Deploy Tables

Choose your preferred method:

**Option A: CloudFormation (Recommended)**
```bash
cd infrastructure/scripts
chmod +x deploy-dynamodb.sh
./deploy-dynamodb.sh dev
```

**Option B: Direct CLI**
```bash
cd infrastructure/scripts
chmod +x create-dynamodb-cli.sh
./create-dynamodb-cli.sh dev
```

### Step 2: Verify Deployment

```bash
chmod +x verify-dynamodb.sh
./verify-dynamodb.sh dev
```

You should see:
```
✓ All DynamoDB tables verified successfully!
```

### Step 3: Update Backend Configuration

Copy the table names from the deployment output to `backend/.env`:

```env
DYNAMODB_USERS_TABLE=devsprint-users-dev
DYNAMODB_PROJECTS_TABLE=devsprint-projects-dev
DYNAMODB_DIAGRAMS_TABLE=devsprint-diagrams-dev
DYNAMODB_DEBUG_SESSIONS_TABLE=devsprint-debug-sessions-dev
DYNAMODB_RATE_LIMITS_TABLE=devsprint-rate-limits-dev
AWS_REGION=us-east-1
```

### Step 4: Test Connection (Optional)

```bash
# List tables
aws dynamodb list-tables --region us-east-1

# Check a specific table
aws dynamodb describe-table \
  --table-name devsprint-users-dev \
  --region us-east-1
```

## What Was Created?

5 DynamoDB tables with:
- ✅ On-demand billing (automatic scaling)
- ✅ Point-in-time recovery (35-day retention)
- ✅ Encryption at rest
- ✅ Global Secondary Indexes for efficient queries
- ✅ TTL on rate-limits table

## Tables Overview

| Table | Purpose | Key Features |
|-------|---------|--------------|
| **users** | User profiles | Email index for lookups |
| **projects** | Project metadata | Owner index, soft-delete support |
| **diagrams** | Diagram metadata | Project index for listing |
| **debug-sessions** | Debug history | Project & user indexes |
| **rate-limits** | API rate limiting | TTL for auto-cleanup |

## Common Issues

### "Table already exists"
- CloudFormation will update the existing table
- Direct CLI script will skip existing tables

### "Access Denied"
- Check your AWS credentials: `aws sts get-caller-identity`
- Ensure your IAM user has DynamoDB permissions

### "Region not found"
- Set AWS_REGION: `export AWS_REGION=us-east-1`
- Or specify in the script: `./deploy-dynamodb.sh dev`

## Next Steps

1. ✅ DynamoDB tables created
2. ➡️ Proceed to Task 9.3 (S3 buckets)
3. ➡️ Then Task 11 (DynamoDB data access layer)

## Cleanup

To remove all tables:

**CloudFormation:**
```bash
aws cloudformation delete-stack \
  --stack-name devsprint-dynamodb-dev \
  --region us-east-1
```

**Direct CLI:**
```bash
aws dynamodb delete-table --table-name devsprint-users-dev --region us-east-1
aws dynamodb delete-table --table-name devsprint-projects-dev --region us-east-1
aws dynamodb delete-table --table-name devsprint-diagrams-dev --region us-east-1
aws dynamodb delete-table --table-name devsprint-debug-sessions-dev --region us-east-1
aws dynamodb delete-table --table-name devsprint-rate-limits-dev --region us-east-1
```

## Resources

- [Full Documentation](README.md#task-92-create-dynamodb-tables)
- [Task Summary](TASK-9.2-SUMMARY.md)
- [AWS DynamoDB Docs](https://docs.aws.amazon.com/dynamodb/)
