# DevSprint AI Platform - DynamoDB Tables Deployment Script (PowerShell)
# This script deploys the DynamoDB tables using CloudFormation

param(
    [Parameter(Mandatory=$false)]
    [ValidateSet('dev', 'staging', 'prod')]
    [string]$Environment = 'dev',
    
    [Parameter(Mandatory=$false)]
    [string]$Region = $env:AWS_REGION
)

# Set default region if not provided
if ([string]::IsNullOrEmpty($Region)) {
    $Region = 'us-east-1'
}

$StackName = "devsprint-dynamodb-$Environment"

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "DevSprint AI - DynamoDB Deployment" -ForegroundColor Cyan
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
Write-Host "This will create 5 DynamoDB tables:"
Write-Host "  - devsprint-users-$Environment"
Write-Host "  - devsprint-projects-$Environment"
Write-Host "  - devsprint-diagrams-$Environment"
Write-Host "  - devsprint-debug-sessions-$Environment"
Write-Host "  - devsprint-rate-limits-$Environment"
Write-Host ""

$TemplatePath = Join-Path $PSScriptRoot "..\cloudformation\dynamodb-tables.yaml"

aws cloudformation deploy `
    --template-file $TemplatePath `
    --stack-name $StackName `
    --parameter-overrides "Environment=$Environment" `
    --region $Region `
    --capabilities CAPABILITY_IAM `
    --no-fail-on-empty-changeset

# Check deployment status
if ($LASTEXITCODE -eq 0) {
    Write-Host "`n==========================================" -ForegroundColor Green
    Write-Host "Deployment successful!" -ForegroundColor Green
    Write-Host "==========================================" -ForegroundColor Green
    
    # Get stack outputs
    Write-Host "Retrieving stack outputs..."
    
    $UsersTable = aws cloudformation describe-stacks `
        --stack-name $StackName `
        --region $Region `
        --query 'Stacks[0].Outputs[?OutputKey==`UsersTableName`].OutputValue' `
        --output text
    
    $ProjectsTable = aws cloudformation describe-stacks `
        --stack-name $StackName `
        --region $Region `
        --query 'Stacks[0].Outputs[?OutputKey==`ProjectsTableName`].OutputValue' `
        --output text
    
    $DiagramsTable = aws cloudformation describe-stacks `
        --stack-name $StackName `
        --region $Region `
        --query 'Stacks[0].Outputs[?OutputKey==`DiagramsTableName`].OutputValue' `
        --output text
    
    $DebugSessionsTable = aws cloudformation describe-stacks `
        --stack-name $StackName `
        --region $Region `
        --query 'Stacks[0].Outputs[?OutputKey==`DebugSessionsTableName`].OutputValue' `
        --output text
    
    $RateLimitsTable = aws cloudformation describe-stacks `
        --stack-name $StackName `
        --region $Region `
        --query 'Stacks[0].Outputs[?OutputKey==`RateLimitsTableName`].OutputValue' `
        --output text
    
    Write-Host "`nDynamoDB Configuration:" -ForegroundColor Cyan
    Write-Host "----------------------------------------"
    Write-Host "Users Table: $UsersTable"
    Write-Host "Projects Table: $ProjectsTable"
    Write-Host "Diagrams Table: $DiagramsTable"
    Write-Host "Debug Sessions Table: $DebugSessionsTable"
    Write-Host "Rate Limits Table: $RateLimitsTable"
    Write-Host "Region: $Region"
    Write-Host "----------------------------------------"
    Write-Host "`nUpdate your backend/.env file with:"
    Write-Host "DYNAMODB_USERS_TABLE=$UsersTable"
    Write-Host "DYNAMODB_PROJECTS_TABLE=$ProjectsTable"
    Write-Host "DYNAMODB_DIAGRAMS_TABLE=$DiagramsTable"
    Write-Host "DYNAMODB_DEBUG_SESSIONS_TABLE=$DebugSessionsTable"
    Write-Host "DYNAMODB_RATE_LIMITS_TABLE=$RateLimitsTable"
    Write-Host "AWS_REGION=$Region"
    Write-Host ""
    Write-Host "All tables have been created with:" -ForegroundColor Green
    Write-Host "  ✓ On-demand billing (automatic scaling)"
    Write-Host "  ✓ Point-in-time recovery (35-day retention)"
    Write-Host "  ✓ Encryption at rest"
    Write-Host "  ✓ Global Secondary Indexes for efficient queries"
    Write-Host "  ✓ TTL enabled on rate-limits table"
    Write-Host ""
} else {
    Write-Host "`n==========================================" -ForegroundColor Red
    Write-Host "Deployment failed!" -ForegroundColor Red
    Write-Host "==========================================" -ForegroundColor Red
    exit 1
}
