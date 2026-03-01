#!/bin/bash

# DevSprint AI Platform - S3 Storage Creation Script (Direct CLI)
# This script creates the S3 storage bucket using AWS CLI directly (without CloudFormation)

set -e

# Default values
ENVIRONMENT=${1:-dev}
REGION=${AWS_REGION:-us-east-1}

echo "=========================================="
echo "DevSprint AI - S3 Storage Creation (CLI)"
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
echo "Checking AWS credentials..."
if ! aws sts get-caller-identity &> /dev/null; then
    echo "Error: AWS credentials not configured. Please run 'aws configure'."
    exit 1
fi

echo "AWS credentials verified."

# Get AWS Account ID
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
echo "AWS Account ID: ${ACCOUNT_ID}"

# Bucket name
BUCKET_NAME="devsprint-storage-${ENVIRONMENT}-${ACCOUNT_ID}"

echo ""
echo "Creating S3 bucket: ${BUCKET_NAME}"
echo ""

# Create bucket
echo "Step 1: Creating S3 bucket..."
if aws s3api head-bucket --bucket "${BUCKET_NAME}" 2>/dev/null; then
    echo "Bucket ${BUCKET_NAME} already exists. Skipping creation."
else
    if [ "${REGION}" = "us-east-1" ]; then
        aws s3api create-bucket \
            --bucket "${BUCKET_NAME}" \
            --region "${REGION}"
    else
        aws s3api create-bucket \
            --bucket "${BUCKET_NAME}" \
            --region "${REGION}" \
            --create-bucket-configuration LocationConstraint="${REGION}"
    fi
    echo "✓ Bucket created successfully"
fi

# Enable versioning
echo "Step 2: Enabling versioning..."
aws s3api put-bucket-versioning \
    --bucket "${BUCKET_NAME}" \
    --versioning-configuration Status=Enabled
echo "✓ Versioning enabled"

# Enable encryption
echo "Step 3: Enabling encryption..."
aws s3api put-bucket-encryption \
    --bucket "${BUCKET_NAME}" \
    --server-side-encryption-configuration '{
        "Rules": [{
            "ApplyServerSideEncryptionByDefault": {
                "SSEAlgorithm": "AES256"
            },
            "BucketKeyEnabled": true
        }]
    }'
echo "✓ Encryption enabled"

# Block public access
echo "Step 4: Blocking public access..."
aws s3api put-public-access-block \
    --bucket "${BUCKET_NAME}" \
    --public-access-block-configuration \
        BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
echo "✓ Public access blocked"

# Configure CORS
echo "Step 5: Configuring CORS..."
cat > /tmp/cors-config.json <<EOF
{
    "CORSRules": [{
        "AllowedOrigins": [
            "http://localhost:3000",
            "https://${ENVIRONMENT}.devsprint.ai",
            "https://devsprint.ai"
        ],
        "AllowedMethods": ["GET", "PUT", "POST", "DELETE", "HEAD"],
        "AllowedHeaders": ["*"],
        "ExposedHeaders": ["ETag", "x-amz-version-id"],
        "MaxAgeSeconds": 3600
    }]
}
EOF

aws s3api put-bucket-cors \
    --bucket "${BUCKET_NAME}" \
    --cors-configuration file:///tmp/cors-config.json
rm /tmp/cors-config.json
echo "✓ CORS configured"

# Configure lifecycle policy
echo "Step 6: Configuring lifecycle policy..."
cat > /tmp/lifecycle-config.json <<EOF
{
    "Rules": [
        {
            "Id": "ArchiveOldVersions",
            "Status": "Enabled",
            "NoncurrentVersionTransitions": [{
                "NoncurrentDays": 90,
                "StorageClass": "GLACIER"
            }],
            "NoncurrentVersionExpiration": {
                "NoncurrentDays": 365
            }
        },
        {
            "Id": "CleanupIncompleteUploads",
            "Status": "Enabled",
            "AbortIncompleteMultipartUpload": {
                "DaysAfterInitiation": 7
            }
        }
    ]
}
EOF

aws s3api put-bucket-lifecycle-configuration \
    --bucket "${BUCKET_NAME}" \
    --lifecycle-configuration file:///tmp/lifecycle-config.json
rm /tmp/lifecycle-config.json
echo "✓ Lifecycle policy configured"

# Configure bucket policy
echo "Step 7: Configuring bucket policy..."
cat > /tmp/bucket-policy.json <<EOF
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "AllowLambdaAccess",
            "Effect": "Allow",
            "Principal": {
                "Service": "lambda.amazonaws.com"
            },
            "Action": [
                "s3:GetObject",
                "s3:PutObject",
                "s3:DeleteObject",
                "s3:GetObjectVersion",
                "s3:ListBucket"
            ],
            "Resource": [
                "arn:aws:s3:::${BUCKET_NAME}",
                "arn:aws:s3:::${BUCKET_NAME}/*"
            ],
            "Condition": {
                "StringEquals": {
                    "aws:SourceAccount": "${ACCOUNT_ID}"
                }
            }
        },
        {
            "Sid": "DenyUnencryptedUploads",
            "Effect": "Deny",
            "Principal": "*",
            "Action": "s3:PutObject",
            "Resource": "arn:aws:s3:::${BUCKET_NAME}/*",
            "Condition": {
                "StringNotEquals": {
                    "s3:x-amz-server-side-encryption": "AES256"
                }
            }
        }
    ]
}
EOF

aws s3api put-bucket-policy \
    --bucket "${BUCKET_NAME}" \
    --policy file:///tmp/bucket-policy.json
rm /tmp/bucket-policy.json
echo "✓ Bucket policy configured"

# Add tags
echo "Step 8: Adding tags..."
aws s3api put-bucket-tagging \
    --bucket "${BUCKET_NAME}" \
    --tagging "TagSet=[{Key=Environment,Value=${ENVIRONMENT}},{Key=Project,Value=DevSprint-AI},{Key=ManagedBy,Value=CLI}]"
echo "✓ Tags added"

echo ""
echo "=========================================="
echo "S3 Storage Creation Complete!"
echo "=========================================="
echo ""
echo "S3 Storage Configuration:"
echo "----------------------------------------"
echo "Bucket Name: ${BUCKET_NAME}"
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
