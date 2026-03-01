#!/bin/bash

# DevSprint AI Platform - IAM Roles Deployment Script
# This script deploys the IAM roles and policies using CloudFormation

set -e

# Default values
ENVIRONMENT=${1:-dev}
REGION=${AWS_REGION:-us-east-1}
STACK_NAME="devsprint-iam-${ENVIRONMENT}"

echo "=========================================="
echo "DevSprint AI - IAM Roles Deployment"
echo "=========================================="
echo "Environment: ${ENVIRONMENT}"
echo "Region: ${REGION}"
echo "Stack Name: ${STACK_NAME}"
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

# Deploy CloudFormation stack
echo "Deploying CloudFormation stack..."
echo "This will create 2 IAM roles:"
echo "  - devsprint-lambda-execution-role-${ENVIRONMENT}"
echo "  - devsprint-bedrock-access-role-${ENVIRONMENT}"
echo ""

aws cloudformation deploy \
    --template-file ../cloudformation/iam-roles.yaml \
    --stack-name "${STACK_NAME}" \
    --parameter-overrides Environment="${ENVIRONMENT}" \
    --region "${REGION}" \
    --capabilities CAPABILITY_NAMED_IAM \
    --no-fail-on-empty-changeset

# Check deployment status
if [ $? -eq 0 ]; then
    echo "=========================================="
    echo "Deployment successful!"
    echo "=========================================="
    
    # Get stack outputs
    echo "Retrieving stack outputs..."
    LAMBDA_ROLE_ARN=$(aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}" \
        --region "${REGION}" \
        --query 'Stacks[0].Outputs[?OutputKey==`LambdaExecutionRoleArn`].OutputValue' \
        --output text)
    
    BEDROCK_ROLE_ARN=$(aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}" \
        --region "${REGION}" \
        --query 'Stacks[0].Outputs[?OutputKey==`BedrockAccessRoleArn`].OutputValue' \
        --output text)
    
    LAMBDA_ROLE_NAME=$(aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}" \
        --region "${REGION}" \
        --query 'Stacks[0].Outputs[?OutputKey==`LambdaExecutionRoleName`].OutputValue' \
        --output text)
    
    BEDROCK_ROLE_NAME=$(aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}" \
        --region "${REGION}" \
        --query 'Stacks[0].Outputs[?OutputKey==`BedrockAccessRoleName`].OutputValue' \
        --output text)
    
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
else
    echo "=========================================="
    echo "Deployment failed!"
    echo "=========================================="
    exit 1
fi
