#!/bin/bash

# DevSprint AI Backend Deployment Script
# This script deploys the FastAPI application to AWS Lambda using Serverless Framework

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

# Check if stage is provided
STAGE=${1:-dev}
REGION=${2:-us-east-1}

print_info "Starting deployment to stage: $STAGE in region: $REGION"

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

# Check if serverless is installed
if ! command -v serverless &> /dev/null; then
    print_error "Serverless Framework is not installed. Install it with: npm install -g serverless"
    exit 1
fi

# Check if serverless-python-requirements plugin is installed
if [ ! -d "node_modules/serverless-python-requirements" ]; then
    print_warning "serverless-python-requirements plugin not found. Installing..."
    npm install --save-dev serverless-python-requirements
fi

# Install Python dependencies
print_info "Installing Python dependencies"
pip install -r requirements.txt

# Run tests (optional, comment out if not needed)
# print_info "Running tests"
# pytest tests/ -v

# Deploy using Serverless Framework
print_info "Deploying to AWS Lambda using Serverless Framework"
serverless deploy --stage $STAGE --region $REGION --verbose

# Get the API endpoint
API_ENDPOINT=$(serverless info --stage $STAGE --region $REGION | grep "endpoint:" | awk '{print $2}')

print_info "Deployment completed successfully!"
print_info "API Endpoint: $API_ENDPOINT"
print_info "Health Check: ${API_ENDPOINT}/v1/health"
print_info "API Docs: ${API_ENDPOINT}/docs"

# Test the health endpoint
print_info "Testing health endpoint..."
HEALTH_RESPONSE=$(curl -s "${API_ENDPOINT}/v1/health" || echo "Failed to connect")

if [[ $HEALTH_RESPONSE == *"healthy"* ]]; then
    print_info "Health check passed! API is running."
else
    print_warning "Health check failed. Response: $HEALTH_RESPONSE"
fi

print_info "Deployment complete!"
