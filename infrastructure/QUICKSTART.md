# Quick Start: AWS Cognito Setup

This guide will help you quickly set up AWS Cognito for the DevSprint AI platform.

## Prerequisites Checklist

- [ ] AWS account created
- [ ] AWS CLI installed (`aws --version`)
- [ ] AWS credentials configured (`aws sts get-caller-identity`)

## Quick Setup (5 minutes)

### Step 1: Choose Your Method

**Method A: CloudFormation (Recommended)**
- ✅ Infrastructure as code
- ✅ Easy rollback
- ✅ Change tracking
- ✅ Best for team environments

**Method B: Direct CLI**
- ✅ Simpler, no CloudFormation knowledge needed
- ✅ Faster for single resources
- ⚠️ Manual tracking required

### Step 2: Deploy

#### Windows (PowerShell):
```powershell
cd infrastructure\scripts
.\deploy-cognito.ps1 -Environment dev
```

#### Linux/Mac/Git Bash:
```bash
cd infrastructure/scripts
chmod +x deploy-cognito.sh
./deploy-cognito.sh dev
```

### Step 3: Copy Configuration

The script will output something like:
```
User Pool ID: us-east-1_ABC123XYZ
Client ID: 1a2b3c4d5e6f7g8h9i0j
Region: us-east-1
```

### Step 4: Update Backend

Open `backend/.env` and update:
```env
COGNITO_USER_POOL_ID=us-east-1_ABC123XYZ
COGNITO_CLIENT_ID=1a2b3c4d5e6f7g8h9i0j
AWS_REGION=us-east-1
```

### Step 5: Verify

```bash
# Test AWS connection
aws cognito-idp describe-user-pool \
  --user-pool-id YOUR_USER_POOL_ID \
  --region us-east-1
```

## Common Issues

### "AWS CLI not found"
```bash
# Install AWS CLI
# Windows: Download from https://aws.amazon.com/cli/
# Mac: brew install awscli
# Linux: sudo apt-get install awscli
```

### "Credentials not configured"
```bash
aws configure
# Enter your:
# - AWS Access Key ID
# - AWS Secret Access Key
# - Default region (us-east-1)
# - Output format (json)
```

### "Permission denied"
Your AWS user needs these permissions:
- `cognito-idp:CreateUserPool`
- `cognito-idp:CreateUserPoolClient`
- `cloudformation:*` (if using CloudFormation)

## What's Next?

After Cognito is set up:
1. ✅ Task 9.1 Complete!
2. ➡️ Task 9.2: Create DynamoDB tables
3. ➡️ Task 9.3: Create S3 buckets
4. ➡️ Task 10: Integrate Cognito in backend code

## Need Help?

- Check `infrastructure/README.md` for detailed documentation
- Review CloudFormation template: `infrastructure/cloudformation/cognito-user-pool.yaml`
- AWS Cognito Console: https://console.aws.amazon.com/cognito/

## Configuration Summary

Your Cognito setup includes:
- ✅ Email-based authentication
- ✅ Strong password policy (8+ chars, mixed case, numbers, symbols)
- ✅ Email verification enabled
- ✅ Token-based authentication (JWT)
- ✅ 60-minute access tokens
- ✅ 30-day refresh tokens
- ✅ Security monitoring enabled
