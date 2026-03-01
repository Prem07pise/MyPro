#!/bin/bash

# DevSprint AI Platform - Cognito User Pool Deployment Script
# This script deploys the Cognito User Pool using CloudFormation

set -e

# Default values
ENVIRONMENT=${1:-dev}
REGION=${AWS_REGION:-us-east-1}
STACK_NAME="devsprint-cognito-${ENVIRONMENT}"

echo "=========================================="
echo "DevSprint AI - Cognito Deployment"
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
aws cloudformation deploy \
    --template-file ../cloudformation/cognito-user-pool.yaml \
    --stack-name "${STACK_NAME}" \
    --parameter-overrides Environment="${ENVIRONMENT}" \
    --region "${REGION}" \
    --capabilities CAPABILITY_IAM \
    --no-fail-on-empty-changeset

# Check deployment status
if [ $? -eq 0 ]; then
    echo "=========================================="
    echo "Deployment successful!"
    echo "=========================================="
    
    # Get stack outputs
    echo "Retrieving stack outputs..."
    USER_POOL_ID=$(aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}" \
        --region "${REGION}" \
        --query 'Stacks[0].Outputs[?OutputKey==`UserPoolId`].OutputValue' \
        --output text)
    
    CLIENT_ID=$(aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}" \
        --region "${REGION}" \
        --query 'Stacks[0].Outputs[?OutputKey==`UserPoolClientId`].OutputValue' \
        --output text)
    
    echo ""
    echo "Cognito Configuration:"
    echo "----------------------------------------"
    echo "User Pool ID: ${USER_POOL_ID}"
    echo "Client ID: ${CLIENT_ID}"
    echo "Region: ${REGION}"
    echo "----------------------------------------"
    echo ""
    echo "Update your backend/.env file with:"
    echo "COGNITO_USER_POOL_ID=${USER_POOL_ID}"
    echo "COGNITO_CLIENT_ID=${CLIENT_ID}"
    echo "AWS_REGION=${REGION}"
    echo ""
else
    echo "=========================================="
    echo "Deployment failed!"
    echo "=========================================="
    exit 1
fi
