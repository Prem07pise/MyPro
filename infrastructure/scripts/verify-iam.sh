#!/bin/bash

# DevSprint AI Platform - IAM Roles Verification Script
# This script verifies that IAM roles are properly configured

set -e

# Default values
ENVIRONMENT=${1:-dev}
REGION=${AWS_REGION:-us-east-1}
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

echo "=========================================="
echo "DevSprint AI - IAM Roles Verification"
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
echo ""

# Verify Lambda Execution Role
LAMBDA_ROLE_NAME="devsprint-lambda-execution-role-${ENVIRONMENT}"
echo "Verifying Lambda Execution Role: ${LAMBDA_ROLE_NAME}..."

if aws iam get-role --role-name "${LAMBDA_ROLE_NAME}" &> /dev/null; then
    echo "✓ Lambda Execution Role exists"
    
    # Get role ARN
    LAMBDA_ROLE_ARN=$(aws iam get-role --role-name "${LAMBDA_ROLE_NAME}" --query 'Role.Arn' --output text)
    echo "  ARN: ${LAMBDA_ROLE_ARN}"
    
    # Check attached managed policies
    echo "  Checking managed policies..."
    MANAGED_POLICIES=$(aws iam list-attached-role-policies --role-name "${LAMBDA_ROLE_NAME}" --query 'AttachedPolicies[*].PolicyName' --output text)
    if echo "${MANAGED_POLICIES}" | grep -q "AWSLambdaBasicExecutionRole"; then
        echo "  ✓ AWSLambdaBasicExecutionRole attached"
    else
        echo "  ✗ AWSLambdaBasicExecutionRole NOT attached"
    fi
    
    # Check inline policies
    echo "  Checking inline policies..."
    INLINE_POLICIES=$(aws iam list-role-policies --role-name "${LAMBDA_ROLE_NAME}" --query 'PolicyNames' --output text)
    if [ -n "${INLINE_POLICIES}" ]; then
        echo "  ✓ Inline policies found: ${INLINE_POLICIES}"
    else
        echo "  ✗ No inline policies found"
    fi
else
    echo "✗ Lambda Execution Role NOT found"
    LAMBDA_ROLE_ARN=""
fi

echo ""

# Verify Bedrock Access Role
BEDROCK_ROLE_NAME="devsprint-bedrock-access-role-${ENVIRONMENT}"
echo "Verifying Bedrock Access Role: ${BEDROCK_ROLE_NAME}..."

if aws iam get-role --role-name "${BEDROCK_ROLE_NAME}" &> /dev/null; then
    echo "✓ Bedrock Access Role exists"
    
    # Get role ARN
    BEDROCK_ROLE_ARN=$(aws iam get-role --role-name "${BEDROCK_ROLE_NAME}" --query 'Role.Arn' --output text)
    echo "  ARN: ${BEDROCK_ROLE_ARN}"
    
    # Check attached managed policies
    echo "  Checking managed policies..."
    MANAGED_POLICIES=$(aws iam list-attached-role-policies --role-name "${BEDROCK_ROLE_NAME}" --query 'AttachedPolicies[*].PolicyName' --output text)
    if echo "${MANAGED_POLICIES}" | grep -q "AWSLambdaBasicExecutionRole"; then
        echo "  ✓ AWSLambdaBasicExecutionRole attached"
    else
        echo "  ✗ AWSLambdaBasicExecutionRole NOT attached"
    fi
    
    # Check inline policies
    echo "  Checking inline policies..."
    INLINE_POLICIES=$(aws iam list-role-policies --role-name "${BEDROCK_ROLE_NAME}" --query 'PolicyNames' --output text)
    if [ -n "${INLINE_POLICIES}" ]; then
        echo "  ✓ Inline policies found: ${INLINE_POLICIES}"
    else
        echo "  ✗ No inline policies found"
    fi
else
    echo "✗ Bedrock Access Role NOT found"
    BEDROCK_ROLE_ARN=""
fi

echo ""
echo "=========================================="
echo "Verification Summary"
echo "=========================================="

if [ -n "${LAMBDA_ROLE_ARN}" ] && [ -n "${BEDROCK_ROLE_ARN}" ]; then
    echo "✓ All IAM roles are properly configured"
    echo ""
    echo "Environment Variables for backend/.env:"
    echo "----------------------------------------"
    echo "LAMBDA_EXECUTION_ROLE_ARN=${LAMBDA_ROLE_ARN}"
    echo "BEDROCK_ACCESS_ROLE_ARN=${BEDROCK_ROLE_ARN}"
    echo "AWS_REGION=${REGION}"
    echo ""
else
    echo "✗ Some IAM roles are missing or misconfigured"
    echo ""
    echo "Please run one of the following to create the roles:"
    echo "  ./deploy-iam.sh ${ENVIRONMENT}"
    echo "  ./create-iam-cli.sh ${ENVIRONMENT}"
    echo ""
    exit 1
fi
