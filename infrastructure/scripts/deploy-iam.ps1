# DevSprint AI Platform - IAM Roles Deployment Script (PowerShell)
# This script deploys the IAM roles and policies using CloudFormation

param(
    [string]$Environment = "dev",
    [string]$Region = $env:AWS_REGION ?? "us-east-1"
)

$ErrorActionPreference = "Stop"

$StackName = "devsprint-iam-$Environment"

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "DevSprint AI - IAM Roles Deployment" -ForegroundColor Cyan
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

# Deploy CloudFormation stack
Write-Host "`nDeploying CloudFormation stack..."
Write-Host "This will create 2 IAM roles:"
Write-Host "  - devsprint-lambda-execution-role-$Environment"
Write-Host "  - devsprint-bedrock-access-role-$Environment"
Write-Host ""

$TemplatePath = Join-Path $PSScriptRoot "..\cloudformation\iam-roles.yaml"

aws cloudformation deploy `
    --template-file $TemplatePath `
    --stack-name $StackName `
    --parameter-overrides "Environment=$Environment" `
    --region $Region `
    --capabilities CAPABILITY_NAMED_IAM `
    --no-fail-on-empty-changeset

# Check deployment status
if ($LASTEXITCODE -eq 0) {
    Write-Host "`n==========================================" -ForegroundColor Green
    Write-Host "Deployment successful!" -ForegroundColor Green
    Write-Host "==========================================" -ForegroundColor Green
    
    # Get stack outputs
    Write-Host "Retrieving stack outputs..."
    
    $LambdaRoleArn = aws cloudformation describe-stacks `
        --stack-name $StackName `
        --region $Region `
        --query 'Stacks[0].Outputs[?OutputKey==`LambdaExecutionRoleArn`].OutputValue' `
        --output text
    
    $BedrockRoleArn = aws cloudformation describe-stacks `
        --stack-name $StackName `
        --region $Region `
        --query 'Stacks[0].Outputs[?OutputKey==`BedrockAccessRoleArn`].OutputValue' `
        --output text
    
    $LambdaRoleName = aws cloudformation describe-stacks `
        --stack-name $StackName `
        --region $Region `
        --query 'Stacks[0].Outputs[?OutputKey==`LambdaExecutionRoleName`].OutputValue' `
        --output text
    
    $BedrockRoleName = aws cloudformation describe-stacks `
        --stack-name $StackName `
        --region $Region `
        --query 'Stacks[0].Outputs[?OutputKey==`BedrockAccessRoleName`].OutputValue' `
        --output text
    
    Write-Host "`nIAM Roles Configuration:" -ForegroundColor Cyan
    Write-Host "----------------------------------------"
    Write-Host "Lambda Execution Role: $LambdaRoleName"
    Write-Host "Lambda Execution Role ARN: $LambdaRoleArn"
    Write-Host ""
    Write-Host "Bedrock Access Role: $BedrockRoleName"
    Write-Host "Bedrock Access Role ARN: $BedrockRoleArn"
    Write-Host "----------------------------------------"
    Write-Host ""
    Write-Host "Update your backend/.env file with:" -ForegroundColor Yellow
    Write-Host "LAMBDA_EXECUTION_ROLE_ARN=$LambdaRoleArn"
    Write-Host "BEDROCK_ACCESS_ROLE_ARN=$BedrockRoleArn"
    Write-Host "AWS_REGION=$Region"
    Write-Host ""
    Write-Host "IAM Roles created with least-privilege policies:" -ForegroundColor Green
    Write-Host ""
    Write-Host "Lambda Execution Role permissions:"
    Write-Host "  ✓ CloudWatch Logs (write logs)"
    Write-Host "  ✓ DynamoDB (read/write all tables)"
    Write-Host "  ✓ S3 (read/write storage bucket)"
    Write-Host "  ✓ S3 (generate presigned URLs)"
    Write-Host ""
    Write-Host "Bedrock Access Role permissions:"
    Write-Host "  ✓ CloudWatch Logs (write logs)"
    Write-Host "  ✓ Amazon Bedrock (invoke Claude models)"
    Write-Host "  ✓ DynamoDB (read/write diagrams, debug sessions, projects)"
    Write-Host "  ✓ S3 (read/write diagrams and exports)"
    Write-Host ""
} else {
    Write-Host "`n==========================================" -ForegroundColor Red
    Write-Host "Deployment failed!" -ForegroundColor Red
    Write-Host "==========================================" -ForegroundColor Red
    exit 1
}
