#!/bin/bash

# DevSprint AI Platform - Cognito User Pool Creation via AWS CLI
# Alternative to CloudFormation for direct resource creation

set -e

# Default values
ENVIRONMENT=${1:-dev}
REGION=${AWS_REGION:-us-east-1}
USER_POOL_NAME="devsprint-user-pool-${ENVIRONMENT}"
CLIENT_NAME="devsprint-app-client-${ENVIRONMENT}"

echo "=========================================="
echo "DevSprint AI - Cognito Creation (CLI)"
echo "=========================================="
echo "Environment: ${ENVIRONMENT}"
echo "Region: ${REGION}"
echo "User Pool Name: ${USER_POOL_NAME}"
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

# Create User Pool
echo "Creating Cognito User Pool..."
USER_POOL_OUTPUT=$(aws cognito-idp create-user-pool \
    --pool-name "${USER_POOL_NAME}" \
    --username-attributes email \
    --auto-verified-attributes email \
    --policies "PasswordPolicy={MinimumLength=8,RequireUppercase=true,RequireLowercase=true,RequireNumbers=true,RequireSymbols=true,TemporaryPasswordValidityDays=7}" \
    --email-configuration EmailSendingAccount=COGNITO_DEFAULT \
    --email-verification-message "Your DevSprint AI verification code is {####}" \
    --email-verification-subject "Verify your DevSprint AI account" \
    --mfa-configuration OFF \
    --user-pool-tags "Environment=${ENVIRONMENT},Project=DevSprint-AI,ManagedBy=CLI" \
    --region "${REGION}" \
    --output json)

USER_POOL_ID=$(echo "${USER_POOL_OUTPUT}" | jq -r '.UserPool.Id')

if [ -z "${USER_POOL_ID}" ] || [ "${USER_POOL_ID}" == "null" ]; then
    echo "Error: Failed to create User Pool"
    exit 1
fi

echo "User Pool created successfully: ${USER_POOL_ID}"

# Create App Client
echo "Creating App Client..."
CLIENT_OUTPUT=$(aws cognito-idp create-user-pool-client \
    --user-pool-id "${USER_POOL_ID}" \
    --client-name "${CLIENT_NAME}" \
    --explicit-auth-flows ALLOW_USER_PASSWORD_AUTH ALLOW_REFRESH_TOKEN_AUTH ALLOW_USER_SRP_AUTH \
    --access-token-validity 60 \
    --id-token-validity 60 \
    --refresh-token-validity 30 \
    --token-validity-units "AccessToken=minutes,IdToken=minutes,RefreshToken=days" \
    --prevent-user-existence-errors ENABLED \
    --read-attributes email email_verified \
    --write-attributes email \
    --enable-token-revocation \
    --region "${REGION}" \
    --output json)

CLIENT_ID=$(echo "${CLIENT_OUTPUT}" | jq -r '.UserPoolClient.ClientId')

if [ -z "${CLIENT_ID}" ] || [ "${CLIENT_ID}" == "null" ]; then
    echo "Error: Failed to create App Client"
    exit 1
fi

echo "App Client created successfully: ${CLIENT_ID}"

# Save configuration to file
CONFIG_FILE="cognito-config-${ENVIRONMENT}.txt"
cat > "${CONFIG_FILE}" << EOF
DevSprint AI - Cognito Configuration
Environment: ${ENVIRONMENT}
Region: ${REGION}
Created: $(date)

User Pool ID: ${USER_POOL_ID}
Client ID: ${CLIENT_ID}

Add these to your backend/.env file:
COGNITO_USER_POOL_ID=${USER_POOL_ID}
COGNITO_CLIENT_ID=${CLIENT_ID}
AWS_REGION=${REGION}
EOF

echo "=========================================="
echo "Creation successful!"
echo "=========================================="
echo ""
echo "Cognito Configuration:"
echo "----------------------------------------"
echo "User Pool ID: ${USER_POOL_ID}"
echo "Client ID: ${CLIENT_ID}"
echo "Region: ${REGION}"
echo "----------------------------------------"
echo ""
echo "Configuration saved to: ${CONFIG_FILE}"
echo ""
echo "Update your backend/.env file with:"
echo "COGNITO_USER_POOL_ID=${USER_POOL_ID}"
echo "COGNITO_CLIENT_ID=${CLIENT_ID}"
echo "AWS_REGION=${REGION}"
echo ""
