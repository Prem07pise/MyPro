# Quick Start - Lambda Deployment

This guide will get your FastAPI backend deployed to AWS Lambda in under 10 minutes.

## Prerequisites Checklist

- [ ] AWS Account with credentials configured (`aws configure`)
- [ ] Python 3.11 installed
- [ ] Node.js and npm installed (for Serverless Framework)
- [ ] AWS Cognito User Pool created
- [ ] `.env` file configured

## Option 1: Serverless Framework (Recommended)

### Step 1: Install Serverless Framework

```bash
npm install -g serverless
```

### Step 2: Install Dependencies

```bash
# Install Node.js dependencies
npm install

# Install Python dependencies
pip install -r requirements.txt
```

### Step 3: Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your values
nano .env  # or use your preferred editor
```

Required values:
- `JWT_SECRET_KEY`: Generate with `openssl rand -hex 32`
- `COGNITO_USER_POOL_ID`: From AWS Cognito console
- `COGNITO_CLIENT_ID`: From AWS Cognito console

### Step 4: Deploy

```bash
# Make deploy script executable
chmod +x deploy.sh

# Deploy to dev environment
./deploy.sh dev us-east-1
```

### Step 5: Test

```bash
# Get your API endpoint
serverless info --stage dev

# Test health endpoint
curl https://your-api-id.execute-api.us-east-1.amazonaws.com/dev/v1/health

# View API docs
open https://your-api-id.execute-api.us-east-1.amazonaws.com/dev/docs
```

## Option 2: AWS SAM

### Step 1: Install AWS SAM CLI

Follow instructions at: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html

### Step 2: Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt
```

### Step 3: Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your values
nano .env
```

### Step 4: Deploy

```bash
# Make deploy script executable
chmod +x deploy-sam.sh

# Deploy to dev environment
./deploy-sam.sh dev us-east-1
```

### Step 5: Test

```bash
# Get your API endpoint from CloudFormation outputs
aws cloudformation describe-stacks \
  --stack-name devsprint-backend-dev \
  --query 'Stacks[0].Outputs[?OutputKey==`ApiUrl`].OutputValue' \
  --output text

# Test health endpoint
curl https://your-api-id.execute-api.us-east-1.amazonaws.com/dev/v1/health
```

## Common Commands

### Serverless Framework

```bash
# View deployment info
serverless info --stage dev

# View logs
serverless logs -f api --stage dev --tail

# Remove deployment
serverless remove --stage dev
```

### AWS SAM

```bash
# View stack info
sam list stack-outputs --stack-name devsprint-backend-dev

# View logs
sam logs -n DevSprintAPIFunction --stack-name devsprint-backend-dev --tail

# Delete stack
sam delete --stack-name devsprint-backend-dev
```

## Troubleshooting

### Issue: "Module not found" error

**Solution:** Ensure all dependencies are in `requirements.txt` and rebuild:

```bash
# Serverless
serverless deploy --force

# SAM
sam build --use-container
sam deploy
```

### Issue: Timeout errors

**Solution:** Increase timeout in configuration files:

- `serverless.yml`: Change `timeout: 30` to `timeout: 60`
- `template.yaml`: Change `Timeout: 30` to `Timeout: 60`

### Issue: Permission denied errors

**Solution:** Check IAM permissions in deployment configuration and ensure your AWS credentials have sufficient permissions.

## Next Steps

1. **Set up CI/CD**: Automate deployments with GitHub Actions or AWS CodePipeline
2. **Configure monitoring**: Set up CloudWatch alarms for errors and latency
3. **Enable X-Ray**: Add distributed tracing for performance insights
4. **Set up custom domain**: Use Route 53 and API Gateway custom domains
5. **Configure WAF**: Add Web Application Firewall for security

## Full Documentation

For detailed information, see [DEPLOYMENT.md](./DEPLOYMENT.md)

## Support

- AWS Lambda Docs: https://docs.aws.amazon.com/lambda/
- Serverless Framework: https://www.serverless.com/framework/docs
- AWS SAM: https://docs.aws.amazon.com/serverless-application-model/
- FastAPI: https://fastapi.tiangolo.com/
