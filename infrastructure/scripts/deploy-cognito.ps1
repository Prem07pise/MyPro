# DevSprint AI Platform - Cognito User Pool Deployment Script (PowerShell)
# This script deploys the Cognito User Pool using CloudFormation

param(
    [string]$Environment = "dev",
    [string]$Region = $env:AWS_REGION
)

if (-not $Region) {
    $Region = "us-east-1"
}

$StackName = "devsprint-cognito-$Environment"

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "DevSprint AI - Cognito Deployment" -ForegroundColor Cyan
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
    Write-Host "AWS credentials verified." -ForegroundColor Green
} catch {
    Write-Host "Error: AWS credentials not configured. Please run 'aws configure'." -ForegroundColor Red
    exit 1
}

# Deploy CloudFormation stack
Write-Host "Deploying CloudFormation stack..."
$TemplatePath = Join-Path $PSScriptRoot "..\cloudformation\cognito-user-pool.yaml"

aws cloudformation deploy `
    --template-file $TemplatePath `
    --stack-name $StackName `
    --parameter-overrides "Environment=$Environment" `
    --region $Region `
    --capabilities CAPABILITY_IAM `
    --no-fail-on-empty-changeset

if ($LASTEXITCODE -eq 0) {
    Write-Host "==========================================" -ForegroundColor Green
    Write-Host "Deployment successful!" -ForegroundColor Green
    Write-Host "==========================================" -ForegroundColor Green
    
    # Get stack outputs
    Write-Host "Retrieving stack outputs..."
    $UserPoolId = aws cloudformation describe-stacks `
        --stack-name $StackName `
        --region $Region `
        --query 'Stacks[0].Outputs[?OutputKey==`UserPoolId`].OutputValue' `
        --output text
    
    $ClientId = aws cloudformation describe-stacks `
        --stack-name $StackName `
        --region $Region `
        --query 'Stacks[0].Outputs[?OutputKey==`UserPoolClientId`].OutputValue' `
        --output text
    
    Write-Host ""
    Write-Host "Cognito Configuration:" -ForegroundColor Cyan
    Write-Host "----------------------------------------"
    Write-Host "User Pool ID: $UserPoolId"
    Write-Host "Client ID: $ClientId"
    Write-Host "Region: $Region"
    Write-Host "----------------------------------------"
    Write-Host ""
    Write-Host "Update your backend/.env file with:" -ForegroundColor Yellow
    Write-Host "COGNITO_USER_POOL_ID=$UserPoolId"
    Write-Host "COGNITO_CLIENT_ID=$ClientId"
    Write-Host "AWS_REGION=$Region"
    Write-Host ""
} else {
    Write-Host "==========================================" -ForegroundColor Red
    Write-Host "Deployment failed!" -ForegroundColor Red
    Write-Host "==========================================" -ForegroundColor Red
    exit 1
}
