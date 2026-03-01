.PHONY: help install test deploy-dev deploy-staging deploy-prod logs info clean

# Default target
help:
	@echo "DevSprint AI Backend - Lambda Deployment"
	@echo ""
	@echo "Available commands:"
	@echo "  make install         - Install all dependencies"
	@echo "  make test           - Run tests"
	@echo "  make deploy-dev     - Deploy to dev environment"
	@echo "  make deploy-staging - Deploy to staging environment"
	@echo "  make deploy-prod    - Deploy to production environment"
	@echo "  make logs           - View Lambda logs (dev)"
	@echo "  make info           - Show deployment info (dev)"
	@echo "  make clean          - Clean deployment artifacts"
	@echo ""
	@echo "Serverless Framework commands:"
	@echo "  make sls-deploy-dev     - Deploy using Serverless (dev)"
	@echo "  make sls-deploy-staging - Deploy using Serverless (staging)"
	@echo "  make sls-deploy-prod    - Deploy using Serverless (prod)"
	@echo "  make sls-remove         - Remove Serverless deployment"
	@echo ""
	@echo "AWS SAM commands:"
	@echo "  make sam-build      - Build SAM application"
	@echo "  make sam-deploy-dev - Deploy using SAM (dev)"
	@echo "  make sam-delete     - Delete SAM stack"

# Install dependencies
install:
	@echo "Installing Python dependencies..."
	pip install -r requirements.txt
	@echo "Installing Node.js dependencies..."
	npm install
	@echo "Dependencies installed successfully!"

# Run tests
test:
	@echo "Running tests..."
	pytest tests/ -v

# Deploy to dev (default: Serverless)
deploy-dev:
	@echo "Deploying to dev environment..."
	chmod +x deploy.sh
	./deploy.sh dev us-east-1

# Deploy to staging
deploy-staging:
	@echo "Deploying to staging environment..."
	chmod +x deploy.sh
	./deploy.sh staging us-east-1

# Deploy to production
deploy-prod:
	@echo "Deploying to production environment..."
	@read -p "Are you sure you want to deploy to PRODUCTION? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		chmod +x deploy.sh; \
		./deploy.sh prod us-east-1; \
	else \
		echo "Deployment cancelled."; \
	fi

# View logs
logs:
	@echo "Viewing Lambda logs (dev)..."
	serverless logs -f api --stage dev --tail

# Show deployment info
info:
	@echo "Deployment info (dev):"
	serverless info --stage dev

# Clean deployment artifacts
clean:
	@echo "Cleaning deployment artifacts..."
	rm -rf .serverless/
	rm -rf .aws-sam/
	rm -rf node_modules/
	rm -rf __pycache__/
	rm -rf .pytest_cache/
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	@echo "Clean complete!"

# Serverless Framework specific commands
sls-deploy-dev:
	@echo "Deploying with Serverless Framework (dev)..."
	serverless deploy --stage dev --region us-east-1

sls-deploy-staging:
	@echo "Deploying with Serverless Framework (staging)..."
	serverless deploy --stage staging --region us-east-1

sls-deploy-prod:
	@echo "Deploying with Serverless Framework (prod)..."
	@read -p "Deploy to PRODUCTION? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		serverless deploy --stage prod --region us-east-1; \
	fi

sls-remove:
	@echo "Removing Serverless deployment..."
	@read -p "Remove deployment? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		serverless remove --stage dev; \
	fi

# AWS SAM specific commands
sam-build:
	@echo "Building SAM application..."
	sam build --use-container

sam-deploy-dev:
	@echo "Deploying with AWS SAM (dev)..."
	chmod +x deploy-sam.sh
	./deploy-sam.sh dev us-east-1

sam-delete:
	@echo "Deleting SAM stack..."
	@read -p "Delete stack? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		sam delete --stack-name devsprint-backend-dev; \
	fi

# Local development
local:
	@echo "Starting local development server..."
	uvicorn app.main:app --reload --port 8000

# Run local tests with coverage
test-coverage:
	@echo "Running tests with coverage..."
	pytest tests/ -v --cov=app --cov-report=html
	@echo "Coverage report generated in htmlcov/index.html"
