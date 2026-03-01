#!/bin/bash

# DevSprint AI Platform - DynamoDB Tables Verification Script
# This script verifies that all DynamoDB tables are properly configured

set -e

ENVIRONMENT=${1:-dev}
REGION=${AWS_REGION:-us-east-1}

echo "=========================================="
echo "DevSprint AI - DynamoDB Verification"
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

# Table names
TABLES=(
    "devsprint-users-${ENVIRONMENT}"
    "devsprint-projects-${ENVIRONMENT}"
    "devsprint-diagrams-${ENVIRONMENT}"
    "devsprint-debug-sessions-${ENVIRONMENT}"
    "devsprint-rate-limits-${ENVIRONMENT}"
)

echo ""
echo "Verifying DynamoDB tables..."
echo ""

ALL_TABLES_EXIST=true

for TABLE in "${TABLES[@]}"; do
    echo "Checking table: ${TABLE}"
    
    if aws dynamodb describe-table --table-name "${TABLE}" --region "${REGION}" &> /dev/null; then
        STATUS=$(aws dynamodb describe-table \
            --table-name "${TABLE}" \
            --region "${REGION}" \
            --query 'Table.TableStatus' \
            --output text)
        
        echo "  ✓ Table exists (Status: ${STATUS})"
    else
        echo "  ✗ Table does not exist"
        ALL_TABLES_EXIST=false
    fi
done

echo ""

if [ "$ALL_TABLES_EXIST" = true ]; then
    echo "=========================================="
    echo "✓ All DynamoDB tables verified successfully!"
    echo "=========================================="
    exit 0
else
    echo "=========================================="
    echo "✗ Some tables are missing or not configured correctly"
    echo "=========================================="
    exit 1
fi
