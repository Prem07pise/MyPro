#!/bin/bash

# DevSprint AI Platform - DynamoDB Tables Creation Script (Direct CLI)
# This script creates DynamoDB tables directly using AWS CLI

set -e

ENVIRONMENT=${1:-dev}
REGION=${AWS_REGION:-us-east-1}

echo "=========================================="
echo "DevSprint AI - DynamoDB Creation (CLI)"
echo "=========================================="
echo "Environment: ${ENVIRONMENT}"
echo "Region: ${REGION}"
echo "=========================================="

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo "Error: AWS CLI is not installed."
    exit 1
fi

# Check AWS credentials
if ! aws sts get-caller-identity &> /dev/null; then
    echo "Error: AWS credentials not configured."
    exit 1
fi

echo ""
echo "Creating DynamoDB tables..."
echo ""

# Function to create table if it doesn't exist
create_table_if_not_exists() {
    local TABLE_NAME=$1
    
    if aws dynamodb describe-table --table-name "${TABLE_NAME}" --region "${REGION}" &> /dev/null; then
        echo "  ⚠ Table ${TABLE_NAME} already exists, skipping..."
        return 0
    fi
    
    echo "  Creating table: ${TABLE_NAME}"
    return 1
}

# Create Users Table
USERS_TABLE="devsprint-users-${ENVIRONMENT}"
if ! create_table_if_not_exists "${USERS_TABLE}"; then
    aws dynamodb create-table \
        --table-name "${USERS_TABLE}" \
        --attribute-definitions \
            AttributeName=userId,AttributeType=S \
            AttributeName=email,AttributeType=S \
        --key-schema \
            AttributeName=userId,KeyType=HASH \
        --billing-mode PAY_PER_REQUEST \
        --global-secondary-indexes \
            "IndexName=email-index,KeySchema=[{AttributeName=email,KeyType=HASH}],Projection={ProjectionType=ALL}" \
        --sse-specification Enabled=true \
        --region "${REGION}" \
        --tags Key=Environment,Value="${ENVIRONMENT}" Key=Project,Value=DevSprint-AI
    
    echo "  ✓ Users table created"
fi

# Create Projects Table
PROJECTS_TABLE="devsprint-projects-${ENVIRONMENT}"
if ! create_table_if_not_exists "${PROJECTS_TABLE}"; then
    aws dynamodb create-table \
        --table-name "${PROJECTS_TABLE}" \
        --attribute-definitions \
            AttributeName=projectId,AttributeType=S \
            AttributeName=ownerId,AttributeType=S \
            AttributeName=createdAt,AttributeType=S \
            AttributeName=deletedAt,AttributeType=S \
        --key-schema \
            AttributeName=projectId,KeyType=HASH \
            AttributeName=ownerId,KeyType=RANGE \
        --billing-mode PAY_PER_REQUEST \
        --global-secondary-indexes \
            "IndexName=owner-index,KeySchema=[{AttributeName=ownerId,KeyType=HASH},{AttributeName=createdAt,KeyType=RANGE}],Projection={ProjectionType=ALL}" \
            "IndexName=deleted-index,KeySchema=[{AttributeName=ownerId,KeyType=HASH},{AttributeName=deletedAt,KeyType=RANGE}],Projection={ProjectionType=ALL}" \
        --sse-specification Enabled=true \
        --region "${REGION}" \
        --tags Key=Environment,Value="${ENVIRONMENT}" Key=Project,Value=DevSprint-AI
    
    echo "  ✓ Projects table created"
fi

# Create Diagrams Table
DIAGRAMS_TABLE="devsprint-diagrams-${ENVIRONMENT}"
if ! create_table_if_not_exists "${DIAGRAMS_TABLE}"; then
    aws dynamodb create-table \
        --table-name "${DIAGRAMS_TABLE}" \
        --attribute-definitions \
            AttributeName=diagramId,AttributeType=S \
            AttributeName=projectId,AttributeType=S \
            AttributeName=createdAt,AttributeType=S \
        --key-schema \
            AttributeName=diagramId,KeyType=HASH \
            AttributeName=projectId,KeyType=RANGE \
        --billing-mode PAY_PER_REQUEST \
        --global-secondary-indexes \
            "IndexName=project-index,KeySchema=[{AttributeName=projectId,KeyType=HASH},{AttributeName=createdAt,KeyType=RANGE}],Projection={ProjectionType=ALL}" \
        --sse-specification Enabled=true \
        --region "${REGION}" \
        --tags Key=Environment,Value="${ENVIRONMENT}" Key=Project,Value=DevSprint-AI
    
    echo "  ✓ Diagrams table created"
fi

# Create Debug Sessions Table
DEBUG_SESSIONS_TABLE="devsprint-debug-sessions-${ENVIRONMENT}"
if ! create_table_if_not_exists "${DEBUG_SESSIONS_TABLE}"; then
    aws dynamodb create-table \
        --table-name "${DEBUG_SESSIONS_TABLE}" \
        --attribute-definitions \
            AttributeName=sessionId,AttributeType=S \
            AttributeName=projectId,AttributeType=S \
            AttributeName=userId,AttributeType=S \
            AttributeName=createdAt,AttributeType=S \
        --key-schema \
            AttributeName=sessionId,KeyType=HASH \
            AttributeName=projectId,KeyType=RANGE \
        --billing-mode PAY_PER_REQUEST \
        --global-secondary-indexes \
            "IndexName=project-index,KeySchema=[{AttributeName=projectId,KeyType=HASH},{AttributeName=createdAt,KeyType=RANGE}],Projection={ProjectionType=ALL}" \
            "IndexName=user-index,KeySchema=[{AttributeName=userId,KeyType=HASH},{AttributeName=createdAt,KeyType=RANGE}],Projection={ProjectionType=ALL}" \
        --sse-specification Enabled=true \
        --region "${REGION}" \
        --tags Key=Environment,Value="${ENVIRONMENT}" Key=Project,Value=DevSprint-AI
    
    echo "  ✓ Debug Sessions table created"
fi

# Create Rate Limits Table
RATE_LIMITS_TABLE="devsprint-rate-limits-${ENVIRONMENT}"
if ! create_table_if_not_exists "${RATE_LIMITS_TABLE}"; then
    aws dynamodb create-table \
        --table-name "${RATE_LIMITS_TABLE}" \
        --attribute-definitions \
            AttributeName=userId,AttributeType=S \
            AttributeName=endpoint,AttributeType=S \
        --key-schema \
            AttributeName=userId,KeyType=HASH \
            AttributeName=endpoint,KeyType=RANGE \
        --billing-mode PAY_PER_REQUEST \
        --sse-specification Enabled=true \
        --region "${REGION}" \
        --tags Key=Environment,Value="${ENVIRONMENT}" Key=Project,Value=DevSprint-AI
    
    echo "  ✓ Rate Limits table created"
    
    # Enable TTL on rate limits table
    echo "  Enabling TTL on Rate Limits table..."
    aws dynamodb update-time-to-live \
        --table-name "${RATE_LIMITS_TABLE}" \
        --time-to-live-specification "Enabled=true,AttributeName=ttl" \
        --region "${REGION}"
    echo "  ✓ TTL enabled"
fi

echo ""
echo "=========================================="
echo "✓ All DynamoDB tables created successfully!"
echo "=========================================="
echo ""
echo "Table names:"
echo "  - ${USERS_TABLE}"
echo "  - ${PROJECTS_TABLE}"
echo "  - ${DIAGRAMS_TABLE}"
echo "  - ${DEBUG_SESSIONS_TABLE}"
echo "  - ${RATE_LIMITS_TABLE}"
echo ""
