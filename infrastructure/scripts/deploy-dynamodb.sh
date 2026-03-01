#!/bin/bash

# DevSprint AI Platform - DynamoDB Tables Deployment Script
# This script deploys the DynamoDB tables using CloudFormation

set -e

# Default values
ENVIRONMENT=${1:-dev}
REGION=${AWS_REGION:-us-east-1}
STACK_NAME="devsprint-dynamodb-${ENVIRONMENT}"

echo "=========================================="
echo "DevSprint AI - DynamoDB Deployment"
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
echo "This will create 5 DynamoDB tables:"
echo "  - devsprint-users-${ENVIRONMENT}"
echo "  - devsprint-projects-${ENVIRONMENT}"
echo "  - devsprint-diagrams-${ENVIRONMENT}"
echo "  - devsprint-debug-sessions-${ENVIRONMENT}"
echo "  - devsprint-rate-limits-${ENVIRONMENT}"
echo ""

aws cloudformation deploy \
    --template-file ../cloudformation/dynamodb-tables.yaml \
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
    USERS_TABLE=$(aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}" \
        --region "${REGION}" \
        --query 'Stacks[0].Outputs[?OutputKey==`UsersTableName`].OutputValue' \
        --output text)
    
    PROJECTS_TABLE=$(aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}" \
        --region "${REGION}" \
        --query 'Stacks[0].Outputs[?OutputKey==`ProjectsTableName`].OutputValue' \
        --output text)
    
    DIAGRAMS_TABLE=$(aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}" \
        --region "${REGION}" \
        --query 'Stacks[0].Outputs[?OutputKey==`DiagramsTableName`].OutputValue' \
        --output text)
    
    DEBUG_SESSIONS_TABLE=$(aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}" \
        --region "${REGION}" \
        --query 'Stacks[0].Outputs[?OutputKey==`DebugSessionsTableName`].OutputValue' \
        --output text)
    
    RATE_LIMITS_TABLE=$(aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}" \
        --region "${REGION}" \
        --query 'Stacks[0].Outputs[?OutputKey==`RateLimitsTableName`].OutputValue' \
        --output text)
    
    echo ""
    echo "DynamoDB Configuration:"
    echo "----------------------------------------"
    echo "Users Table: ${USERS_TABLE}"
    echo "Projects Table: ${PROJECTS_TABLE}"
    echo "Diagrams Table: ${DIAGRAMS_TABLE}"
    echo "Debug Sessions Table: ${DEBUG_SESSIONS_TABLE}"
    echo "Rate Limits Table: ${RATE_LIMITS_TABLE}"
    echo "Region: ${REGION}"
    echo "----------------------------------------"
    echo ""
    echo "Update your backend/.env file with:"
    echo "DYNAMODB_USERS_TABLE=${USERS_TABLE}"
    echo "DYNAMODB_PROJECTS_TABLE=${PROJECTS_TABLE}"
    echo "DYNAMODB_DIAGRAMS_TABLE=${DIAGRAMS_TABLE}"
    echo "DYNAMODB_DEBUG_SESSIONS_TABLE=${DEBUG_SESSIONS_TABLE}"
    echo "DYNAMODB_RATE_LIMITS_TABLE=${RATE_LIMITS_TABLE}"
    echo "AWS_REGION=${REGION}"
    echo ""
    echo "All tables have been created with:"
    echo "  ✓ On-demand billing (automatic scaling)"
    echo "  ✓ Point-in-time recovery (35-day retention)"
    echo "  ✓ Encryption at rest"
    echo "  ✓ Global Secondary Indexes for efficient queries"
    echo "  ✓ TTL enabled on rate-limits table"
    echo ""
else
    echo "=========================================="
    echo "Deployment failed!"
    echo "=========================================="
    exit 1
fi
