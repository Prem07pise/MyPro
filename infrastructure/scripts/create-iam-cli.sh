#!/bin/bash

# DevSprint AI Platform - IAM Roles Creation Script (AWS CLI)
# This script creates IAM roles and policies using AWS CLI commands directly

set -e

# Default values
ENVIRONMENT=${1:-dev}
REGION=${AWS_REGION:-us-east-1}
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

echo "=========================================="
echo "DevSprint AI - IAM Roles Creation (CLI)"
echo "=========================================="
echo "Environment: ${ENVIRONMENT}"
echo "Region: ${REGION}"
echo "Account ID: ${ACCOUNT_ID}"
echo "=========================================="

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo "Error: AWS CLI is not installed. Please install it first."
    exit 1
fi

# Check AWS credentials
echo "Checking AWS credentials..."
if ! aws sts get-caller-identity &> /dev/null; then
    echo "Error: AWS credentials not configured. Please run 'aws configure'."
    exit 1
fi

echo "AWS credentials verified."

# Create Lambda Execution Role
LAMBDA_ROLE_NAME="devsprint-lambda-execution-role-${ENVIRONMENT}"
echo ""
echo "Creating Lambda Execution Role: ${LAMBDA_ROLE_NAME}..."

# Create trust policy for Lambda
cat > /tmp/lambda-trust-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "lambda.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
EOF

# Create the role
aws iam create-role \
    --role-name "${LAMBDA_ROLE_NAME}" \
    --assume-role-policy-document file:///tmp/lambda-trust-policy.json \
    --description "Execution role for DevSprint Lambda functions with DynamoDB and S3 access" \
    --tags Key=Environment,Value="${ENVIRONMENT}" Key=Project,Value=DevSprint-AI Key=ManagedBy,Value=CLI \
    2>/dev/null || echo "Role ${LAMBDA_ROLE_NAME} already exists, updating..."

# Attach AWS managed policy for Lambda basic execution
aws iam attach-role-policy \
    --role-name "${LAMBDA_ROLE_NAME}" \
    --policy-arn "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"

# Create DynamoDB access policy
cat > /tmp/lambda-dynamodb-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowDynamoDBReadWrite",
      "Effect": "Allow",
      "Action": [
        "dynamodb:GetItem",
        "dynamodb:PutItem",
        "dynamodb:UpdateItem",
        "dynamodb:DeleteItem",
        "dynamodb:Query",
        "dynamodb:Scan",
        "dynamodb:BatchGetItem",
        "dynamodb:BatchWriteItem"
      ],
      "Resource": [
        "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/devsprint-users-${ENVIRONMENT}",
        "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/devsprint-users-${ENVIRONMENT}/index/*",
        "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/devsprint-projects-${ENVIRONMENT}",
        "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/devsprint-projects-${ENVIRONMENT}/index/*",
        "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/devsprint-diagrams-${ENVIRONMENT}",
        "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/devsprint-diagrams-${ENVIRONMENT}/index/*",
        "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/devsprint-debug-sessions-${ENVIRONMENT}",
        "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/devsprint-debug-sessions-${ENVIRONMENT}/index/*",
        "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/devsprint-rate-limits-${ENVIRONMENT}",
        "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/devsprint-rate-limits-${ENVIRONMENT}/index/*"
      ]
    }
  ]
}
EOF

# Create and attach DynamoDB policy
LAMBDA_DYNAMODB_POLICY_NAME="devsprint-lambda-dynamodb-${ENVIRONMENT}"
aws iam put-role-policy \
    --role-name "${LAMBDA_ROLE_NAME}" \
    --policy-name "${LAMBDA_DYNAMODB_POLICY_NAME}" \
    --policy-document file:///tmp/lambda-dynamodb-policy.json

# Create S3 access policy
cat > /tmp/lambda-s3-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowS3ReadWrite",
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject",
        "s3:GetObjectVersion",
        "s3:ListBucket",
        "s3:ListBucketVersions"
      ],
      "Resource": [
        "arn:aws:s3:::devsprint-storage-${ENVIRONMENT}-${ACCOUNT_ID}",
        "arn:aws:s3:::devsprint-storage-${ENVIRONMENT}-${ACCOUNT_ID}/*"
      ]
    }
  ]
}
EOF

# Create and attach S3 policy
LAMBDA_S3_POLICY_NAME="devsprint-lambda-s3-${ENVIRONMENT}"
aws iam put-role-policy \
    --role-name "${LAMBDA_ROLE_NAME}" \
    --policy-name "${LAMBDA_S3_POLICY_NAME}" \
    --policy-document file:///tmp/lambda-s3-policy.json

echo "✓ Lambda Execution Role created successfully"

# Create Bedrock Access Role
BEDROCK_ROLE_NAME="devsprint-bedrock-access-role-${ENVIRONMENT}"
echo ""
echo "Creating Bedrock Access Role: ${BEDROCK_ROLE_NAME}..."

# Create the role (using same trust policy)
aws iam create-role \
    --role-name "${BEDROCK_ROLE_NAME}" \
    --assume-role-policy-document file:///tmp/lambda-trust-policy.json \
    --description "Role for DevSprint Lambda functions to access Amazon Bedrock" \
    --tags Key=Environment,Value="${ENVIRONMENT}" Key=Project,Value=DevSprint-AI Key=ManagedBy,Value=CLI \
    2>/dev/null || echo "Role ${BEDROCK_ROLE_NAME} already exists, updating..."

# Attach AWS managed policy for Lambda basic execution
aws iam attach-role-policy \
    --role-name "${BEDROCK_ROLE_NAME}" \
    --policy-arn "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"

# Create Bedrock access policy
cat > /tmp/bedrock-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowBedrockInvoke",
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": [
        "arn:aws:bedrock:${REGION}::foundation-model/anthropic.claude-*"
      ]
    },
    {
      "Sid": "AllowBedrockListModels",
      "Effect": "Allow",
      "Action": [
        "bedrock:ListFoundationModels",
        "bedrock:GetFoundationModel"
      ],
      "Resource": "*"
    }
  ]
}
EOF

# Create and attach Bedrock policy
BEDROCK_POLICY_NAME="devsprint-bedrock-access-${ENVIRONMENT}"
aws iam put-role-policy \
    --role-name "${BEDROCK_ROLE_NAME}" \
    --policy-name "${BEDROCK_POLICY_NAME}" \
    --policy-document file:///tmp/bedrock-policy.json

# Create DynamoDB access policy for Bedrock role
cat > /tmp/bedrock-dynamodb-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowDynamoDBReadWrite",
      "Effect": "Allow",
      "Action": [
        "dynamodb:GetItem",
        "dynamodb:PutItem",
        "dynamodb:UpdateItem",
        "dynamodb:Query"
      ],
      "Resource": [
        "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/devsprint-diagrams-${ENVIRONMENT}",
        "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/devsprint-diagrams-${ENVIRONMENT}/index/*",
        "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/devsprint-debug-sessions-${ENVIRONMENT}",
        "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/devsprint-debug-sessions-${ENVIRONMENT}/index/*",
        "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/devsprint-projects-${ENVIRONMENT}",
        "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/devsprint-projects-${ENVIRONMENT}/index/*"
      ]
    }
  ]
}
EOF

# Create and attach DynamoDB policy for Bedrock role
BEDROCK_DYNAMODB_POLICY_NAME="devsprint-bedrock-dynamodb-${ENVIRONMENT}"
aws iam put-role-policy \
    --role-name "${BEDROCK_ROLE_NAME}" \
    --policy-name "${BEDROCK_DYNAMODB_POLICY_NAME}" \
    --policy-document file:///tmp/bedrock-dynamodb-policy.json

# Create S3 access policy for Bedrock role
cat > /tmp/bedrock-s3-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowS3ReadWrite",
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject"
      ],
      "Resource": [
        "arn:aws:s3:::devsprint-storage-${ENVIRONMENT}-${ACCOUNT_ID}/diagrams/*",
        "arn:aws:s3:::devsprint-storage-${ENVIRONMENT}-${ACCOUNT_ID}/exports/*"
      ]
    }
  ]
}
EOF

# Create and attach S3 policy for Bedrock role
BEDROCK_S3_POLICY_NAME="devsprint-bedrock-s3-${ENVIRONMENT}"
aws iam put-role-policy \
    --role-name "${BEDROCK_ROLE_NAME}" \
    --policy-name "${BEDROCK_S3_POLICY_NAME}" \
    --policy-document file:///tmp/bedrock-s3-policy.json

echo "✓ Bedrock Access Role created successfully"

# Clean up temporary files
rm -f /tmp/lambda-trust-policy.json
rm -f /tmp/lambda-dynamodb-policy.json
rm -f /tmp/lambda-s3-policy.json
rm -f /tmp/bedrock-policy.json
rm -f /tmp/bedrock-dynamodb-policy.json
rm -f /tmp/bedrock-s3-policy.json

# Get role ARNs
LAMBDA_ROLE_ARN=$(aws iam get-role --role-name "${LAMBDA_ROLE_NAME}" --query 'Role.Arn' --output text)
BEDROCK_ROLE_ARN=$(aws iam get-role --role-name "${BEDROCK_ROLE_NAME}" --query 'Role.Arn' --output text)

echo ""
echo "=========================================="
echo "IAM Roles created successfully!"
echo "=========================================="
echo ""
echo "IAM Roles Configuration:"
echo "----------------------------------------"
echo "Lambda Execution Role: ${LAMBDA_ROLE_NAME}"
echo "Lambda Execution Role ARN: ${LAMBDA_ROLE_ARN}"
echo ""
echo "Bedrock Access Role: ${BEDROCK_ROLE_NAME}"
echo "Bedrock Access Role ARN: ${BEDROCK_ROLE_ARN}"
echo "----------------------------------------"
echo ""
echo "Update your backend/.env file with:"
echo "LAMBDA_EXECUTION_ROLE_ARN=${LAMBDA_ROLE_ARN}"
echo "BEDROCK_ACCESS_ROLE_ARN=${BEDROCK_ROLE_ARN}"
echo "AWS_REGION=${REGION}"
echo ""
echo "IAM Roles created with least-privilege policies:"
echo ""
echo "Lambda Execution Role permissions:"
echo "  ✓ CloudWatch Logs (write logs)"
echo "  ✓ DynamoDB (read/write all tables)"
echo "  ✓ S3 (read/write storage bucket)"
echo "  ✓ S3 (generate presigned URLs)"
echo ""
echo "Bedrock Access Role permissions:"
echo "  ✓ CloudWatch Logs (write logs)"
echo "  ✓ Amazon Bedrock (invoke Claude models)"
echo "  ✓ DynamoDB (read/write diagrams, debug sessions, projects)"
echo "  ✓ S3 (read/write diagrams and exports)"
echo ""
