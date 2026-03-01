# DevSprint AI Platform - Infrastructure Setup

This directory contains infrastructure-as-code templates and scripts for deploying AWS resources for the DevSprint AI platform.

## Overview

The DevSprint AI platform uses the following AWS services:
- **AWS Cognito**: User authentication and management
- **DynamoDB**: NoSQL database for application data
- **S3**: Object storage for diagrams and exports
- **Lambda**: Serverless compute for backend API
- **API Gateway**: HTTP API endpoint management
- **Amazon Bedrock**: AI/ML capabilities

## Directory Structure

```
infrastructure/
├── cloudformation/          # CloudFormation templates
│   ├── cognito-user-pool.yaml
│   ├── dynamodb-tables.yaml
│   ├── s3-storage.yaml
│   └── iam-roles.yaml
├── scripts/                 # Deployment scripts
│   ├── deploy-cognito.sh    # Bash deployment script
│   ├── deploy-cognito.ps1   # PowerShell deployment script
│   ├── create-cognito-cli.sh # Direct CLI creation script
│   ├── verify-cognito.sh    # Cognito verification script
│   ├── deploy-dynamodb.sh   # DynamoDB deployment (Bash)
│   ├── deploy-dynamodb.ps1  # DynamoDB deployment (PowerShell)
│   ├── create-dynamodb-cli.sh # Direct DynamoDB CLI creation
│   ├── verify-dynamodb.sh   # DynamoDB verification script
│   ├── deploy-s3.sh         # S3 deployment (Bash)
│   ├── deploy-s3.ps1        # S3 deployment (PowerShell)
│   ├── create-s3-cli.sh     # Direct S3 CLI creation
│   ├── verify-s3.sh         # S3 verification script
│   ├── deploy-iam.sh        # IAM deployment (Bash)
│   ├── deploy-iam.ps1       # IAM deployment (PowerShell)
│   ├── create-iam-cli.sh    # Direct IAM CLI creation
│   └── verify-iam.sh        # IAM verification script
└── README.md               # This file
```

## Prerequisites

1. **AWS Account**: You need an active AWS account
2. **AWS CLI**: Install and configure AWS CLI v2
   ```bash
   # Install AWS CLI (see https://aws.amazon.com/cli/)
   
   # Configure credentials
   aws configure
   ```
3. **Permissions**: Your AWS user/role needs permissions for:
   - Cognito (create/update user pools)
   - DynamoDB (create/update tables)
   - CloudFormation (if using CloudFormation approach)
   - IAM (for creating service roles)

## Task 9.1: Create AWS Cognito User Pool

This task sets up the authentication infrastructure for the DevSprint AI platform.

### Configuration Details

The Cognito User Pool is configured with:
- **Email as username**: Users sign in with their email address
- **Password policy**:
  - Minimum length: 8 characters
  - Requires: uppercase, lowercase, numbers, and symbols
  - Temporary password validity: 7 days
- **Email verification**: Automatic email verification enabled
- **App client**: Configured for user password authentication
- **Token validity**:
  - Access token: 60 minutes
  - ID token: 60 minutes
  - Refresh token: 30 days
- **Security**: Advanced security mode (AUDIT) enabled

### Deployment Options

#### Option 1: CloudFormation (Recommended)

CloudFormation provides infrastructure-as-code with rollback capabilities and change tracking.

**Using Bash (Linux/Mac/Git Bash):**
```bash
cd infrastructure/scripts
chmod +x deploy-cognito.sh
./deploy-cognito.sh dev
```

**Using PowerShell (Windows):**
```powershell
cd infrastructure\scripts
.\deploy-cognito.ps1 -Environment dev
```

**Parameters:**
- `Environment`: dev, staging, or prod (default: dev)
- `Region`: AWS region (default: us-east-1, or from AWS_REGION env var)

#### Option 2: Direct AWS CLI

For simpler setups without CloudFormation:

```bash
cd infrastructure/scripts
chmod +x create-cognito-cli.sh
./create-cognito-cli.sh dev
```

**Note**: This requires `jq` to be installed for JSON parsing.

### Post-Deployment Steps

1. **Retrieve Configuration**: After deployment, you'll see output like:
   ```
   User Pool ID: us-east-1_XXXXXXXXX
   Client ID: XXXXXXXXXXXXXXXXXXXXXXXXXX
   Region: us-east-1
   ```

2. **Update Backend Configuration**: Add these values to `backend/.env`:
   ```env
   COGNITO_USER_POOL_ID=us-east-1_XXXXXXXXX
   COGNITO_CLIENT_ID=XXXXXXXXXXXXXXXXXXXXXXXXXX
   AWS_REGION=us-east-1
   ```

3. **Verify Deployment**: Check the AWS Console:
   - Navigate to AWS Cognito service
   - Verify the user pool exists
   - Check the app client configuration

### Verification

To verify the Cognito setup:

```bash
# List user pools
aws cognito-idp list-user-pools --max-results 10 --region us-east-1

# Describe specific user pool
aws cognito-idp describe-user-pool \
  --user-pool-id YOUR_USER_POOL_ID \
  --region us-east-1

# List app clients
aws cognito-idp list-user-pool-clients \
  --user-pool-id YOUR_USER_POOL_ID \
  --region us-east-1
```

### Cleanup

To delete the Cognito resources:

**CloudFormation:**
```bash
aws cloudformation delete-stack \
  --stack-name devsprint-cognito-dev \
  --region us-east-1
```

**Direct CLI:**
```bash
# Delete app client first
aws cognito-idp delete-user-pool-client \
  --user-pool-id YOUR_USER_POOL_ID \
  --client-id YOUR_CLIENT_ID \
  --region us-east-1

# Delete user pool
aws cognito-idp delete-user-pool \
  --user-pool-id YOUR_USER_POOL_ID \
  --region us-east-1
```

## Troubleshooting

### AWS CLI Not Found
- Install AWS CLI: https://aws.amazon.com/cli/
- Verify installation: `aws --version`

### Credentials Not Configured
- Run `aws configure` and enter your credentials
- Or set environment variables:
  ```bash
  export AWS_ACCESS_KEY_ID=your_access_key
  export AWS_SECRET_ACCESS_KEY=your_secret_key
  export AWS_REGION=us-east-1
  ```

### Permission Denied Errors
- Ensure your AWS user has the necessary permissions
- Check IAM policies for Cognito and CloudFormation access

### Stack Already Exists
- If redeploying, CloudFormation will update the existing stack
- To force recreation, delete the stack first

### Email Sending Limits
- New AWS accounts have SES sandbox limits
- For production, request SES production access
- Or configure custom email provider

## Task 9.2: Create DynamoDB Tables

This task sets up the data persistence layer for the DevSprint AI platform.

### Table Configuration

The deployment creates 5 DynamoDB tables:

1. **Users Table** (`devsprint-users-{env}`)
   - Partition Key: `userId`
   - GSI: `email-index` for email-based lookups
   - Stores user profiles and preferences

2. **Projects Table** (`devsprint-projects-{env}`)
   - Partition Key: `projectId`
   - Sort Key: `ownerId`
   - GSI: `owner-index` (ownerId + createdAt) for user's projects
   - GSI: `deleted-index` (ownerId + deletedAt) for soft-deleted projects
   - Stores project metadata, progress, and scores

3. **Diagrams Table** (`devsprint-diagrams-{env}`)
   - Partition Key: `diagramId`
   - Sort Key: `projectId`
   - GSI: `project-index` (projectId + createdAt) for project's diagrams
   - Stores diagram metadata and S3 references

4. **Debug Sessions Table** (`devsprint-debug-sessions-{env}`)
   - Partition Key: `sessionId`
   - Sort Key: `projectId`
   - GSI: `project-index` (projectId + createdAt) for project's sessions
   - GSI: `user-index` (userId + createdAt) for user's sessions
   - Stores debug analysis history

5. **Rate Limits Table** (`devsprint-rate-limits-{env}`)
   - Partition Key: `userId`
   - Sort Key: `endpoint`
   - TTL enabled on `ttl` attribute for automatic cleanup
   - Tracks API rate limiting per user

### Features

All tables include:
- **On-demand billing**: Automatic scaling based on traffic
- **Point-in-time recovery**: 35-day retention for data recovery
- **Encryption at rest**: SSE enabled for security
- **Deletion protection**: Enabled for production environments
- **Global Secondary Indexes**: For efficient query patterns

### Deployment Options

#### Option 1: CloudFormation (Recommended)

**Using Bash (Linux/Mac/Git Bash):**
```bash
cd infrastructure/scripts
chmod +x deploy-dynamodb.sh
./deploy-dynamodb.sh dev
```

**Using PowerShell (Windows):**
```powershell
cd infrastructure\scripts
.\deploy-dynamodb.ps1 -Environment dev
```

**Parameters:**
- `Environment`: dev, staging, or prod (default: dev)
- `Region`: AWS region (default: us-east-1, or from AWS_REGION env var)

#### Option 2: Direct AWS CLI

For simpler setups without CloudFormation:

```bash
cd infrastructure/scripts
chmod +x create-dynamodb-cli.sh
./create-dynamodb-cli.sh dev
```

### Post-Deployment Steps

1. **Retrieve Configuration**: After deployment, you'll see output with all table names

2. **Update Backend Configuration**: Add these values to `backend/.env`:
   ```env
   DYNAMODB_USERS_TABLE=devsprint-users-dev
   DYNAMODB_PROJECTS_TABLE=devsprint-projects-dev
   DYNAMODB_DIAGRAMS_TABLE=devsprint-diagrams-dev
   DYNAMODB_DEBUG_SESSIONS_TABLE=devsprint-debug-sessions-dev
   DYNAMODB_RATE_LIMITS_TABLE=devsprint-rate-limits-dev
   AWS_REGION=us-east-1
   ```

3. **Verify Deployment**: Run the verification script:
   ```bash
   cd infrastructure/scripts
   chmod +x verify-dynamodb.sh
   ./verify-dynamodb.sh dev
   ```

### Verification

To verify the DynamoDB setup manually:

```bash
# List all tables
aws dynamodb list-tables --region us-east-1

# Describe specific table
aws dynamodb describe-table \
  --table-name devsprint-users-dev \
  --region us-east-1

# Check table status
aws dynamodb describe-table \
  --table-name devsprint-users-dev \
  --region us-east-1 \
  --query 'Table.TableStatus' \
  --output text
```

### Cleanup

To delete the DynamoDB resources:

**CloudFormation:**
```bash
aws cloudformation delete-stack \
  --stack-name devsprint-dynamodb-dev \
  --region us-east-1
```

**Direct CLI:**
```bash
# Delete each table
aws dynamodb delete-table --table-name devsprint-users-dev --region us-east-1
aws dynamodb delete-table --table-name devsprint-projects-dev --region us-east-1
aws dynamodb delete-table --table-name devsprint-diagrams-dev --region us-east-1
aws dynamodb delete-table --table-name devsprint-debug-sessions-dev --region us-east-1
aws dynamodb delete-table --table-name devsprint-rate-limits-dev --region us-east-1
```

## Task 9.3: Create S3 Buckets for Storage

This task sets up the object storage infrastructure for diagrams, exports, and backups.

### Bucket Configuration

The deployment creates a single S3 bucket with a logical folder structure:

**Bucket Name**: `devsprint-storage-{environment}-{account-id}`

**Folder Structure**:
```
devsprint-storage-{env}-{account}/
├── diagrams/     - Architecture diagrams (JSON and PNG)
├── exports/      - Exported diagram files
└── backups/      - Database backups
```

**Note**: S3 folders are logical prefixes, not physical directories. They are created automatically when objects are uploaded.

### Features

The S3 bucket includes:
- **Versioning**: Enabled for file recovery (Requirement 24.2)
- **Encryption**: AES256 encryption at rest (Requirement 6.7)
- **Public Access Block**: All public access blocked for security
- **CORS**: Configured for frontend access via presigned URLs
- **Lifecycle Policies**:
  - Archive old versions to GLACIER after 90 days
  - Delete old versions after 365 days
  - Cleanup incomplete multipart uploads after 7 days
- **Bucket Policy**: Allows Lambda function access, denies unencrypted uploads

### Deployment Options

#### Option 1: CloudFormation (Recommended)

**Using Bash (Linux/Mac/Git Bash):**
```bash
cd infrastructure/scripts
chmod +x deploy-s3.sh
./deploy-s3.sh dev
```

**Using PowerShell (Windows):**
```powershell
cd infrastructure\scripts
.\deploy-s3.ps1 -Environment dev
```

**Parameters:**
- `Environment`: dev, staging, or prod (default: dev)
- `Region`: AWS region (default: us-east-1, or from AWS_REGION env var)

#### Option 2: Direct AWS CLI

For simpler setups without CloudFormation:

```bash
cd infrastructure/scripts
chmod +x create-s3-cli.sh
./create-s3-cli.sh dev
```

### Post-Deployment Steps

1. **Retrieve Configuration**: After deployment, you'll see the bucket name

2. **Update Backend Configuration**: Add this value to `backend/.env`:
   ```env
   S3_STORAGE_BUCKET=devsprint-storage-dev-123456789012
   AWS_REGION=us-east-1
   ```

3. **Verify Deployment**: Run the verification script:
   ```bash
   cd infrastructure/scripts
   chmod +x verify-s3.sh
   ./verify-s3.sh dev
   ```

### Verification

To verify the S3 setup manually:

```bash
# Check if bucket exists
aws s3api head-bucket --bucket devsprint-storage-dev-123456789012

# Check versioning
aws s3api get-bucket-versioning --bucket devsprint-storage-dev-123456789012

# Check encryption
aws s3api get-bucket-encryption --bucket devsprint-storage-dev-123456789012

# List bucket contents
aws s3 ls s3://devsprint-storage-dev-123456789012/
```

### Cleanup

To delete the S3 resources:

**CloudFormation:**
```bash
# Empty bucket first (required)
aws s3 rm s3://devsprint-storage-dev-123456789012 --recursive

# Delete stack
aws cloudformation delete-stack \
  --stack-name devsprint-s3-dev \
  --region us-east-1
```

**Direct CLI:**
```bash
# Empty bucket first
aws s3 rm s3://devsprint-storage-dev-123456789012 --recursive

# Delete bucket
aws s3 rb s3://devsprint-storage-dev-123456789012 --force
```

## Task 9.4: Create IAM Roles and Policies

This task sets up IAM roles and policies for Lambda functions to access AWS services following least-privilege principles.

### Role Configuration

The deployment creates 2 IAM roles:

1. **Lambda Execution Role** (`devsprint-lambda-execution-role-{env}`)
   - **Purpose**: General backend Lambda functions
   - **Permissions**:
     - CloudWatch Logs (write logs)
     - DynamoDB (read/write all tables)
     - S3 (read/write storage bucket)
     - S3 (generate presigned URLs)
   - **Use Cases**: Authentication, project management, rate limiting

2. **Bedrock Access Role** (`devsprint-bedrock-access-role-{env}`)
   - **Purpose**: AI-powered Lambda functions
   - **Permissions**:
     - CloudWatch Logs (write logs)
     - Amazon Bedrock (invoke Claude models)
     - DynamoDB (read/write diagrams, debug sessions, projects)
     - S3 (read/write diagrams and exports)
   - **Use Cases**: Architecture generation, code debugging, score calculation

### Security Principles

- **Least Privilege**: Each role has only minimum required permissions
- **Separation of Concerns**: Backend operations separated from AI operations
- **Resource-Level Permissions**: Specific table and bucket ARNs, not wildcards
- **Environment Scoping**: Roles scoped to environment-specific resources

### Deployment Options

#### Option 1: CloudFormation (Recommended)

**Using Bash (Linux/Mac/Git Bash):**
```bash
cd infrastructure/scripts
chmod +x deploy-iam.sh
./deploy-iam.sh dev
```

**Using PowerShell (Windows):**
```powershell
cd infrastructure\scripts
.\deploy-iam.ps1 -Environment dev
```

**Parameters:**
- `Environment`: dev, staging, or prod (default: dev)
- `Region`: AWS region (default: us-east-1, or from AWS_REGION env var)

#### Option 2: Direct AWS CLI

For simpler setups without CloudFormation:

```bash
cd infrastructure/scripts
chmod +x create-iam-cli.sh
./create-iam-cli.sh dev
```

### Post-Deployment Steps

1. **Retrieve Configuration**: After deployment, you'll see the role ARNs

2. **Update Backend Configuration**: Add these values to `backend/.env`:
   ```env
   LAMBDA_EXECUTION_ROLE_ARN=arn:aws:iam::123456789012:role/devsprint-lambda-execution-role-dev
   BEDROCK_ACCESS_ROLE_ARN=arn:aws:iam::123456789012:role/devsprint-bedrock-access-role-dev
   AWS_REGION=us-east-1
   ```

3. **Verify Deployment**: Run the verification script:
   ```bash
   cd infrastructure/scripts
   chmod +x verify-iam.sh
   ./verify-iam.sh dev
   ```

### Verification

To verify the IAM setup manually:

```bash
# Check if roles exist
aws iam get-role --role-name devsprint-lambda-execution-role-dev
aws iam get-role --role-name devsprint-bedrock-access-role-dev

# List attached policies
aws iam list-attached-role-policies --role-name devsprint-lambda-execution-role-dev
aws iam list-role-policies --role-name devsprint-lambda-execution-role-dev
```

### Cleanup

To delete the IAM resources:

**CloudFormation:**
```bash
aws cloudformation delete-stack \
  --stack-name devsprint-iam-dev \
  --region us-east-1
```

**Direct CLI:**
```bash
# Detach managed policies
aws iam detach-role-policy \
  --role-name devsprint-lambda-execution-role-dev \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole

# Delete inline policies
aws iam delete-role-policy \
  --role-name devsprint-lambda-execution-role-dev \
  --policy-name devsprint-lambda-dynamodb-dev

# Delete role
aws iam delete-role --role-name devsprint-lambda-execution-role-dev
```

## Next Steps

After completing Tasks 9.1-9.4, proceed to:
- **Task 10**: Integrate Cognito authentication in the backend
- **Task 11**: Implement DynamoDB data access layer
- **Task 12**: Implement S3 storage service (S3Helper utility class)
- **Task 13**: Deploy backend to AWS Lambda

## Resources

- [AWS Cognito Documentation](https://docs.aws.amazon.com/cognito/)
- [AWS DynamoDB Documentation](https://docs.aws.amazon.com/dynamodb/)
- [AWS S3 Documentation](https://docs.aws.amazon.com/s3/)
- [CloudFormation User Guide](https://docs.aws.amazon.com/cloudformation/)
- [AWS CLI Reference](https://docs.aws.amazon.com/cli/)
- [DevSprint AI Requirements](../.kiro/specs/devsprint-ai-platform/requirements.md)
