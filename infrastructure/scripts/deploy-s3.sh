#!/bin/bash

# DevSprint AI Platform - S3 Storage Deployment Script
# This script deploys the S3 storage bucket using CloudFormation

set -e

# Default values
ENVIRONMENT=${1:-dev}
REGION=${AWS_REGION:-us-east-1}
STACK_NAME="devsprint-s3-${ENVIRONMENT}"

echo "=========================================="
echo "DevSprint AI - S3 Storage Deployment"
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

# Get AWS Account ID
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
echo "AWS Account ID: ${ACCOUNT_ID}"

# Deploy CloudFormation stack
echo "Deploying CloudFormation stack..."
echo "This will create S3 bucket: devsprint-storage-${ENVIRONMENT}-${ACCOUNT_ID}"
echo "With folder structure:"
echo "  - diagrams/"
echo "  - exports/"
echo "  - backups/"
echo ""

aws cloudformation deploy \
    --template-file ../cloudformation/s3-storage.yaml \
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
    BUCKET_NAME=$(aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}" \
        --region "${REGION}" \
        --query 'Stacks[0].Outputs[?OutputKey==`StorageBucketName`].OutputValue' \
        --output text)
    
    BUCKET_ARN=$(aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}" \
        --region "${REGION}" \
        --query 'Stacks[0].Outputs[?OutputKey==`StorageBucketArn`].OutputValue' \
        --output text)
    
    echo ""
    echo "S3 Storage Configuration:"
    echo "----------------------------------------"
    echo "Bucket Name: ${BUCKET_NAME}"
    echo "Bucket ARN: ${BUCKET_ARN}"
    echo "Region: ${REGION}"
    echo "----------------------------------------"
    echo ""
    echo "Folder Structure:"
    echo "  ✓ diagrams/     - Architecture diagrams (JSON and PNG)"
    echo "  ✓ exports/      - Exported diagram files"
    echo "  ✓ backups/      - Database backups"
    echo ""
    echo "Update your backend/.env file with:"
    echo "S3_STORAGE_BUCKET=${BUCKET_NAME}"
    echo "AWS_REGION=${REGION}"
    echo ""
    echo "Bucket features enabled:"
    echo "  ✓ Versioning enabled for file recovery"
    echo "  ✓ Encryption at rest (AES256)"
    echo "  ✓ Public access blocked (security)"
    echo "  ✓ CORS configured for frontend access"
    echo "  ✓ Lifecycle policy: Archive old versions after 90 days"
    echo "  ✓ Lifecycle policy: Delete old versions after 365 days"
    echo "  ✓ Bucket policy configured for Lambda access"
    echo ""
else
    echo "=========================================="
    echo "Deployment failed!"
    echo "=========================================="
    exit 1
fi
