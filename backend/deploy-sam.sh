#!/bin/bash

# DevSprint AI Backend Deployment Script (AWS SAM)
# This script deploys the FastAPI application to AWS Lambda using AWS SAM

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if environment is provided
ENVIRONMENT=${1:-dev}
REGION=${2:-us-east-1}
STACK_NAME="devsprint-backend-${ENVIRONMENT}"

print_info "Starting SAM deployment to environment: $ENVIRONMENT in region: $REGION"

# Check if .env file exists
if [ ! -f .env ]; then
    print_error ".env file not found. Please create one from .env.example"
    exit 1
fi

# Load environment variables
print_info "Loading environment variables from .env file"
export $(cat .env | grep -v '^#' | xargs)

# Check required environment variables
REQUIRED_VARS=(
    "JWT_SECRET_KEY"
    "COGNITO_USER_POOL_ID"
    "COGNITO_CLIENT_ID"
)

for var in "${REQUIRED_VARS[@]}"; do
    if [ -z "${!var}" ]; then
        print_error "Required environment variable $var is not set"
        exit 1
    fi
done

# Check if AWS SAM CLI is installed
if ! command -v sam &> /dev/null; then
    print_error "AWS SAM CLI is not installed. Install it from: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html"
    exit 1
fi

# Check if Docker is running (required for SAM build)
if ! docker info &> /dev/null; then
    print_error "Docker is not running. SAM requires Docker to build Lambda functions."
    exit 1
fi

# Install Python dependencies
print_info "Installing Python dependencies"
pip install -r requirements.txt

# Run tests (optional, comment out if not needed)
# print_info "Running tests"
# pytest tests/ -v

# Build the SAM application
print_info "Building SAM application"
sam build --use-container

# Deploy using SAM
print_info "Deploying to AWS Lambda using SAM"
sam deploy \
    --stack-name $STACK_NAME \
    --region $REGION \
    --capabilities CAPABILITY_IAM \
    --parameter-overrides \
        Environment=$ENVIRONMENT \
        JWTSecretKey=$JWT_SECRET_KEY \
        CognitoUserPoolId=$COGNITO_USER_POOL_ID \
        CognitoClientId=$COGNITO_CLIENT_ID \
    --no-fail-on-empty-changeset \
    --resolve-s3

# Get the API endpoint from CloudFormation outputs
print_info "Retrieving API endpoint"
API_ENDPOINT=$(aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --region $REGION \
    --query 'Stacks[0].Outputs[?OutputKey==`ApiUrl`].OutputValue' \
    --output text)

print_info "Deployment completed successfully!"
print_info "API Endpoint: $API_ENDPOINT"
print_info "Health Check: ${API_ENDPOINT}v1/health"
print_info "API Docs: ${API_ENDPOINT}docs"

# Test the health endpoint
print_info "Testing health endpoint..."
HEALTH_RESPONSE=$(curl -s "${API_ENDPOINT}v1/health" || echo "Failed to connect")

if [[ $HEALTH_RESPONSE == *"healthy"* ]]; then
    print_info "Health check passed! API is running."
else
    print_warning "Health check failed. Response: $HEALTH_RESPONSE"
fi

print_info "Deployment complete!"
print_info "Stack Name: $STACK_NAME"
print_info "Region: $REGION"
