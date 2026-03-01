# DevSprint AI Platform - S3 Storage Deployment Script (PowerShell)
# This script deploys the S3 storage bucket using CloudFormation

param(
    [string]$Environment = "dev",
    [string]$Region = $env:AWS_REGION ?? "us-east-1"
)

$ErrorActionPreference = "Stop"

$StackName = "devsprint-s3-$Environment"

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "DevSprint AI - S3 Storage Deployment" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Environment: $Environment"
Write-Host "Region: $Region"
Write-Host "Stack Name: $StackName"
Write-Host "==========================================" -ForegroundColor Cyan

# Check if AWS CLI is installed
try {
    $null = Get-Command aws -ErrorAction Stop
} catch {
    Write-Host "Error: AWS CLI is not installed. Please install it first." -ForegroundColor Red
    exit 1
}

# Check AWS credentials
Write-Host "Checking AWS credentials..."
try {
    $null = aws sts get-caller-identity 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "AWS credentials not configured"
    }
} catch {
    Write-Host "Error: AWS credentials not configured. Please run 'aws configure'." -ForegroundColor Red
    exit 1
}

Write-Host "AWS credentials verified." -ForegroundColor Green

# Get AWS Account ID
$AccountId = aws sts get-caller-identity --query Account --output text
Write-Host "AWS Account ID: $AccountId"

# Deploy CloudFormation stack
Write-Host "Deploying CloudFormation stack..."
Write-Host "This will create S3 bucket: devsprint-storage-$Environment-$AccountId"
Write-Host "With folder structure:"
Write-Host "  - diagrams/"
Write-Host "  - exports/"
Write-Host "  - backups/"
Write-Host ""

$TemplatePath = Join-Path $PSScriptRoot "..\cloudformation\s3-storage.yaml"

aws cloudformation deploy `
    --template-file $TemplatePath `
    --stack-name $StackName `
    --parameter-overrides Environment=$Environment `
    --region $Region `
    --capabilities CAPABILITY_IAM `
    --no-fail-on-empty-changeset

# Check deployment status
if ($LASTEXITCODE -eq 0) {
    Write-Host "==========================================" -ForegroundColor Green
    Write-Host "Deployment successful!" -ForegroundColor Green
    Write-Host "==========================================" -ForegroundColor Green
    
    # Get stack outputs
    Write-Host "Retrieving stack outputs..."
    $BucketName = aws cloudformation describe-stacks `
        --stack-name $StackName `
        --region $Region `
        --query 'Stacks[0].Outputs[?OutputKey==`StorageBucketName`].OutputValue' `
        --output text
    
    $BucketArn = aws cloudformation describe-stacks `
        --stack-name $StackName `
        --region $Region `
        --query 'Stacks[0].Outputs[?OutputKey==`StorageBucketArn`].OutputValue' `
        --output text
    
    Write-Host ""
    Write-Host "S3 Storage Configuration:" -ForegroundColor Cyan
    Write-Host "----------------------------------------"
    Write-Host "Bucket Name: $BucketName"
    Write-Host "Bucket ARN: $BucketArn"
    Write-Host "Region: $Region"
    Write-Host "----------------------------------------"
    Write-Host ""
    Write-Host "Folder Structure:"
    Write-Host "  ✓ diagrams/     - Architecture diagrams (JSON and PNG)"
    Write-Host "  ✓ exports/      - Exported diagram files"
    Write-Host "  ✓ backups/      - Database backups"
    Write-Host ""
    Write-Host "Update your backend/.env file with:"
    Write-Host "S3_STORAGE_BUCKET=$BucketName"
    Write-Host "AWS_REGION=$Region"
    Write-Host ""
    Write-Host "Bucket features enabled:"
    Write-Host "  ✓ Versioning enabled for file recovery"
    Write-Host "  ✓ Encryption at rest (AES256)"
    Write-Host "  ✓ Public access blocked (security)"
    Write-Host "  ✓ CORS configured for frontend access"
    Write-Host "  ✓ Lifecycle policy: Archive old versions after 90 days"
    Write-Host "  ✓ Lifecycle policy: Delete old versions after 365 days"
    Write-Host "  ✓ Bucket policy configured for Lambda access"
    Write-Host ""
} else {
    Write-Host "==========================================" -ForegroundColor Red
    Write-Host "Deployment failed!" -ForegroundColor Red
    Write-Host "==========================================" -ForegroundColor Red
    exit 1
}
