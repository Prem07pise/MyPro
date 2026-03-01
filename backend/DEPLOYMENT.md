# DevSprint AI Backend - Lambda Deployment Guide

This guide covers deploying the FastAPI backend to AWS Lambda using either Serverless Framework or AWS SAM.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Configuration](#configuration)
- [Deployment Options](#deployment-options)
  - [Option 1: Serverless Framework](#option-1-serverless-framework)
  - [Option 2: AWS SAM](#option-2-aws-sam)
- [Environment Variables](#environment-variables)
- [Post-Deployment](#post-deployment)
- [Troubleshooting](#troubleshooting)

## Prerequisites

### Required Tools

1. **AWS CLI** - Configure with your AWS credentials
   ```bash
   aws configure
   ```

2. **Python 3.11** - Required runtime version
   ```bash
   python --version  # Should be 3.11.x
   ```

3. **Choose ONE deployment tool:**

   **Option A: Serverless Framework**
   ```bash
   npm install -g serverless
   npm install --save-dev serverless-python-requirements
   ```

   **Option B: AWS SAM CLI**
   ```bash
   # Install from: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html
   sam --version
   ```

4. **Docker** (required for SAM, optional for Serverless)
   - Used to build Python dependencies in a Lambda-compatible environment
   - Download from: https://www.docker.com/products/docker-desktop

### AWS Resources Required

Before deploying, ensure these AWS resources exist:

1. **AWS Cognito User Pool**
   - User Pool ID
   - App Client ID

2. **DynamoDB Tables** (will be created if using infrastructure-as-code):
   - `devsprint-users-{env}`
   - `devsprint-projects-{env}`
   - `devsprint-diagrams-{env}`
   - `devsprint-debug-sessions-{env}`
   - `devsprint-rate-limits-{env}`

3. **S3 Bucket** (will be created if using infrastructure-as-code):
   - `devsprint-storage-{env}-{account-id}`

4. **IAM Permissions**:
   - Lambda execution role
   - DynamoDB access
   - S3 access
   - Cognito access
   - Bedrock access
   - CloudWatch Logs access

## Configuration

### 1. Environment Variables

Copy the example environment file and configure it:

```bash
cp .env.example .env
```

Edit `.env` with your values:

```bash
# JWT Configuration
JWT_SECRET_KEY=your-secure-secret-key-change-this
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=1440

# AWS Configuration
AWS_REGION=us-east-1

# Cognito Configuration
COGNITO_USER_POOL_ID=us-east-1_XXXXXXXXX
COGNITO_CLIENT_ID=your-client-id

# Bedrock Configuration
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0

# Environment
ENVIRONMENT=dev
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

## Deployment Options

### Option 1: Serverless Framework

#### Configuration File

The deployment uses `serverless.yml` which includes:
- Lambda function configuration (timeout: 30s, memory: 1024MB)
- API Gateway HTTP API setup
- IAM role with necessary permissions
- Environment variable injection
- Python dependencies packaging

#### Deploy

**Quick Deploy (dev environment):**
```bash
chmod +x deploy.sh
./deploy.sh
```

**Deploy to specific stage/region:**
```bash
./deploy.sh staging us-west-2
```

**Manual deployment:**
```bash
# Deploy to dev
serverless deploy --stage dev --region us-east-1

# Deploy to staging
serverless deploy --stage staging --region us-east-1

# Deploy to production
serverless deploy --stage prod --region us-east-1
```

#### Useful Serverless Commands

```bash
# View deployment info
serverless info --stage dev

# View logs
serverless logs -f api --stage dev --tail

# Remove deployment
serverless remove --stage dev

# Invoke function locally
serverless invoke local -f api --data '{"path": "/v1/health", "httpMethod": "GET"}'
```

### Option 2: AWS SAM

#### Configuration File

The deployment uses `template.yaml` which includes:
- Lambda function configuration (timeout: 30s, memory: 1024MB)
- HTTP API Gateway setup
- IAM policies for AWS services
- CloudFormation parameters
- CORS configuration

#### Deploy

**Quick Deploy (dev environment):**
```bash
chmod +x deploy-sam.sh
./deploy-sam.sh
```

**Deploy to specific environment/region:**
```bash
./deploy-sam.sh staging us-west-2
```

**Manual deployment:**
```bash
# Build the application
sam build --use-container

# Deploy with guided prompts (first time)
sam deploy --guided

# Deploy with parameters
sam deploy \
  --stack-name devsprint-backend-dev \
  --region us-east-1 \
  --capabilities CAPABILITY_IAM \
  --parameter-overrides \
      Environment=dev \
      JWTSecretKey=your-secret-key \
      CognitoUserPoolId=us-east-1_XXXXXXXXX \
      CognitoClientId=your-client-id \
  --resolve-s3
```

#### Useful SAM Commands

```bash
# View stack outputs
aws cloudformation describe-stacks \
  --stack-name devsprint-backend-dev \
  --query 'Stacks[0].Outputs'

# View logs
sam logs -n DevSprintAPIFunction --stack-name devsprint-backend-dev --tail

# Delete stack
sam delete --stack-name devsprint-backend-dev

# Test locally
sam local start-api
```

## Environment Variables

The Lambda function receives these environment variables:

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `JWT_SECRET_KEY` | Secret key for JWT signing | Yes | - |
| `JWT_ALGORITHM` | JWT algorithm | No | HS256 |
| `JWT_EXPIRATION_MINUTES` | Token expiration time | No | 1440 |
| `AWS_REGION` | AWS region | Yes | us-east-1 |
| `COGNITO_USER_POOL_ID` | Cognito User Pool ID | Yes | - |
| `COGNITO_CLIENT_ID` | Cognito Client ID | Yes | - |
| `DYNAMODB_USERS_TABLE` | Users table name | Yes | devsprint-users-{env} |
| `DYNAMODB_PROJECTS_TABLE` | Projects table name | Yes | devsprint-projects-{env} |
| `DYNAMODB_DIAGRAMS_TABLE` | Diagrams table name | Yes | devsprint-diagrams-{env} |
| `DYNAMODB_DEBUG_SESSIONS_TABLE` | Debug sessions table name | Yes | devsprint-debug-sessions-{env} |
| `DYNAMODB_RATE_LIMITS_TABLE` | Rate limits table name | Yes | devsprint-rate-limits-{env} |
| `S3_STORAGE_BUCKET` | S3 bucket name | Yes | devsprint-storage-{env}-{account} |
| `BEDROCK_MODEL_ID` | Bedrock model identifier | No | anthropic.claude-3-sonnet-20240229-v1:0 |
| `ENVIRONMENT` | Environment name | Yes | dev |

## Post-Deployment

### 1. Test the Deployment

After deployment, test the API:

```bash
# Get the API endpoint (Serverless)
API_URL=$(serverless info --stage dev | grep "endpoint:" | awk '{print $2}')

# Get the API endpoint (SAM)
API_URL=$(aws cloudformation describe-stacks \
  --stack-name devsprint-backend-dev \
  --query 'Stacks[0].Outputs[?OutputKey==`ApiUrl`].OutputValue' \
  --output text)

# Test health endpoint
curl $API_URL/v1/health

# View API documentation
echo "API Docs: ${API_URL}/docs"
```

### 2. Monitor the Function

**CloudWatch Logs:**
```bash
# Serverless
serverless logs -f api --stage dev --tail

# SAM
sam logs -n DevSprintAPIFunction --stack-name devsprint-backend-dev --tail

# AWS CLI
aws logs tail /aws/lambda/devsprint-api-dev --follow
```

**CloudWatch Metrics:**
- Invocations
- Duration
- Errors
- Throttles
- Concurrent Executions

### 3. Update Frontend Configuration

Update your frontend `.env` file with the API endpoint:

```bash
NEXT_PUBLIC_API_URL=https://your-api-id.execute-api.us-east-1.amazonaws.com/dev
```

## Lambda Configuration Details

### Function Settings

- **Runtime**: Python 3.11
- **Timeout**: 30 seconds
- **Memory**: 1024 MB
- **Architecture**: x86_64
- **Handler**: `lambda_handler.lambda_handler`

### Why These Settings?

**Timeout (30 seconds):**
- AI operations (Bedrock) can take 10-20 seconds
- Allows buffer for cold starts and complex operations
- Requirement 4.6 specifies 3-second response time for most operations
- Requirement 5.6 allows 30 seconds for AI processing

**Memory (1024 MB):**
- FastAPI application with dependencies requires ~500MB
- Additional memory for AI request/response processing
- Provides headroom for concurrent request handling
- More memory = faster CPU allocation in Lambda

### Cold Start Optimization

The Lambda function uses Mangum adapter which:
- Efficiently translates API Gateway events to ASGI
- Minimizes cold start overhead
- Supports HTTP and WebSocket protocols
- Handles binary responses (for file exports)

**Cold Start Times:**
- First invocation: ~2-3 seconds
- Warm invocations: ~50-200ms

**Optimization Tips:**
1. Use provisioned concurrency for production
2. Keep dependencies minimal
3. Use Lambda layers for large dependencies
4. Enable X-Ray tracing for performance insights

## Troubleshooting

### Common Issues

#### 1. Deployment Fails - Missing Permissions

**Error:** `User is not authorized to perform: lambda:CreateFunction`

**Solution:** Ensure your AWS credentials have sufficient permissions:
```bash
aws sts get-caller-identity  # Verify your identity
```

Required IAM permissions:
- Lambda: CreateFunction, UpdateFunctionCode, UpdateFunctionConfiguration
- IAM: CreateRole, AttachRolePolicy
- API Gateway: CreateApi, CreateRoute
- CloudFormation: CreateStack, UpdateStack (for SAM)

#### 2. Function Timeout

**Error:** `Task timed out after 30.00 seconds`

**Solution:**
- Check CloudWatch logs for slow operations
- Optimize database queries
- Consider increasing timeout for AI operations
- Use async operations where possible

#### 3. Import Errors

**Error:** `Unable to import module 'lambda_handler': No module named 'mangum'`

**Solution:**
- Ensure dependencies are packaged correctly
- For Serverless: Check `serverless-python-requirements` plugin
- For SAM: Use `sam build --use-container`
- Verify `requirements.txt` includes all dependencies

#### 4. Environment Variables Not Set

**Error:** `KeyError: 'JWT_SECRET_KEY'`

**Solution:**
- Verify `.env` file exists and is loaded
- Check deployment configuration includes environment variables
- For Serverless: Check `provider.environment` in `serverless.yml`
- For SAM: Check `Parameters` in `template.yaml`

#### 5. CORS Issues

**Error:** `Access to fetch at '...' from origin '...' has been blocked by CORS policy`

**Solution:**
- Update CORS configuration in deployment files
- For Serverless: Check API Gateway CORS settings
- For SAM: Update `CorsConfiguration` in `template.yaml`
- Ensure frontend origin is in allowed origins list

#### 6. DynamoDB Access Denied

**Error:** `User is not authorized to perform: dynamodb:GetItem`

**Solution:**
- Verify IAM role has DynamoDB permissions
- Check table names match environment variables
- Ensure tables exist in the correct region
- Review IAM policy statements in deployment config

### Debug Locally

**Test Lambda handler locally:**
```python
# test_lambda_local.py
from lambda_handler import lambda_handler

event = {
    "httpMethod": "GET",
    "path": "/v1/health",
    "headers": {},
    "body": None
}

context = {}
response = lambda_handler(event, context)
print(response)
```

**Run FastAPI locally:**
```bash
# Use uvicorn for local development
uvicorn app.main:app --reload --port 8000
```

### View Detailed Logs

```bash
# Serverless Framework
serverless logs -f api --stage dev --startTime 5m

# AWS SAM
sam logs -n DevSprintAPIFunction --stack-name devsprint-backend-dev --start-time '5min ago'

# AWS CLI
aws logs filter-log-events \
  --log-group-name /aws/lambda/devsprint-api-dev \
  --start-time $(date -u -d '5 minutes ago' +%s)000
```

## Performance Optimization

### 1. Provisioned Concurrency

For production, enable provisioned concurrency to eliminate cold starts:

```bash
# Serverless Framework
serverless deploy --stage prod --concurrency 5

# AWS CLI
aws lambda put-provisioned-concurrency-config \
  --function-name devsprint-api-prod \
  --provisioned-concurrent-executions 5
```

### 2. Lambda Layers

Move large dependencies to Lambda layers:

```yaml
# serverless.yml
layers:
  dependencies:
    path: layer
    compatibleRuntimes:
      - python3.11
```

### 3. VPC Configuration

If accessing VPC resources (RDS, ElastiCache):

```yaml
# serverless.yml
provider:
  vpc:
    securityGroupIds:
      - sg-xxxxxxxxx
    subnetIds:
      - subnet-xxxxxxxxx
      - subnet-yyyyyyyyy
```

**Note:** VPC configuration increases cold start time by 5-10 seconds.

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Deploy Backend

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Setup Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
      
      - name: Run tests
        run: |
          cd backend
          pytest tests/
      
      - name: Deploy to AWS
        env:
          AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
          AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
        run: |
          cd backend
          npm install -g serverless
          serverless deploy --stage prod
```

## Additional Resources

- [AWS Lambda Documentation](https://docs.aws.amazon.com/lambda/)
- [Serverless Framework Documentation](https://www.serverless.com/framework/docs)
- [AWS SAM Documentation](https://docs.aws.amazon.com/serverless-application-model/)
- [Mangum Documentation](https://mangum.io/)
- [FastAPI Deployment Guide](https://fastapi.tiangolo.com/deployment/)

## Support

For issues or questions:
1. Check CloudWatch logs for error details
2. Review this troubleshooting guide
3. Consult AWS Lambda documentation
4. Check FastAPI and Mangum documentation
