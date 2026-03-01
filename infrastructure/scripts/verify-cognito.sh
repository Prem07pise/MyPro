#!/bin/bash

# DevSprint AI Platform - Cognito Verification Script
# Verifies that Cognito User Pool is properly configured

set -e

ENVIRONMENT=${1:-dev}
REGION=${AWS_REGION:-us-east-1}

echo "=========================================="
echo "DevSprint AI - Cognito Verification"
echo "=========================================="
echo "Environment: ${ENVIRONMENT}"
echo "Region: ${REGION}"
echo "=========================================="
echo ""

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI is not installed"
    exit 1
fi
echo "✅ AWS CLI is installed"

# Check AWS credentials
if ! aws sts get-caller-identity &> /dev/null; then
    echo "❌ AWS credentials not configured"
    exit 1
fi
echo "✅ AWS credentials configured"

# Get User Pool ID from CloudFormation or environment
if [ -n "${COGNITO_USER_POOL_ID}" ]; then
    USER_POOL_ID="${COGNITO_USER_POOL_ID}"
    echo "✅ Using User Pool ID from environment: ${USER_POOL_ID}"
else
    STACK_NAME="devsprint-cognito-${ENVIRONMENT}"
    USER_POOL_ID=$(aws cloudformation describe-stacks \
        --stack-name "${STACK_NAME}" \
        --region "${REGION}" \
        --query 'Stacks[0].Outputs[?OutputKey==`UserPoolId`].OutputValue' \
        --output text 2>/dev/null || echo "")
    
    if [ -z "${USER_POOL_ID}" ] || [ "${USER_POOL_ID}" == "None" ]; then
        echo "❌ Could not find User Pool ID"
        echo "   Set COGNITO_USER_POOL_ID environment variable or deploy stack first"
        exit 1
    fi
    echo "✅ Found User Pool ID from CloudFormation: ${USER_POOL_ID}"
fi

# Verify User Pool exists and get details
echo ""
echo "Checking User Pool configuration..."
USER_POOL_INFO=$(aws cognito-idp describe-user-pool \
    --user-pool-id "${USER_POOL_ID}" \
    --region "${REGION}" \
    --output json 2>/dev/null || echo "")

if [ -z "${USER_POOL_INFO}" ]; then
    echo "❌ User Pool not found or not accessible"
    exit 1
fi

echo "✅ User Pool exists and is accessible"

# Extract and verify configuration
POOL_NAME=$(echo "${USER_POOL_INFO}" | jq -r '.UserPool.Name')
USERNAME_ATTRS=$(echo "${USER_POOL_INFO}" | jq -r '.UserPool.UsernameAttributes[]' 2>/dev/null || echo "")
AUTO_VERIFIED=$(echo "${USER_POOL_INFO}" | jq -r '.UserPool.AutoVerifiedAttributes[]' 2>/dev/null || echo "")
MIN_LENGTH=$(echo "${USER_POOL_INFO}" | jq -r '.UserPool.Policies.PasswordPolicy.MinimumLength')

echo ""
echo "Configuration Details:"
echo "----------------------------------------"
echo "Pool Name: ${POOL_NAME}"

# Check email as username
if echo "${USERNAME_ATTRS}" | grep -q "email"; then
    echo "✅ Email as username: Enabled"
else
    echo "⚠️  Email as username: Not configured"
fi

# Check auto-verified attributes
if echo "${AUTO_VERIFIED}" | grep -q "email"; then
    echo "✅ Email verification: Enabled"
else
    echo "⚠️  Email verification: Not enabled"
fi

# Check password policy
if [ "${MIN_LENGTH}" -ge 8 ]; then
    echo "✅ Password minimum length: ${MIN_LENGTH} characters"
else
    echo "⚠️  Password minimum length: ${MIN_LENGTH} (should be 8+)"
fi

# List app clients
echo ""
echo "Checking App Clients..."
CLIENTS=$(aws cognito-idp list-user-pool-clients \
    --user-pool-id "${USER_POOL_ID}" \
    --region "${REGION}" \
    --output json)

CLIENT_COUNT=$(echo "${CLIENTS}" | jq '.UserPoolClients | length')

if [ "${CLIENT_COUNT}" -gt 0 ]; then
    echo "✅ Found ${CLIENT_COUNT} app client(s)"
    echo "${CLIENTS}" | jq -r '.UserPoolClients[] | "   - \(.ClientName) (ID: \(.ClientId))"'
else
    echo "⚠️  No app clients found"
fi

# Get first client details
if [ "${CLIENT_COUNT}" -gt 0 ]; then
    CLIENT_ID=$(echo "${CLIENTS}" | jq -r '.UserPoolClients[0].ClientId')
    CLIENT_DETAILS=$(aws cognito-idp describe-user-pool-client \
        --user-pool-id "${USER_POOL_ID}" \
        --client-id "${CLIENT_ID}" \
        --region "${REGION}" \
        --output json)
    
    AUTH_FLOWS=$(echo "${CLIENT_DETAILS}" | jq -r '.UserPoolClient.ExplicitAuthFlows[]' 2>/dev/null || echo "")
    
    echo ""
    echo "App Client Configuration:"
    if echo "${AUTH_FLOWS}" | grep -q "ALLOW_USER_PASSWORD_AUTH"; then
        echo "✅ User password authentication: Enabled"
    else
        echo "⚠️  User password authentication: Not enabled"
    fi
    
    if echo "${AUTH_FLOWS}" | grep -q "ALLOW_REFRESH_TOKEN_AUTH"; then
        echo "✅ Refresh token authentication: Enabled"
    else
        echo "⚠️  Refresh token authentication: Not enabled"
    fi
fi

echo ""
echo "=========================================="
echo "Verification Summary"
echo "=========================================="
echo "User Pool ID: ${USER_POOL_ID}"
echo "Region: ${REGION}"
echo ""
echo "Add to backend/.env:"
echo "COGNITO_USER_POOL_ID=${USER_POOL_ID}"
echo "COGNITO_CLIENT_ID=${CLIENT_ID}"
echo "AWS_REGION=${REGION}"
echo "=========================================="
