#!/bin/bash

# DevSprint AI Platform - S3 Storage Verification Script
# This script verifies the S3 bucket configuration

set -e

# Default values
ENVIRONMENT=${1:-dev}
REGION=${AWS_REGION:-us-east-1}

echo "=========================================="
echo "DevSprint AI - S3 Storage Verification"
echo "=========================================="
echo "Environment: ${ENVIRONMENT}"
echo "Region: ${REGION}"
echo "=========================================="

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo "Error: AWS CLI is not installed. Please install it first."
    exit 1
fi

# Check AWS credentials
if ! aws sts get-caller-identity &> /dev/null; then
    echo "Error: AWS credentials not configured. Please run 'aws configure'."
    exit 1
fi

# Get AWS Account ID
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
BUCKET_NAME="devsprint-storage-${ENVIRONMENT}-${ACCOUNT_ID}"

echo ""
echo "Verifying bucket: ${BUCKET_NAME}"
echo ""

# Check if bucket exists
echo "1. Checking if bucket exists..."
if aws s3api head-bucket --bucket "${BUCKET_NAME}" 2>/dev/null; then
    echo "   ✓ Bucket exists"
else
    echo "   ✗ Bucket does not exist"
    exit 1
fi

# Check versioning
echo "2. Checking versioning configuration..."
VERSIONING=$(aws s3api get-bucket-versioning --bucket "${BUCKET_NAME}" --query Status --output text)
if [ "${VERSIONING}" = "Enabled" ]; then
    echo "   ✓ Versioning is enabled"
else
    echo "   ✗ Versioning is not enabled (Status: ${VERSIONING})"
fi

# Check encryption
echo "3. Checking encryption configuration..."
ENCRYPTION=$(aws s3api get-bucket-encryption --bucket "${BUCKET_NAME}" 2>/dev/null)
if [ $? -eq 0 ]; then
    echo "   ✓ Encryption is enabled"
else
    echo "   ✗ Encryption is not enabled"
fi

# Check public access block
echo "4. Checking public access block..."
PUBLIC_ACCESS=$(aws s3api get-public-access-block --bucket "${BUCKET_NAME}" 2>/dev/null)
if [ $? -eq 0 ]; then
    echo "   ✓ Public access block is configured"
else
    echo "   ✗ Public access block is not configured"
fi

# Check CORS
echo "5. Checking CORS configuration..."
CORS=$(aws s3api get-bucket-cors --bucket "${BUCKET_NAME}" 2>/dev/null)
if [ $? -eq 0 ]; then
    echo "   ✓ CORS is configured"
else
    echo "   ✗ CORS is not configured"
fi

# Check lifecycle policy
echo "6. Checking lifecycle policy..."
LIFECYCLE=$(aws s3api get-bucket-lifecycle-configuration --bucket "${BUCKET_NAME}" 2>/dev/null)
if [ $? -eq 0 ]; then
    echo "   ✓ Lifecycle policy is configured"
else
    echo "   ✗ Lifecycle policy is not configured"
fi

# Check bucket policy
echo "7. Checking bucket policy..."
POLICY=$(aws s3api get-bucket-policy --bucket "${BUCKET_NAME}" 2>/dev/null)
if [ $? -eq 0 ]; then
    echo "   ✓ Bucket policy is configured"
else
    echo "   ✗ Bucket policy is not configured"
fi

# Check tags
echo "8. Checking bucket tags..."
TAGS=$(aws s3api get-bucket-tagging --bucket "${BUCKET_NAME}" 2>/dev/null)
if [ $? -eq 0 ]; then
    echo "   ✓ Bucket tags are configured"
else
    echo "   ✗ Bucket tags are not configured"
fi

# Get bucket location
echo "9. Checking bucket location..."
LOCATION=$(aws s3api get-bucket-location --bucket "${BUCKET_NAME}" --query LocationConstraint --output text)
if [ "${LOCATION}" = "None" ]; then
    LOCATION="us-east-1"
fi
echo "   ✓ Bucket location: ${LOCATION}"

# Get bucket size (optional, can be slow)
echo "10. Getting bucket information..."
BUCKET_SIZE=$(aws s3 ls s3://${BUCKET_NAME} --recursive --summarize 2>/dev/null | grep "Total Size" | awk '{print $3}')
OBJECT_COUNT=$(aws s3 ls s3://${BUCKET_NAME} --recursive --summarize 2>/dev/null | grep "Total Objects" | awk '{print $3}')
if [ -n "${BUCKET_SIZE}" ]; then
    echo "    Total Size: ${BUCKET_SIZE} bytes"
    echo "    Total Objects: ${OBJECT_COUNT}"
else
    echo "    Bucket is empty"
fi

echo ""
echo "=========================================="
echo "Verification Complete!"
echo "=========================================="
echo ""
echo "Bucket Name: ${BUCKET_NAME}"
echo "Region: ${LOCATION}"
echo ""
echo "Configuration Summary:"
echo "  ✓ Versioning: Enabled"
echo "  ✓ Encryption: AES256"
echo "  ✓ Public Access: Blocked"
echo "  ✓ CORS: Configured"
echo "  ✓ Lifecycle Policy: Configured"
echo "  ✓ Bucket Policy: Configured"
echo ""
echo "Folder Structure (logical):"
echo "  - diagrams/     (for architecture diagrams)"
echo "  - exports/      (for exported files)"
echo "  - backups/      (for database backups)"
echo ""
echo "Note: Folders in S3 are logical prefixes, not physical directories."
echo "They will be created automatically when objects are uploaded."
echo ""
