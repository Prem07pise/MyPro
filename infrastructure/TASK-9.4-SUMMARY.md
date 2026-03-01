# Task 9.4: IAM Roles and Policies - Summary

## Overview

This task implements IAM roles and policies for the DevSprint AI Platform Lambda functions, following least-privilege security principles. Two distinct roles have been created to separate concerns between general backend operations and AI-specific operations.

## Created Resources

### 1. Lambda Execution Role
**Role Name:** `devsprint-lambda-execution-role-{environment}`

**Purpose:** General-purpose execution role for backend Lambda functions that handle authentication, project management, and data operations.

**Permissions:**
- **CloudWatch Logs**: Write logs for monitoring and debugging
- **DynamoDB**: Full read/write access to all application tables:
  - `devsprint-users-{environment}`
  - `devsprint-projects-{environment}`
  - `devsprint-diagrams-{environment}`
  - `devsprint-debug-sessions-{environment}`
  - `devsprint-rate-limits-{environment}`
  - All associated Global Secondary Indexes (GSIs)
- **S3**: Read/write access to the storage bucket:
  - Get, Put, Delete objects
  - List bucket and versions
  - Generate presigned URLs for secure file access

**Use Cases:**
- Authentication endpoints (login, signup, token verification)
- Project CRUD operations
- Rate limiting enforcement
- General data persistence operations

### 2. Bedrock Access Role
**Role Name:** `devsprint-bedrock-access-role-{environment}`

**Purpose:** Specialized role for Lambda functions that interact with Amazon Bedrock AI services for architecture generation and code debugging.

**Permissions:**
- **CloudWatch Logs**: Write logs for monitoring AI interactions
- **Amazon Bedrock**: 
  - Invoke Claude models (`anthropic.claude-*`)
  - Stream responses from models
  - List and get foundation model information
- **DynamoDB**: Targeted read/write access for AI-related data:
  - `devsprint-diagrams-{environment}` (store AI-generated architectures)
  - `devsprint-debug-sessions-{environment}` (store AI code analysis)
  - `devsprint-projects-{environment}` (update project scores)
- **S3**: Limited access to AI-generated content:
  - Read/write to `diagrams/` prefix
  - Read/write to `exports/` prefix

**Use Cases:**
- AI architecture diagram generation
- Code debugging and analysis
- Innovation and confidence score calculation
- Storing AI interaction results

## Security Principles Applied

### Least Privilege
- Each role has only the minimum permissions required for its specific function
- Bedrock role cannot access all DynamoDB tables, only those needed for AI operations
- S3 access is scoped to specific prefixes where applicable
- No wildcard permissions except where necessary (e.g., Bedrock model listing)

### Separation of Concerns
- Two distinct roles instead of one monolithic role
- Backend operations separated from AI operations
- Easier to audit and manage permissions
- Reduces blast radius if a role is compromised

### Resource-Level Permissions
- DynamoDB permissions specify exact table ARNs and index ARNs
- S3 permissions specify bucket and object-level access
- Bedrock permissions limited to Claude model family
- All resources scoped to specific environment

### AWS Best Practices
- Uses AWS managed policies where appropriate (AWSLambdaBasicExecutionRole)
- Inline policies for custom permissions
- Proper trust relationships with Lambda service
- Tags for resource management and cost tracking

## Files Created

### CloudFormation Template
- **File:** `infrastructure/cloudformation/iam-roles.yaml`
- **Description:** Infrastructure-as-code template defining both IAM roles with all policies
- **Parameters:** Environment (dev/staging/prod)
- **Outputs:** Role names and ARNs for use in Lambda configuration

### Deployment Scripts

#### Bash Scripts
1. **`infrastructure/scripts/deploy-iam.sh`**
   - Deploys IAM roles using CloudFormation
   - Validates AWS credentials
   - Displays role ARNs and configuration instructions
   - Usage: `./deploy-iam.sh [environment]`

2. **`infrastructure/scripts/create-iam-cli.sh`**
   - Creates IAM roles using AWS CLI commands directly
   - Alternative to CloudFormation for simpler setups
   - Creates roles, policies, and attachments
   - Usage: `./create-iam-cli.sh [environment]`

3. **`infrastructure/scripts/verify-iam.sh`**
   - Verifies IAM roles are properly configured
   - Checks role existence and policy attachments
   - Displays configuration summary
   - Usage: `./verify-iam.sh [environment]`

#### PowerShell Script
1. **`infrastructure/scripts/deploy-iam.ps1`**
   - Windows-compatible deployment script
   - Same functionality as bash deploy script
   - Usage: `.\deploy-iam.ps1 -Environment dev`

## Deployment Instructions

### Option 1: CloudFormation Deployment (Recommended)

```bash
cd infrastructure/scripts
chmod +x deploy-iam.sh
./deploy-iam.sh dev
```

This will:
1. Validate AWS credentials
2. Deploy the CloudFormation stack
3. Create both IAM roles with all policies
4. Display role ARNs for configuration

### Option 2: Direct CLI Creation

```bash
cd infrastructure/scripts
chmod +x create-iam-cli.sh
./create-iam-cli.sh dev
```

This will:
1. Create roles using AWS CLI commands
2. Attach managed policies
3. Create and attach inline policies
4. Display role ARNs for configuration

### Verification

```bash
cd infrastructure/scripts
chmod +x verify-iam.sh
./verify-iam.sh dev
```

This will verify:
- Both roles exist
- Managed policies are attached
- Inline policies are present
- Display role ARNs

## Environment Configuration

After deployment, update your `backend/.env` file with the role ARNs:

```env
# IAM Roles
LAMBDA_EXECUTION_ROLE_ARN=arn:aws:iam::ACCOUNT_ID:role/devsprint-lambda-execution-role-dev
BEDROCK_ACCESS_ROLE_ARN=arn:aws:iam::ACCOUNT_ID:role/devsprint-bedrock-access-role-dev
AWS_REGION=us-east-1
```

## Integration with Lambda Functions

When deploying Lambda functions, specify the appropriate role:

### For General Backend Functions
```python
# Use Lambda Execution Role for:
# - Authentication service
# - Project management service
# - Rate limiting middleware
```

### For AI-Powered Functions
```python
# Use Bedrock Access Role for:
# - Architecture generation service
# - Debug analysis service
# - Score calculation service
```

## Requirements Validation

This implementation satisfies:

- **Requirement 4.2**: Backend API deployed on AWS Lambda functions
  - ✓ Lambda execution role created with necessary permissions
  - ✓ CloudWatch logging enabled
  - ✓ DynamoDB and S3 access configured

- **Requirement 5.1**: Bedrock Service integration with Amazon Bedrock
  - ✓ Bedrock access role created
  - ✓ Claude model invocation permissions granted
  - ✓ Least-privilege access to required resources

## Cost Considerations

- IAM roles and policies have no direct cost
- Costs are incurred when Lambda functions use these roles to access:
  - DynamoDB (read/write operations)
  - S3 (storage and requests)
  - Bedrock (model invocations)
  - CloudWatch (log storage)

## Maintenance Notes

### Adding New Permissions
1. Update `infrastructure/cloudformation/iam-roles.yaml`
2. Add new policy statements to appropriate role
3. Redeploy using `./deploy-iam.sh`
4. CloudFormation will update roles in-place

### Environment-Specific Roles
- Each environment (dev/staging/prod) has separate roles
- Roles are scoped to environment-specific resources
- No cross-environment access possible

### Monitoring
- Use AWS IAM Access Analyzer to review permissions
- Monitor CloudWatch Logs for permission errors
- Review AWS CloudTrail for role usage patterns

## Next Steps

1. Deploy Lambda functions using these roles (Task 13.1)
2. Configure API Gateway to invoke Lambda functions (Task 13.2)
3. Test role permissions with actual Lambda invocations
4. Monitor CloudWatch Logs for any permission issues

## Troubleshooting

### Role Already Exists Error
If using CLI creation and role exists:
- Script will update existing role policies
- No action needed

### Permission Denied Errors
If Lambda functions report permission errors:
1. Verify role is attached to Lambda function
2. Check CloudWatch Logs for specific permission denied
3. Update role policy to include missing permission
4. Redeploy role using deployment script

### Bedrock Access Issues
If Bedrock invocations fail:
1. Verify Bedrock is available in your region
2. Check if Claude models are enabled in your account
3. Ensure role has correct Bedrock permissions
4. Review Bedrock service quotas

## References

- [AWS IAM Best Practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
- [AWS Lambda Execution Role](https://docs.aws.amazon.com/lambda/latest/dg/lambda-intro-execution-role.html)
- [Amazon Bedrock Permissions](https://docs.aws.amazon.com/bedrock/latest/userguide/security-iam.html)
- [Least Privilege Principle](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html#grant-least-privilege)
