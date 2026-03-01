# Design Document: DevSprint AI Platform

## Overview

DevSprint AI is a full-stack SaaS platform that accelerates hackathon development through AI-powered tools for project planning, architecture design, and debugging. The platform combines a modern Next.js frontend with a serverless AWS backend, leveraging Amazon Bedrock for AI capabilities.

### System Goals

- Provide developers with AI-assisted tools to rapidly prototype and build hackathon projects
- Enable visual architecture design through an interactive drag-and-drop interface
- Offer intelligent code debugging with AI-powered analysis and suggestions
- Deliver a premium, responsive user experience with smooth animations and dark theme aesthetics
- Ensure scalability, security, and reliability through serverless AWS infrastructure

### Key Features

1. **User Authentication**: Secure JWT-based authentication with AWS Cognito integration
2. **Project Management**: Create, organize, and manage multiple hackathon projects
3. **Architecture Builder**: Visual drag-and-drop tool for designing system architectures with AI generation
4. **DebugBuddy Module**: AI-powered code analysis and debugging assistance
5. **Progress Tracking**: Visual progress indicators with innovation and confidence scores
6. **Premium UI**: Dark theme with glassmorphism effects, smooth animations, and responsive design

### Technology Stack

- **Frontend**: Next.js 14, React, TypeScript, Tailwind CSS
- **Backend**: FastAPI, Python 3.11
- **Infrastructure**: AWS Lambda, API Gateway, DynamoDB, S3, Cognito, CloudWatch
- **AI**: Amazon Bedrock (Claude model)
- **Deployment**: Serverless Framework or AWS CDK

## Architecture

### High-Level Architecture

The DevSprint AI platform follows a modern serverless architecture with clear separation between frontend, backend, and infrastructure layers.

```mermaid
graph TB
    subgraph "Client Layer"
        FE[Next.js Frontend]
        LP[Landing Page]
    end
    
    subgraph "API Layer"
        AG[API Gateway]
        AUTH[Auth Lambda]
        PROJ[Projects Lambda]
        ARCH[Architecture Lambda]
        DEBUG[Debug Lambda]
    end
    
    subgraph "AI Layer"
        BEDROCK[Amazon Bedrock]
    end
    
    subgraph "Data Layer"
        DDB[(DynamoDB)]
        S3[(S3 Storage)]
        COGNITO[AWS Cognito]
    end
    
    subgraph "Monitoring"
        CW[CloudWatch]
        XRAY[X-Ray]
    end
    
    FE --> AG
    LP --> AG
    AG --> AUTH
    AG --> PROJ
    AG --> ARCH
    AG --> DEBUG
    AUTH --> COGNITO
    PROJ --> DDB
    ARCH --> DDB
    ARCH --> S3
    ARCH --> BEDROCK
    DEBUG --> DDB
    DEBUG --> BEDROCK
    AUTH --> CW
    PROJ --> CW
    ARCH --> CW
    DEBUG --> CW
    AG --> XRAY
```

### Architecture Principles

1. **Serverless-First**: Utilize AWS Lambda for automatic scaling and cost efficiency
2. **Separation of Concerns**: Clear boundaries between authentication, business logic, and data access
3. **API-Driven**: RESTful API design with versioning for future compatibility
4. **Security by Default**: JWT validation, input sanitization, and least-privilege IAM roles
5. **Observability**: Comprehensive logging, metrics, and distributed tracing
6. **Stateless Services**: Lambda functions maintain no state between invocations
7. **Event-Driven**: Asynchronous processing where appropriate for improved responsiveness

### Deployment Architecture

```mermaid
graph LR
    subgraph "Production Environment"
        PROD_FE[Next.js on Vercel]
        PROD_API[API Gateway]
        PROD_LAMBDA[Lambda Functions]
        PROD_DDB[(DynamoDB)]
        PROD_S3[(S3)]
    end
    
    subgraph "Staging Environment"
        STAGE_FE[Next.js on Vercel]
        STAGE_API[API Gateway]
        STAGE_LAMBDA[Lambda Functions]
        STAGE_DDB[(DynamoDB)]
        STAGE_S3[(S3)]
    end
    
    subgraph "Development Environment"
        DEV_FE[Local Next.js]
        DEV_API[Local FastAPI]
        DEV_DDB[(DynamoDB Local)]
        DEV_S3[(LocalStack S3)]
    end
```

### Phase-Based Implementation

The platform is designed to be built in five phases, with each phase building upon the previous:

**Phase 1: Core SaaS Structure**
- Next.js frontend setup with routing and layout
- FastAPI backend with basic endpoints
- Authentication flow with JWT
- Basic project CRUD operations

**Phase 2: AWS Backend Integration**
- Lambda deployment for all backend services
- API Gateway configuration
- DynamoDB table setup
- S3 bucket configuration
- Cognito user pool integration
- CloudWatch logging

**Phase 3: Architecture Builder**
- Drag-and-drop canvas implementation
- Block and connector rendering
- Diagram persistence to S3
- AI-powered diagram generation via Bedrock

**Phase 4: DebugBuddy AI Module**
- Code editor component
- AI code analysis integration
- Debug session history
- Syntax highlighting

**Phase 5: Premium UI Polish**
- Animation system implementation
- Progress tracking components
- Innovation and confidence score displays
- Glassmorphism effects
- Performance optimization


## Components and Interfaces

### Frontend Components

#### 1. Authentication Components

**LoginForm Component**
```typescript
interface LoginFormProps {
  onSuccess: (token: string) => void;
  onError: (error: string) => void;
}

interface LoginFormState {
  email: string;
  password: string;
  isLoading: boolean;
  error: string | null;
}
```

**SignupForm Component**
```typescript
interface SignupFormProps {
  onSuccess: (token: string) => void;
  onError: (error: string) => void;
}

interface SignupFormState {
  email: string;
  password: string;
  confirmPassword: string;
  isLoading: boolean;
  error: string | null;
}
```

**AuthProvider Component**
```typescript
interface AuthContextValue {
  user: User | null;
  token: string | null;
  login: (email: string, password: string) => Promise<void>;
  signup: (email: string, password: string) => Promise<void>;
  logout: () => void;
  isAuthenticated: boolean;
  isLoading: boolean;
}
```

#### 2. Project Management Components

**ProjectDashboard Component**
```typescript
interface ProjectDashboardProps {
  userId: string;
}

interface Project {
  id: string;
  name: string;
  description: string;
  createdAt: string;
  updatedAt: string;
  ownerId: string;
  progressStage: 'idea' | 'architecture' | 'workflow' | 'docs';
  innovationScore?: number;
  confidenceScore?: number;
}
```

**ProjectCard Component**
```typescript
interface ProjectCardProps {
  project: Project;
  onSelect: (projectId: string) => void;
  onDelete: (projectId: string) => void;
}
```

**ProjectCreationModal Component**
```typescript
interface ProjectCreationModalProps {
  isOpen: boolean;
  onClose: () => void;
  onCreate: (name: string, description: string) => Promise<void>;
}
```

#### 3. Architecture Builder Components

**ArchitectureCanvas Component**
```typescript
interface ArchitectureCanvasProps {
  projectId: string;
  initialDiagram?: Diagram;
  onSave: (diagram: Diagram) => Promise<void>;
}

interface Diagram {
  id: string;
  projectId: string;
  blocks: Block[];
  connectors: Connector[];
  metadata: DiagramMetadata;
}

interface Block {
  id: string;
  type: 'frontend' | 'backend' | 'database' | 'ai' | 'aws';
  label: string;
  position: { x: number; y: number };
  size: { width: number; height: number };
  style: BlockStyle;
}

interface Connector {
  id: string;
  sourceBlockId: string;
  targetBlockId: string;
  label?: string;
  style: ConnectorStyle;
}

interface DiagramMetadata {
  createdAt: string;
  updatedAt: string;
  version: number;
}
```

**BlockPalette Component**
```typescript
interface BlockPaletteProps {
  onBlockSelect: (blockType: Block['type']) => void;
}
```

**AIGenerationPanel Component**
```typescript
interface AIGenerationPanelProps {
  onGenerate: (description: string) => Promise<Diagram>;
  isLoading: boolean;
}
```

#### 4. DebugBuddy Components

**CodeEditor Component**
```typescript
interface CodeEditorProps {
  initialCode?: string;
  language: string;
  onChange: (code: string) => void;
  onSubmit: (code: string) => void;
  isLoading: boolean;
}
```

**DebugAnalysisResult Component**
```typescript
interface DebugAnalysisResultProps {
  analysis: DebugAnalysis;
  onCopyCode: () => void;
}

interface DebugAnalysis {
  errorExplanation: string;
  fixSuggestion: string;
  improvedCode: string;
  bestPractices: string[];
  timestamp: string;
}
```

**DebugHistoryPanel Component**
```typescript
interface DebugHistoryPanelProps {
  projectId: string;
  sessions: DebugSession[];
  onSelectSession: (sessionId: string) => void;
  currentPage: number;
  totalPages: number;
  onPageChange: (page: number) => void;
}

interface DebugSession {
  id: string;
  projectId: string;
  originalCode: string;
  language: string;
  analysis: DebugAnalysis;
  createdAt: string;
  summary: string;
}
```

#### 5. UI Components

**ProgressTracker Component**
```typescript
interface ProgressTrackerProps {
  currentStage: 'idea' | 'architecture' | 'workflow' | 'docs';
  onStageClick?: (stage: string) => void;
}
```

**ScoreMeter Component**
```typescript
interface ScoreMeterProps {
  label: string;
  score: number; // 0-100
  color: string;
  animated?: boolean;
}
```

**Sidebar Component**
```typescript
interface SidebarProps {
  currentRoute: string;
  onNavigate: (route: string) => void;
  user: User;
}
```

**LoadingSpinner Component**
```typescript
interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg';
  message?: string;
}
```

**Toast Component**
```typescript
interface ToastProps {
  type: 'success' | 'error' | 'info' | 'warning';
  message: string;
  duration?: number;
  onClose: () => void;
}
```


### Backend API Endpoints

#### Authentication Service

**POST /v1/auth/signup**
```python
Request:
{
  "email": "string",
  "password": "string"
}

Response (201):
{
  "userId": "string",
  "email": "string",
  "token": "string",
  "expiresAt": "string (ISO 8601)"
}

Errors:
- 400: Invalid email or password format
- 409: Email already exists
- 500: Internal server error
```

**POST /v1/auth/login**
```python
Request:
{
  "email": "string",
  "password": "string"
}

Response (200):
{
  "userId": "string",
  "email": "string",
  "token": "string",
  "expiresAt": "string (ISO 8601)"
}

Errors:
- 401: Invalid credentials
- 500: Internal server error
```

**POST /v1/auth/logout**
```python
Headers:
  Authorization: Bearer <token>

Response (200):
{
  "message": "Logged out successfully"
}

Errors:
- 401: Invalid or expired token
```

**GET /v1/auth/verify**
```python
Headers:
  Authorization: Bearer <token>

Response (200):
{
  "userId": "string",
  "email": "string",
  "isValid": true
}

Errors:
- 401: Invalid or expired token
```

#### Project Service

**POST /v1/projects**
```python
Headers:
  Authorization: Bearer <token>

Request:
{
  "name": "string",
  "description": "string"
}

Response (201):
{
  "id": "string",
  "name": "string",
  "description": "string",
  "ownerId": "string",
  "createdAt": "string (ISO 8601)",
  "updatedAt": "string (ISO 8601)",
  "progressStage": "idea"
}

Errors:
- 400: Invalid request body
- 401: Unauthorized
- 500: Internal server error
```

**GET /v1/projects**
```python
Headers:
  Authorization: Bearer <token>

Query Parameters:
  - limit: number (default: 20, max: 100)
  - offset: number (default: 0)

Response (200):
{
  "projects": [Project],
  "total": number,
  "limit": number,
  "offset": number
}

Errors:
- 401: Unauthorized
- 500: Internal server error
```

**GET /v1/projects/{projectId}**
```python
Headers:
  Authorization: Bearer <token>

Response (200):
{
  "id": "string",
  "name": "string",
  "description": "string",
  "ownerId": "string",
  "createdAt": "string (ISO 8601)",
  "updatedAt": "string (ISO 8601)",
  "progressStage": "string",
  "innovationScore": number,
  "confidenceScore": number
}

Errors:
- 401: Unauthorized
- 403: Forbidden (not project owner)
- 404: Project not found
- 500: Internal server error
```

**PUT /v1/projects/{projectId}**
```python
Headers:
  Authorization: Bearer <token>

Request:
{
  "name": "string (optional)",
  "description": "string (optional)",
  "progressStage": "string (optional)"
}

Response (200):
{
  "id": "string",
  "name": "string",
  "description": "string",
  "ownerId": "string",
  "createdAt": "string (ISO 8601)",
  "updatedAt": "string (ISO 8601)",
  "progressStage": "string"
}

Errors:
- 400: Invalid request body
- 401: Unauthorized
- 403: Forbidden
- 404: Project not found
- 500: Internal server error
```

**DELETE /v1/projects/{projectId}**
```python
Headers:
  Authorization: Bearer <token>

Response (200):
{
  "message": "Project soft-deleted successfully",
  "deletedAt": "string (ISO 8601)",
  "recoveryDeadline": "string (ISO 8601)"
}

Errors:
- 401: Unauthorized
- 403: Forbidden
- 404: Project not found
- 500: Internal server error
```

#### Architecture Service

**POST /v1/projects/{projectId}/diagrams**
```python
Headers:
  Authorization: Bearer <token>

Request:
{
  "blocks": [Block],
  "connectors": [Connector]
}

Response (201):
{
  "id": "string",
  "projectId": "string",
  "blocks": [Block],
  "connectors": [Connector],
  "s3Key": "string",
  "createdAt": "string (ISO 8601)",
  "updatedAt": "string (ISO 8601)"
}

Errors:
- 400: Invalid diagram structure
- 401: Unauthorized
- 403: Forbidden
- 404: Project not found
- 500: Internal server error
```

**GET /v1/projects/{projectId}/diagrams/{diagramId}**
```python
Headers:
  Authorization: Bearer <token>

Response (200):
{
  "id": "string",
  "projectId": "string",
  "blocks": [Block],
  "connectors": [Connector],
  "s3Key": "string",
  "presignedUrl": "string",
  "createdAt": "string (ISO 8601)",
  "updatedAt": "string (ISO 8601)"
}

Errors:
- 401: Unauthorized
- 403: Forbidden
- 404: Diagram not found
- 500: Internal server error
```

**POST /v1/projects/{projectId}/diagrams/generate**
```python
Headers:
  Authorization: Bearer <token>

Request:
{
  "description": "string"
}

Response (200):
{
  "id": "string",
  "projectId": "string",
  "blocks": [Block],
  "connectors": [Connector],
  "s3Key": "string",
  "createdAt": "string (ISO 8601)"
}

Errors:
- 400: Invalid description
- 401: Unauthorized
- 403: Forbidden
- 404: Project not found
- 408: AI generation timeout
- 500: Internal server error
```

**POST /v1/projects/{projectId}/diagrams/{diagramId}/export**
```python
Headers:
  Authorization: Bearer <token>

Response (200):
{
  "exportUrl": "string (presigned S3 URL)",
  "format": "png",
  "expiresAt": "string (ISO 8601)"
}

Errors:
- 401: Unauthorized
- 403: Forbidden
- 404: Diagram not found
- 500: Internal server error
```

#### Debug Service

**POST /v1/projects/{projectId}/debug**
```python
Headers:
  Authorization: Bearer <token>

Request:
{
  "code": "string",
  "language": "string"
}

Response (200):
{
  "sessionId": "string",
  "analysis": {
    "errorExplanation": "string",
    "fixSuggestion": "string",
    "improvedCode": "string",
    "bestPractices": ["string"]
  },
  "createdAt": "string (ISO 8601)"
}

Errors:
- 400: Invalid code or language
- 401: Unauthorized
- 403: Forbidden
- 404: Project not found
- 408: AI analysis timeout
- 500: Internal server error
```

**GET /v1/projects/{projectId}/debug/sessions**
```python
Headers:
  Authorization: Bearer <token>

Query Parameters:
  - limit: number (default: 20, max: 100)
  - offset: number (default: 0)

Response (200):
{
  "sessions": [DebugSession],
  "total": number,
  "limit": number,
  "offset": number
}

Errors:
- 401: Unauthorized
- 403: Forbidden
- 404: Project not found
- 500: Internal server error
```

**GET /v1/projects/{projectId}/debug/sessions/{sessionId}**
```python
Headers:
  Authorization: Bearer <token>

Response (200):
{
  "id": "string",
  "projectId": "string",
  "originalCode": "string",
  "language": "string",
  "analysis": DebugAnalysis,
  "createdAt": "string (ISO 8601)",
  "summary": "string"
}

Errors:
- 401: Unauthorized
- 403: Forbidden
- 404: Session not found
- 500: Internal server error
```

#### Scores Service

**POST /v1/projects/{projectId}/scores**
```python
Headers:
  Authorization: Bearer <token>

Request:
{
  "projectDescription": "string",
  "architectureComplexity": number,
  "codeQuality": number
}

Response (200):
{
  "innovationScore": number,
  "confidenceScore": number,
  "calculatedAt": "string (ISO 8601)"
}

Errors:
- 400: Invalid request body
- 401: Unauthorized
- 403: Forbidden
- 404: Project not found
- 408: AI calculation timeout
- 500: Internal server error
```

#### Health Check

**GET /v1/health**
```python
Response (200):
{
  "status": "healthy",
  "version": "string",
  "timestamp": "string (ISO 8601)",
  "services": {
    "database": "healthy",
    "storage": "healthy",
    "ai": "healthy"
  }
}
```


### Backend Service Architecture

#### Service Layer Structure

```python
# services/auth_service.py
class AuthService:
    def __init__(self, cognito_client, jwt_secret):
        self.cognito = cognito_client
        self.jwt_secret = jwt_secret
    
    async def signup(self, email: str, password: str) -> AuthResponse
    async def login(self, email: str, password: str) -> AuthResponse
    async def logout(self, token: str) -> bool
    async def verify_token(self, token: str) -> TokenPayload
    async def refresh_token(self, refresh_token: str) -> AuthResponse

# services/project_service.py
class ProjectService:
    def __init__(self, dynamodb_client, s3_client):
        self.db = dynamodb_client
        self.storage = s3_client
    
    async def create_project(self, user_id: str, data: ProjectCreate) -> Project
    async def get_projects(self, user_id: str, limit: int, offset: int) -> ProjectList
    async def get_project(self, project_id: str, user_id: str) -> Project
    async def update_project(self, project_id: str, user_id: str, data: ProjectUpdate) -> Project
    async def delete_project(self, project_id: str, user_id: str) -> DeleteResponse
    async def restore_project(self, project_id: str, user_id: str) -> Project

# services/architecture_service.py
class ArchitectureService:
    def __init__(self, dynamodb_client, s3_client, bedrock_client):
        self.db = dynamodb_client
        self.storage = s3_client
        self.ai = bedrock_client
    
    async def save_diagram(self, project_id: str, diagram: Diagram) -> DiagramResponse
    async def get_diagram(self, project_id: str, diagram_id: str) -> Diagram
    async def generate_diagram(self, project_id: str, description: str) -> Diagram
    async def export_diagram(self, project_id: str, diagram_id: str) -> ExportResponse

# services/debug_service.py
class DebugService:
    def __init__(self, dynamodb_client, bedrock_client):
        self.db = dynamodb_client
        self.ai = bedrock_client
    
    async def analyze_code(self, project_id: str, code: str, language: str) -> DebugAnalysis
    async def get_sessions(self, project_id: str, limit: int, offset: int) -> SessionList
    async def get_session(self, project_id: str, session_id: str) -> DebugSession

# services/bedrock_service.py
class BedrockService:
    def __init__(self, bedrock_client, model_id: str):
        self.client = bedrock_client
        self.model_id = model_id
    
    async def generate_architecture(self, description: str) -> DiagramStructure
    async def analyze_code(self, code: str, language: str) -> CodeAnalysis
    async def calculate_scores(self, project_data: dict) -> ScoreResult
    
    async def _invoke_with_retry(self, prompt: str, max_retries: int = 3) -> dict
    def _parse_json_response(self, response: str) -> dict
```

#### Middleware and Utilities

```python
# middleware/auth_middleware.py
async def verify_jwt_token(request: Request) -> TokenPayload:
    """Extract and verify JWT token from Authorization header"""
    pass

async def rate_limit_middleware(request: Request, call_next):
    """Implement rate limiting per user"""
    pass

# middleware/error_handler.py
async def error_handler_middleware(request: Request, call_next):
    """Global error handling and logging"""
    pass

# utils/validators.py
def validate_email(email: str) -> bool:
    """Validate email format"""
    pass

def validate_password(password: str) -> bool:
    """Validate password strength"""
    pass

def sanitize_input(input_str: str) -> str:
    """Sanitize user input to prevent injection attacks"""
    pass

# utils/s3_helper.py
class S3Helper:
    async def upload_json(self, bucket: str, key: str, data: dict) -> str
    async def download_json(self, bucket: str, key: str) -> dict
    async def generate_presigned_url(self, bucket: str, key: str, expiration: int) -> str
    async def delete_object(self, bucket: str, key: str) -> bool

# utils/dynamodb_helper.py
class DynamoDBHelper:
    async def put_item(self, table: str, item: dict) -> bool
    async def get_item(self, table: str, key: dict) -> dict
    async def query_items(self, table: str, key_condition: str, **kwargs) -> list
    async def update_item(self, table: str, key: dict, updates: dict) -> dict
    async def delete_item(self, table: str, key: dict) -> bool
```


## Data Models

### DynamoDB Table Schemas

#### Users Table

```python
Table Name: devsprint-users-{env}
Partition Key: userId (String)

Attributes:
{
  "userId": "string (UUID)",
  "email": "string",
  "cognitoId": "string",
  "createdAt": "string (ISO 8601)",
  "updatedAt": "string (ISO 8601)",
  "lastLoginAt": "string (ISO 8601)",
  "preferences": {
    "theme": "dark",
    "notifications": boolean
  }
}

Indexes:
- GSI: email-index (email as partition key)
```

#### Projects Table

```python
Table Name: devsprint-projects-{env}
Partition Key: projectId (String)
Sort Key: ownerId (String)

Attributes:
{
  "projectId": "string (UUID)",
  "ownerId": "string (UUID)",
  "name": "string",
  "description": "string",
  "createdAt": "string (ISO 8601)",
  "updatedAt": "string (ISO 8601)",
  "deletedAt": "string (ISO 8601) | null",
  "progressStage": "idea | architecture | workflow | docs",
  "innovationScore": number (0-100),
  "confidenceScore": number (0-100),
  "metadata": {
    "lastAccessedAt": "string (ISO 8601)",
    "diagramCount": number,
    "debugSessionCount": number
  }
}

Indexes:
- GSI: owner-index (ownerId as partition key, createdAt as sort key)
- GSI: deleted-index (ownerId as partition key, deletedAt as sort key)
```

#### Diagrams Table

```python
Table Name: devsprint-diagrams-{env}
Partition Key: diagramId (String)
Sort Key: projectId (String)

Attributes:
{
  "diagramId": "string (UUID)",
  "projectId": "string (UUID)",
  "s3Key": "string",
  "s3Bucket": "string",
  "version": number,
  "createdAt": "string (ISO 8601)",
  "updatedAt": "string (ISO 8601)",
  "metadata": {
    "blockCount": number,
    "connectorCount": number,
    "generatedByAI": boolean
  }
}

Indexes:
- GSI: project-index (projectId as partition key, createdAt as sort key)
```

#### Debug Sessions Table

```python
Table Name: devsprint-debug-sessions-{env}
Partition Key: sessionId (String)
Sort Key: projectId (String)

Attributes:
{
  "sessionId": "string (UUID)",
  "projectId": "string (UUID)",
  "userId": "string (UUID)",
  "language": "string",
  "originalCode": "string",
  "summary": "string (first 200 chars of code)",
  "analysis": {
    "errorExplanation": "string",
    "fixSuggestion": "string",
    "improvedCode": "string",
    "bestPractices": ["string"]
  },
  "createdAt": "string (ISO 8601)",
  "metadata": {
    "codeLength": number,
    "processingTimeMs": number,
    "aiTokensUsed": number
  }
}

Indexes:
- GSI: project-index (projectId as partition key, createdAt as sort key)
- GSI: user-index (userId as partition key, createdAt as sort key)
```

#### Rate Limit Table

```python
Table Name: devsprint-rate-limits-{env}
Partition Key: userId (String)
Sort Key: endpoint (String)

Attributes:
{
  "userId": "string (UUID)",
  "endpoint": "string",
  "requestCount": number,
  "windowStart": "string (ISO 8601)",
  "ttl": number (Unix timestamp)
}
```

### S3 Bucket Structure

```
devsprint-storage-{env}/
├── diagrams/
│   ├── {projectId}/
│   │   ├── {diagramId}.json
│   │   └── {diagramId}.png
├── exports/
│   └── {projectId}/
│       └── {exportId}.png
└── backups/
    └── {date}/
        └── {tableName}/
            └── {timestamp}.json
```

### S3 Object Schemas

#### Diagram JSON Structure

```json
{
  "version": "1.0",
  "diagramId": "string",
  "projectId": "string",
  "blocks": [
    {
      "id": "string",
      "type": "frontend | backend | database | ai | aws",
      "label": "string",
      "position": {
        "x": number,
        "y": number
      },
      "size": {
        "width": number,
        "height": number
      },
      "style": {
        "backgroundColor": "string",
        "borderColor": "string",
        "textColor": "string"
      }
    }
  ],
  "connectors": [
    {
      "id": "string",
      "sourceBlockId": "string",
      "targetBlockId": "string",
      "label": "string",
      "style": {
        "color": "string",
        "width": number,
        "dashArray": "string"
      }
    }
  ],
  "metadata": {
    "createdAt": "string (ISO 8601)",
    "updatedAt": "string (ISO 8601)",
    "version": number
  }
}
```

### TypeScript Type Definitions

```typescript
// types/user.ts
export interface User {
  userId: string;
  email: string;
  cognitoId: string;
  createdAt: string;
  updatedAt: string;
  lastLoginAt: string;
  preferences: UserPreferences;
}

export interface UserPreferences {
  theme: 'dark' | 'light';
  notifications: boolean;
}

// types/project.ts
export interface Project {
  projectId: string;
  ownerId: string;
  name: string;
  description: string;
  createdAt: string;
  updatedAt: string;
  deletedAt: string | null;
  progressStage: ProgressStage;
  innovationScore?: number;
  confidenceScore?: number;
  metadata: ProjectMetadata;
}

export type ProgressStage = 'idea' | 'architecture' | 'workflow' | 'docs';

export interface ProjectMetadata {
  lastAccessedAt: string;
  diagramCount: number;
  debugSessionCount: number;
}

// types/diagram.ts
export interface Diagram {
  diagramId: string;
  projectId: string;
  blocks: Block[];
  connectors: Connector[];
  metadata: DiagramMetadata;
}

export interface Block {
  id: string;
  type: BlockType;
  label: string;
  position: Position;
  size: Size;
  style: BlockStyle;
}

export type BlockType = 'frontend' | 'backend' | 'database' | 'ai' | 'aws';

export interface Position {
  x: number;
  y: number;
}

export interface Size {
  width: number;
  height: number;
}

export interface BlockStyle {
  backgroundColor: string;
  borderColor: string;
  textColor: string;
}

export interface Connector {
  id: string;
  sourceBlockId: string;
  targetBlockId: string;
  label?: string;
  style: ConnectorStyle;
}

export interface ConnectorStyle {
  color: string;
  width: number;
  dashArray?: string;
}

export interface DiagramMetadata {
  createdAt: string;
  updatedAt: string;
  version: number;
  blockCount: number;
  connectorCount: number;
  generatedByAI: boolean;
}

// types/debug.ts
export interface DebugSession {
  sessionId: string;
  projectId: string;
  userId: string;
  language: string;
  originalCode: string;
  summary: string;
  analysis: DebugAnalysis;
  createdAt: string;
  metadata: DebugMetadata;
}

export interface DebugAnalysis {
  errorExplanation: string;
  fixSuggestion: string;
  improvedCode: string;
  bestPractices: string[];
}

export interface DebugMetadata {
  codeLength: number;
  processingTimeMs: number;
  aiTokensUsed: number;
}

// types/api.ts
export interface ApiResponse<T> {
  data?: T;
  error?: ApiError;
  metadata?: ResponseMetadata;
}

export interface ApiError {
  code: string;
  message: string;
  details?: Record<string, any>;
}

export interface ResponseMetadata {
  requestId: string;
  timestamp: string;
  duration: number;
}
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Valid Credentials Return JWT Token

*For any* valid user credentials (email and password), when submitted to the Auth_Service, the service should return a valid JWT token that can be used for subsequent authenticated requests.

**Validates: Requirements 1.3**

### Property 2: Invalid Credentials Rejected

*For any* invalid credentials (incorrect email or password), when submitted to the Auth_Service, the service should return an authentication error and not issue a token.

**Validates: Requirements 1.4**

### Property 3: Expired Tokens Rejected

*For any* JWT token that has passed its expiration time, when used to access a protected endpoint, the service should reject the request and require re-authentication.

**Validates: Requirements 1.5**

### Property 4: Logout Invalidates Token

*For any* valid JWT token, after the user logs out, that token should no longer be accepted for authenticated requests.

**Validates: Requirements 1.7**

### Property 5: Project Round-Trip Persistence

*For any* project with valid metadata (name, description, owner), when created and then retrieved, the retrieved project should contain all the original metadata including name, creation date, owner, and progress stage.

**Validates: Requirements 2.1, 2.3, 2.4, 16.4, 17.6**

### Property 6: User Project Isolation

*For any* authenticated user, when querying for projects, the system should return only projects owned by that user and no projects owned by other users.

**Validates: Requirements 2.2**

### Property 7: Project Deletion Cascades

*For any* project, when deleted by its owner, all associated data (diagrams, debug sessions, metadata) should be removed from both Metadata_Store and Storage_Service.

**Validates: Requirements 2.5**

### Property 8: Request Validation Rejects Invalid Input

*For any* API endpoint, when receiving a request with invalid data (missing required fields, wrong types, or malformed values), the Backend_API should reject the request with a 400 error before processing.

**Validates: Requirements 4.5**

### Property 9: AI Response Parsing Success

*For any* valid JSON response from Bedrock, the Bedrock_Service should successfully parse it into the expected structure without errors.

**Validates: Requirements 5.3**

### Property 10: AI Service Error Handling

*For any* API failure from Bedrock (network error, service unavailable, rate limit), the Bedrock_Service should handle the error gracefully and return a structured error response rather than crashing.

**Validates: Requirements 5.4**

### Property 11: Transient Failure Retry

*For any* transient failure from Bedrock (5xx errors, timeouts), the Bedrock_Service should retry the request with exponential backoff before returning an error to the client.

**Validates: Requirements 5.5**

### Property 12: AI Response Validation

*For any* response from Bedrock, the Bedrock_Service should validate that the response structure matches the expected schema before returning it to the Frontend_App, rejecting invalid structures.

**Validates: Requirements 5.7**

### Property 13: Presigned URL Generation

*For any* file stored in S3, the Storage_Service should generate a valid presigned URL that allows temporary access to the file without requiring authentication credentials.

**Validates: Requirements 6.4**

### Property 14: Upload Returns Unique Identifier

*For any* file uploaded to Storage_Service, the service should return a unique identifier that can be used to retrieve the file later, and no two uploads should receive the same identifier.

**Validates: Requirements 6.6**

### Property 15: Block Placement at Position

*For any* block and any valid canvas position, when a block is placed at that position, the block's stored position should match the specified coordinates.

**Validates: Requirements 7.3**

### Property 16: Block Connection Creation

*For any* two blocks on the canvas, the Architecture_Builder should allow creating a directional connector between them, and the connector should be stored with correct source and target block references.

**Validates: Requirements 7.4**

### Property 17: Label Editing Persistence

*For any* block or connector, when its label is edited, the new label should be persisted and retrievable in subsequent loads.

**Validates: Requirements 7.5**

### Property 18: Diagram State Invariant

*For any* diagram, throughout all operations (adding blocks, moving blocks, adding connectors), the diagram should maintain consistency where all connector source and target IDs reference existing blocks.

**Validates: Requirements 7.7**

### Property 19: Diagram Save-Load Round-Trip

*For any* diagram with blocks and connectors, when saved to Storage_Service and Metadata_Store and then loaded, the loaded diagram should contain all the same blocks, connectors, positions, and metadata as the original.

**Validates: Requirements 8.1, 8.4, 8.5**

### Property 20: Diagram Export Format

*For any* diagram, when exported, the Architecture_Builder should produce a valid PNG file that can be opened by standard image viewers.

**Validates: Requirements 8.2**

### Property 21: Diagram-Project Association

*For any* diagram, the Storage_Service should associate it with its parent project such that querying diagrams by project ID returns only diagrams belonging to that project.

**Validates: Requirements 8.6**

### Property 22: AI Diagram Structure Validity

*For any* project description submitted for AI generation, the Bedrock_Service should return a structured JSON response containing valid block types (frontend, backend, database, ai, aws) and properly formed connections.

**Validates: Requirements 9.2**

### Property 23: AI Diagram Rendering

*For any* valid AI-generated diagram structure, the Architecture_Builder should successfully parse and render all blocks and connectors on the canvas without errors.

**Validates: Requirements 9.3**

### Property 24: AI Diagram Editability

*For any* AI-generated diagram, all blocks and connectors should be editable (movable, relabelable, deletable) just like manually created diagrams.

**Validates: Requirements 9.5**

### Property 25: Code Formatting Preservation

*For any* code with specific formatting and indentation, when pasted into the DebugBuddy code editor, the formatting and indentation should be preserved exactly.

**Validates: Requirements 10.4**

### Property 26: Empty Code Rejection

*For any* empty or whitespace-only code input, the DebugBuddy_Module should reject the submission and display a validation error before sending to Bedrock_Service.

**Validates: Requirements 10.6**

### Property 27: Debug Analysis Completeness

*For any* code submitted for analysis, the Bedrock_Service should return a structured response containing all required fields: error explanation, fix suggestion, improved code, and best practice tips.

**Validates: Requirements 11.2**

### Property 28: Improved Code Copy

*For any* debug analysis result, the DebugBuddy_Module should allow copying the improved code to clipboard, and the copied text should match the improved code exactly.

**Validates: Requirements 11.6**

### Property 29: Debug Session Round-Trip

*For any* debug session with original code and AI analysis, when saved to Metadata_Store and then retrieved, the retrieved session should contain the original code, language, analysis, timestamp, summary, and correct project association.

**Validates: Requirements 12.1, 12.2, 12.4, 12.5**

### Property 30: Debug Session Project Isolation

*For any* project, when querying debug sessions, the system should return only sessions associated with that project and no sessions from other projects.

**Validates: Requirements 12.3**

### Property 31: Debug Session Pagination

*For any* project with more than 20 debug sessions, the DebugBuddy_Module should paginate the results, returning at most 20 sessions per page with correct offset and total count.

**Validates: Requirements 12.6**

### Property 32: Reduced Motion Preference

*For any* user with "prefers-reduced-motion" accessibility setting enabled, the Frontend_App should disable all animations and transitions.

**Validates: Requirements 15.7**

### Property 33: Progress Stage Reflection

*For any* project with a specific progress stage (idea, architecture, workflow, docs), the Project_Dashboard should highlight that stage in the progress tracker UI.

**Validates: Requirements 16.2**

### Property 34: Score Range Validity

*For any* project analyzed by Bedrock_Service, both the innovation score and confidence score should be numbers between 0 and 100 (inclusive).

**Validates: Requirements 17.1, 17.2**

### Property 35: Score Recalculation

*For any* project, when its content changes (description updated, architecture modified), the scores should be recalculated and updated to reflect the new state.

**Validates: Requirements 17.5**

### Property 36: JWT Validation on Protected Endpoints

*For any* protected API endpoint, when receiving a request with an invalid or missing JWT token, the Backend_API should reject the request with a 401 error.

**Validates: Requirements 18.1, 18.3**

### Property 37: Project Ownership Verification

*For any* project access request, the Backend_API should verify that the requesting user is the project owner, and return a 403 error if the user attempts to access another user's project.

**Validates: Requirements 18.2, 18.4**

### Property 38: Rate Limiting Enforcement

*For any* user making more than 100 requests per minute, the Backend_API should reject subsequent requests with a 429 error until the rate limit window resets.

**Validates: Requirements 18.5**

### Property 39: Presigned URL Expiration

*For any* presigned URL generated by Storage_Service, the URL should expire after 1 hour and no longer provide access to the file.

**Validates: Requirements 18.6**

### Property 40: Input Sanitization

*For any* user input containing potentially malicious content (SQL injection, XSS attempts), the Backend_API should sanitize the input before processing or storing it.

**Validates: Requirements 18.7**

### Property 41: Error Message Display

*For any* error that occurs (client error, server error, network error), the Frontend_App should display a user-friendly error message that explains what went wrong.

**Validates: Requirements 19.1**

### Property 42: Error Type Distinction

*For any* error, the Frontend_App should correctly categorize it as a client error (4xx), server error (5xx), or network error, and handle each type appropriately.

**Validates: Requirements 19.2**

### Property 43: Network Failure Retry Option

*For any* network request that fails due to connectivity issues, the Frontend_App should display a retry option that allows the user to reattempt the request.

**Validates: Requirements 19.3**

### Property 44: Structured Error Responses

*For any* error condition in the Backend_API, the response should be a structured JSON object containing an error code, human-readable message, and optional details.

**Validates: Requirements 19.4**

### Property 45: Success Notification Display

*For any* successful operation (project created, diagram saved, code analyzed), the Frontend_App should display a success notification confirming the action.

**Validates: Requirements 19.6**

### Property 46: Cache TTL Enforcement

*For any* cached data, the Backend_API should serve the cached version for requests within the 5-minute TTL, and fetch fresh data after the TTL expires.

**Validates: Requirements 20.7**

### Property 47: API Version Prefix

*For any* API endpoint, the URL path should include the /v1 version prefix to support future API versioning.

**Validates: Requirements 23.6**

### Property 48: File Versioning

*For any* file stored in S3, when updated, the Storage_Service should maintain previous versions that can be retrieved if needed.

**Validates: Requirements 24.2**

### Property 49: Soft Delete Round-Trip

*For any* project, when soft-deleted by its owner, the project should be marked as deleted with a recovery deadline, and should be restorable within the 30-day recovery window.

**Validates: Requirements 24.4, 24.5**

### Property 50: Keyboard Navigation

*For any* interactive element in the Frontend_App (buttons, links, form inputs), the element should be accessible via keyboard navigation (Tab, Enter, Space keys).

**Validates: Requirements 25.2**

### Property 51: Image Alt Text

*For any* image or icon displayed in the Frontend_App, the element should have descriptive alt text for screen readers.

**Validates: Requirements 25.4**

### Property 52: ARIA Labels for Dynamic Content

*For any* dynamic content or custom component in the Frontend_App, appropriate ARIA labels should be present to convey meaning to assistive technologies.

**Validates: Requirements 25.5**

### Property 53: Screen Reader Announcements

*For any* dynamic update in the Frontend_App (new notification, content loaded, error occurred), the system should make a screen reader announcement to inform users of the change.

**Validates: Requirements 25.7**


## Error Handling

### Error Categories

The platform implements comprehensive error handling across all layers, categorizing errors into distinct types for appropriate handling and user feedback.

#### 1. Authentication Errors (401)

**Scenarios:**
- Invalid or expired JWT token
- Missing authentication credentials
- Token signature verification failure
- Cognito authentication failure

**Handling:**
- Frontend: Redirect to login page, clear stored token
- Backend: Return 401 with error code and message
- Logging: Log authentication attempt with user identifier (if available)

**Example Response:**
```json
{
  "error": {
    "code": "AUTH_INVALID_TOKEN",
    "message": "Your session has expired. Please log in again.",
    "details": {
      "reason": "token_expired",
      "expiredAt": "2024-01-15T10:30:00Z"
    }
  }
}
```

#### 2. Authorization Errors (403)

**Scenarios:**
- User attempting to access another user's project
- Insufficient permissions for requested operation
- Rate limit exceeded

**Handling:**
- Frontend: Display error message, prevent further attempts
- Backend: Return 403 with specific reason
- Logging: Log unauthorized access attempts for security monitoring

**Example Response:**
```json
{
  "error": {
    "code": "AUTH_FORBIDDEN",
    "message": "You don't have permission to access this project.",
    "details": {
      "projectId": "abc-123",
      "requiredPermission": "owner"
    }
  }
}
```

#### 3. Validation Errors (400)

**Scenarios:**
- Missing required fields
- Invalid data types or formats
- Business rule violations (e.g., empty code submission)
- Malformed JSON

**Handling:**
- Frontend: Display field-specific error messages
- Backend: Validate early, return detailed validation errors
- Logging: Log validation failures for pattern analysis

**Example Response:**
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed.",
    "details": {
      "fields": {
        "name": "Project name is required",
        "description": "Description must be at least 10 characters"
      }
    }
  }
}
```

#### 4. Resource Not Found Errors (404)

**Scenarios:**
- Project ID doesn't exist
- Diagram not found
- Debug session not found
- User attempting to access deleted resource

**Handling:**
- Frontend: Display "not found" message, offer navigation options
- Backend: Return 404 with resource type
- Logging: Log for potential broken links or data inconsistencies

**Example Response:**
```json
{
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "The requested project could not be found.",
    "details": {
      "resourceType": "project",
      "resourceId": "abc-123"
    }
  }
}
```

#### 5. AI Service Errors (408, 500, 503)

**Scenarios:**
- Bedrock API timeout (408)
- Bedrock API rate limiting (429)
- Bedrock service unavailable (503)
- Invalid AI response structure (500)
- AI response parsing failure (500)

**Handling:**
- Frontend: Display user-friendly AI error message, offer retry
- Backend: Implement retry logic with exponential backoff for transient errors
- Logging: Log AI service errors with request/response details for debugging

**Example Response:**
```json
{
  "error": {
    "code": "AI_SERVICE_TIMEOUT",
    "message": "AI analysis is taking longer than expected. Please try again.",
    "details": {
      "service": "bedrock",
      "operation": "code_analysis",
      "retryable": true
    }
  }
}
```

#### 6. Storage Errors (500, 503)

**Scenarios:**
- S3 upload failure
- S3 download failure
- DynamoDB write failure
- DynamoDB read failure
- Presigned URL generation failure

**Handling:**
- Frontend: Display storage error message, offer retry
- Backend: Retry transient failures, log persistent failures
- Logging: Log storage errors with operation details

**Example Response:**
```json
{
  "error": {
    "code": "STORAGE_ERROR",
    "message": "Failed to save your diagram. Please try again.",
    "details": {
      "service": "s3",
      "operation": "upload",
      "retryable": true
    }
  }
}
```

#### 7. Network Errors (Client-Side)

**Scenarios:**
- No internet connection
- Request timeout
- DNS resolution failure
- CORS errors

**Handling:**
- Frontend: Detect network errors, display offline message, offer retry
- Backend: N/A (client-side only)
- Logging: Log network errors for pattern analysis

**Frontend Handling:**
```typescript
try {
  const response = await fetch(url, options);
  // Process response
} catch (error) {
  if (error instanceof TypeError && error.message === 'Failed to fetch') {
    // Network error
    showError('Network connection lost. Please check your internet connection.');
    showRetryButton();
  }
}
```

### Error Handling Patterns

#### Backend Error Handler Middleware

```python
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global error handler for all unhandled exceptions"""
    
    # Log error with context
    logger.error(
        f"Unhandled exception: {str(exc)}",
        extra={
            "request_id": request.state.request_id,
            "path": request.url.path,
            "method": request.method,
            "user_id": getattr(request.state, "user_id", None),
        },
        exc_info=True
    )
    
    # Return structured error response
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred. Please try again later.",
                "details": {
                    "requestId": request.state.request_id
                }
            }
        }
    )
```

#### Frontend Error Boundary

```typescript
class ErrorBoundary extends React.Component<Props, State> {
  componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    // Log error to monitoring service
    logError(error, errorInfo);
    
    // Update state to display fallback UI
    this.setState({ hasError: true, error });
  }
  
  render() {
    if (this.state.hasError) {
      return (
        <ErrorFallback 
          error={this.state.error}
          onReset={() => this.setState({ hasError: false })}
        />
      );
    }
    
    return this.props.children;
  }
}
```

#### Retry Logic with Exponential Backoff

```python
async def invoke_with_retry(
    func: Callable,
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 10.0
) -> Any:
    """Retry function with exponential backoff"""
    
    for attempt in range(max_retries):
        try:
            return await func()
        except TransientError as e:
            if attempt == max_retries - 1:
                raise
            
            delay = min(base_delay * (2 ** attempt), max_delay)
            logger.warning(f"Attempt {attempt + 1} failed, retrying in {delay}s: {str(e)}")
            await asyncio.sleep(delay)
    
    raise MaxRetriesExceededError(f"Failed after {max_retries} attempts")
```

### Error Monitoring and Alerting

**CloudWatch Alarms:**
- Error rate > 5% over 5 minutes
- 5xx errors > 10 per minute
- AI service timeout rate > 20% over 10 minutes
- Authentication failure rate > 30% over 5 minutes

**Error Metrics:**
- Total error count by error code
- Error rate by endpoint
- AI service error rate
- Storage service error rate
- Average error response time

**Error Logging Format:**
```json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "level": "ERROR",
  "requestId": "req-abc-123",
  "userId": "user-xyz-789",
  "errorCode": "AI_SERVICE_TIMEOUT",
  "errorMessage": "Bedrock API timeout after 30 seconds",
  "endpoint": "/v1/projects/abc-123/debug",
  "method": "POST",
  "statusCode": 408,
  "duration": 30000,
  "stackTrace": "...",
  "context": {
    "projectId": "abc-123",
    "codeLength": 1500,
    "language": "python"
  }
}
```


## Testing Strategy

### Overview

The DevSprint AI platform employs a comprehensive dual testing approach combining unit tests for specific examples and edge cases with property-based tests for universal correctness guarantees. This strategy ensures both concrete functionality and general system behavior are validated.

### Testing Approach

**Unit Tests:**
- Verify specific examples and edge cases
- Test integration points between components
- Validate error conditions and boundary cases
- Focus on concrete scenarios that demonstrate correct behavior

**Property-Based Tests:**
- Verify universal properties across all inputs
- Provide comprehensive input coverage through randomization
- Test invariants that should hold for all valid data
- Validate round-trip operations (serialization, persistence)
- Each test runs minimum 100 iterations due to randomization

**Balance:**
- Avoid writing too many unit tests for scenarios covered by properties
- Use unit tests for specific examples that illustrate requirements
- Use property tests for general rules that apply to all inputs
- Together they provide comprehensive coverage

### Property-Based Testing Framework

**Language-Specific Libraries:**
- **Python (Backend)**: Hypothesis
- **TypeScript (Frontend)**: fast-check
- **Integration Tests**: Hypothesis for API testing

**Configuration:**
```python
# Python/Hypothesis configuration
from hypothesis import given, settings, strategies as st

@settings(max_examples=100)
@given(
    email=st.emails(),
    password=st.text(min_size=8, max_size=128)
)
def test_valid_credentials_return_jwt(email, password):
    """
    Feature: devsprint-ai-platform, Property 1: Valid Credentials Return JWT Token
    
    For any valid user credentials, the Auth_Service should return a valid JWT token.
    """
    # Test implementation
    pass
```

```typescript
// TypeScript/fast-check configuration
import fc from 'fast-check';

test('Property 1: Valid Credentials Return JWT Token', () => {
  fc.assert(
    fc.property(
      fc.emailAddress(),
      fc.string({ minLength: 8, maxLength: 128 }),
      async (email, password) => {
        // Feature: devsprint-ai-platform, Property 1: Valid Credentials Return JWT Token
        // For any valid user credentials, the Auth_Service should return a valid JWT token.
        
        // Test implementation
      }
    ),
    { numRuns: 100 }
  );
});
```

### Test Organization

#### Backend Tests Structure

```
backend/
├── tests/
│   ├── unit/
│   │   ├── services/
│   │   │   ├── test_auth_service.py
│   │   │   ├── test_project_service.py
│   │   │   ├── test_architecture_service.py
│   │   │   ├── test_debug_service.py
│   │   │   └── test_bedrock_service.py
│   │   ├── utils/
│   │   │   ├── test_validators.py
│   │   │   ├── test_s3_helper.py
│   │   │   └── test_dynamodb_helper.py
│   │   └── middleware/
│   │       ├── test_auth_middleware.py
│   │       └── test_error_handler.py
│   ├── property/
│   │   ├── test_auth_properties.py
│   │   ├── test_project_properties.py
│   │   ├── test_architecture_properties.py
│   │   ├── test_debug_properties.py
│   │   └── test_security_properties.py
│   ├── integration/
│   │   ├── test_api_endpoints.py
│   │   ├── test_bedrock_integration.py
│   │   ├── test_dynamodb_integration.py
│   │   └── test_s3_integration.py
│   └── e2e/
│       ├── test_user_flows.py
│       └── test_ai_workflows.py
```

#### Frontend Tests Structure

```
frontend/
├── __tests__/
│   ├── unit/
│   │   ├── components/
│   │   │   ├── auth/
│   │   │   │   ├── LoginForm.test.tsx
│   │   │   │   └── SignupForm.test.tsx
│   │   │   ├── projects/
│   │   │   │   ├── ProjectDashboard.test.tsx
│   │   │   │   └── ProjectCard.test.tsx
│   │   │   ├── architecture/
│   │   │   │   ├── ArchitectureCanvas.test.tsx
│   │   │   │   └── BlockPalette.test.tsx
│   │   │   └── debug/
│   │   │       ├── CodeEditor.test.tsx
│   │   │       └── DebugAnalysisResult.test.tsx
│   │   ├── hooks/
│   │   │   ├── useAuth.test.ts
│   │   │   └── useProject.test.ts
│   │   └── utils/
│   │       ├── api.test.ts
│   │       └── validators.test.ts
│   ├── property/
│   │   ├── ui-properties.test.ts
│   │   ├── diagram-properties.test.ts
│   │   └── accessibility-properties.test.ts
│   ├── integration/
│   │   ├── api-integration.test.ts
│   │   └── auth-flow.test.ts
│   └── e2e/
│       ├── user-journey.test.ts
│       └── ai-features.test.ts
```

### Key Test Scenarios

#### Authentication Tests

**Unit Tests:**
- Valid login with correct credentials
- Login failure with incorrect password
- Signup with valid email format
- Signup failure with weak password
- Token expiration after configured time
- Logout clears session data

**Property Tests:**
```python
# Property 1: Valid Credentials Return JWT Token
@given(email=st.emails(), password=valid_password_strategy())
def test_valid_credentials_return_jwt(email, password):
    """Feature: devsprint-ai-platform, Property 1"""
    pass

# Property 2: Invalid Credentials Rejected
@given(email=st.emails(), password=st.text())
def test_invalid_credentials_rejected(email, password):
    """Feature: devsprint-ai-platform, Property 2"""
    pass

# Property 3: Expired Tokens Rejected
@given(token=expired_token_strategy())
def test_expired_tokens_rejected(token):
    """Feature: devsprint-ai-platform, Property 3"""
    pass

# Property 4: Logout Invalidates Token
@given(user=user_strategy())
def test_logout_invalidates_token(user):
    """Feature: devsprint-ai-platform, Property 4"""
    pass
```

#### Project Management Tests

**Unit Tests:**
- Create project with minimum required fields
- Create project with all optional fields
- Delete project removes from database
- Update project name
- List projects returns empty array for new user

**Property Tests:**
```python
# Property 5: Project Round-Trip Persistence
@given(project=project_strategy())
def test_project_round_trip(project):
    """Feature: devsprint-ai-platform, Property 5"""
    created = create_project(project)
    retrieved = get_project(created.id)
    assert retrieved.name == project.name
    assert retrieved.description == project.description
    assert retrieved.owner_id == project.owner_id

# Property 6: User Project Isolation
@given(user1=user_strategy(), user2=user_strategy(), projects=st.lists(project_strategy()))
def test_user_project_isolation(user1, user2, projects):
    """Feature: devsprint-ai-platform, Property 6"""
    # Create projects for user1
    for project in projects:
        create_project(user1.id, project)
    
    # User2 should not see user1's projects
    user2_projects = get_projects(user2.id)
    assert len(user2_projects) == 0

# Property 7: Project Deletion Cascades
@given(project=project_with_data_strategy())
def test_project_deletion_cascades(project):
    """Feature: devsprint-ai-platform, Property 7"""
    delete_project(project.id)
    assert get_project(project.id) is None
    assert get_diagrams(project.id) == []
    assert get_debug_sessions(project.id) == []
```

#### Architecture Builder Tests

**Unit Tests:**
- Create frontend block
- Create backend block
- Connect two blocks
- Edit block label
- Export diagram as PNG
- Load saved diagram

**Property Tests:**
```typescript
// Property 15: Block Placement at Position
fc.assert(
  fc.property(
    fc.record({
      x: fc.integer({ min: 0, max: 2000 }),
      y: fc.integer({ min: 0, max: 2000 })
    }),
    fc.constantFrom('frontend', 'backend', 'database', 'ai', 'aws'),
    (position, blockType) => {
      // Feature: devsprint-ai-platform, Property 15
      const block = placeBlock(blockType, position);
      expect(block.position).toEqual(position);
    }
  ),
  { numRuns: 100 }
);

// Property 18: Diagram State Invariant
fc.assert(
  fc.property(
    diagramArbitrary(),
    (diagram) => {
      // Feature: devsprint-ai-platform, Property 18
      const blockIds = new Set(diagram.blocks.map(b => b.id));
      for (const connector of diagram.connectors) {
        expect(blockIds.has(connector.sourceBlockId)).toBe(true);
        expect(blockIds.has(connector.targetBlockId)).toBe(true);
      }
    }
  ),
  { numRuns: 100 }
);

// Property 19: Diagram Save-Load Round-Trip
fc.assert(
  fc.property(
    diagramArbitrary(),
    async (diagram) => {
      // Feature: devsprint-ai-platform, Property 19
      await saveDiagram(diagram);
      const loaded = await loadDiagram(diagram.id);
      expect(loaded).toEqual(diagram);
    }
  ),
  { numRuns: 100 }
);
```

#### DebugBuddy Tests

**Unit Tests:**
- Submit Python code for analysis
- Submit JavaScript code for analysis
- Display error explanation
- Copy improved code to clipboard
- Load past debug session
- Paginate debug history

**Property Tests:**
```python
# Property 25: Code Formatting Preservation
@given(code=code_with_formatting_strategy())
def test_code_formatting_preservation(code):
    """Feature: devsprint-ai-platform, Property 25"""
    editor_content = paste_code(code)
    assert editor_content == code

# Property 26: Empty Code Rejection
@given(code=st.text().filter(lambda s: s.strip() == ''))
def test_empty_code_rejection(code):
    """Feature: devsprint-ai-platform, Property 26"""
    with pytest.raises(ValidationError):
        submit_code(code)

# Property 27: Debug Analysis Completeness
@given(code=valid_code_strategy(), language=st.sampled_from(['python', 'javascript', 'java']))
def test_debug_analysis_completeness(code, language):
    """Feature: devsprint-ai-platform, Property 27"""
    analysis = analyze_code(code, language)
    assert 'errorExplanation' in analysis
    assert 'fixSuggestion' in analysis
    assert 'improvedCode' in analysis
    assert 'bestPractices' in analysis
    assert isinstance(analysis['bestPractices'], list)

# Property 29: Debug Session Round-Trip
@given(session=debug_session_strategy())
def test_debug_session_round_trip(session):
    """Feature: devsprint-ai-platform, Property 29"""
    saved = save_debug_session(session)
    retrieved = get_debug_session(saved.id)
    assert retrieved.original_code == session.original_code
    assert retrieved.language == session.language
    assert retrieved.analysis == session.analysis
    assert retrieved.project_id == session.project_id
```

#### Security Tests

**Unit Tests:**
- Valid JWT token accepted
- Expired JWT token rejected
- Malformed JWT token rejected
- User cannot access other user's project
- Rate limit blocks excessive requests
- SQL injection attempt sanitized
- XSS attempt sanitized

**Property Tests:**
```python
# Property 36: JWT Validation on Protected Endpoints
@given(endpoint=protected_endpoint_strategy(), token=invalid_token_strategy())
def test_jwt_validation(endpoint, token):
    """Feature: devsprint-ai-platform, Property 36"""
    response = call_endpoint(endpoint, token)
    assert response.status_code == 401

# Property 37: Project Ownership Verification
@given(user1=user_strategy(), user2=user_strategy(), project=project_strategy())
def test_project_ownership_verification(user1, user2, project):
    """Feature: devsprint-ai-platform, Property 37"""
    created = create_project(user1.id, project)
    response = get_project(created.id, user2.token)
    assert response.status_code == 403

# Property 40: Input Sanitization
@given(malicious_input=malicious_input_strategy())
def test_input_sanitization(malicious_input):
    """Feature: devsprint-ai-platform, Property 40"""
    sanitized = sanitize_input(malicious_input)
    assert not contains_sql_injection(sanitized)
    assert not contains_xss(sanitized)
```

#### Accessibility Tests

**Unit Tests:**
- Tab key navigates through form fields
- Enter key submits form
- Escape key closes modal
- Image has alt text
- Button has aria-label

**Property Tests:**
```typescript
// Property 50: Keyboard Navigation
fc.assert(
  fc.property(
    interactiveElementArbitrary(),
    (element) => {
      // Feature: devsprint-ai-platform, Property 50
      expect(element.tabIndex).toBeGreaterThanOrEqual(0);
      expect(element.onKeyDown).toBeDefined();
    }
  ),
  { numRuns: 100 }
);

// Property 51: Image Alt Text
fc.assert(
  fc.property(
    imageElementArbitrary(),
    (image) => {
      // Feature: devsprint-ai-platform, Property 51
      expect(image.alt).toBeTruthy();
      expect(image.alt.length).toBeGreaterThan(0);
    }
  ),
  { numRuns: 100 }
);
```

### Test Data Generators

**Hypothesis Strategies (Python):**
```python
import hypothesis.strategies as st

# User strategies
def user_strategy():
    return st.builds(
        User,
        user_id=st.uuids(),
        email=st.emails(),
        cognito_id=st.text(min_size=10, max_size=50)
    )

# Project strategies
def project_strategy():
    return st.builds(
        Project,
        project_id=st.uuids(),
        name=st.text(min_size=1, max_size=100),
        description=st.text(min_size=10, max_size=1000),
        progress_stage=st.sampled_from(['idea', 'architecture', 'workflow', 'docs'])
    )

# Diagram strategies
def block_strategy():
    return st.builds(
        Block,
        id=st.uuids(),
        type=st.sampled_from(['frontend', 'backend', 'database', 'ai', 'aws']),
        label=st.text(min_size=1, max_size=50),
        position=st.builds(Position, x=st.integers(0, 2000), y=st.integers(0, 2000)),
        size=st.builds(Size, width=st.integers(100, 400), height=st.integers(80, 300))
    )

def diagram_strategy():
    return st.builds(
        Diagram,
        diagram_id=st.uuids(),
        project_id=st.uuids(),
        blocks=st.lists(block_strategy(), min_size=1, max_size=20),
        connectors=st.lists(connector_strategy(), max_size=30)
    )

# Code strategies
def valid_code_strategy():
    return st.sampled_from([
        'def hello():\n    print("Hello")',
        'function hello() { console.log("Hello"); }',
        'public class Hello { public static void main(String[] args) {} }'
    ])

def code_with_formatting_strategy():
    return st.text(min_size=10, max_size=1000).filter(lambda s: '\n' in s or '\t' in s)
```

**fast-check Arbitraries (TypeScript):**
```typescript
import fc from 'fast-check';

// User arbitraries
const userArbitrary = fc.record({
  userId: fc.uuid(),
  email: fc.emailAddress(),
  cognitoId: fc.string({ minLength: 10, maxLength: 50 })
});

// Project arbitraries
const projectArbitrary = fc.record({
  projectId: fc.uuid(),
  name: fc.string({ minLength: 1, maxLength: 100 }),
  description: fc.string({ minLength: 10, maxLength: 1000 }),
  progressStage: fc.constantFrom('idea', 'architecture', 'workflow', 'docs')
});

// Diagram arbitraries
const blockArbitrary = fc.record({
  id: fc.uuid(),
  type: fc.constantFrom('frontend', 'backend', 'database', 'ai', 'aws'),
  label: fc.string({ minLength: 1, maxLength: 50 }),
  position: fc.record({ x: fc.integer({ min: 0, max: 2000 }), y: fc.integer({ min: 0, max: 2000 }) }),
  size: fc.record({ width: fc.integer({ min: 100, max: 400 }), height: fc.integer({ min: 80, max: 300 }) })
});

const diagramArbitrary = fc.record({
  diagramId: fc.uuid(),
  projectId: fc.uuid(),
  blocks: fc.array(blockArbitrary, { minLength: 1, maxLength: 20 }),
  connectors: fc.array(connectorArbitrary, { maxLength: 30 })
});
```

### Continuous Integration

**Test Execution:**
- Run all unit tests on every commit
- Run property tests on every pull request
- Run integration tests on merge to main
- Run E2E tests nightly and before releases

**Coverage Requirements:**
- Backend: Minimum 80% code coverage
- Frontend: Minimum 75% code coverage
- Critical paths (auth, payment): 95% coverage

**Test Performance:**
- Unit tests: Complete in < 2 minutes
- Property tests: Complete in < 10 minutes
- Integration tests: Complete in < 15 minutes
- E2E tests: Complete in < 30 minutes

### Mocking and Test Doubles

**Backend Mocks:**
- Mock AWS services (Cognito, Bedrock, DynamoDB, S3) using moto or localstack
- Mock external API calls
- Use in-memory databases for unit tests

**Frontend Mocks:**
- Mock API responses using MSW (Mock Service Worker)
- Mock browser APIs (localStorage, clipboard)
- Mock third-party libraries

**Example:**
```python
# Backend mock
from moto import mock_dynamodb, mock_s3

@mock_dynamodb
@mock_s3
def test_project_creation():
    # DynamoDB and S3 are mocked
    project = create_project(user_id, project_data)
    assert project.id is not None
```

```typescript
// Frontend mock
import { rest } from 'msw';
import { setupServer } from 'msw/node';

const server = setupServer(
  rest.post('/v1/projects', (req, res, ctx) => {
    return res(ctx.json({ id: 'mock-id', name: 'Mock Project' }));
  })
);

beforeAll(() => server.listen());
afterAll(() => server.close());
```

---

## Implementation Notes

### Phase 1: Core SaaS Structure (Weeks 1-2)

**Frontend:**
- Set up Next.js 14 with App Router
- Configure Tailwind CSS with dark theme
- Implement basic routing and layout
- Create authentication pages (login, signup)
- Build project dashboard skeleton

**Backend:**
- Set up FastAPI project structure
- Implement JWT authentication logic
- Create basic CRUD endpoints for projects
- Set up local development environment
- Configure CORS and middleware

**Deliverables:**
- Working authentication flow (local JWT)
- Project creation and listing
- Basic UI with dark theme
- Local development setup

### Phase 2: AWS Backend Integration (Weeks 3-4)

**Infrastructure:**
- Set up AWS account and IAM roles
- Configure Cognito user pool
- Create DynamoDB tables
- Set up S3 buckets with encryption
- Deploy Lambda functions
- Configure API Gateway

**Backend:**
- Integrate Cognito for user management
- Implement DynamoDB data access layer
- Implement S3 storage operations
- Add CloudWatch logging
- Deploy to AWS Lambda

**Deliverables:**
- Fully deployed serverless backend
- Cognito authentication working
- Data persisted in DynamoDB and S3
- CloudWatch logs and metrics

### Phase 3: Architecture Builder (Weeks 5-6)

**Frontend:**
- Implement drag-and-drop canvas
- Create block palette with all types
- Build connector drawing logic
- Add label editing functionality
- Implement save/load diagram
- Add export to PNG feature

**Backend:**
- Integrate Amazon Bedrock
- Implement AI diagram generation
- Create diagram storage endpoints
- Add presigned URL generation

**Deliverables:**
- Working architecture builder
- AI-powered diagram generation
- Diagram persistence and export
- Bedrock integration

### Phase 4: DebugBuddy AI Module (Weeks 7-8)

**Frontend:**
- Implement code editor with syntax highlighting
- Build analysis result display
- Create debug history panel
- Add pagination for history
- Implement copy to clipboard

**Backend:**
- Implement code analysis via Bedrock
- Create debug session storage
- Add session retrieval endpoints
- Implement pagination logic

**Deliverables:**
- Working code analysis feature
- Debug session history
- AI-powered code improvements
- Session persistence

### Phase 5: Premium UI Polish (Weeks 9-10)

**Frontend:**
- Implement loading animations
- Add hover effects and transitions
- Create glassmorphism effects
- Build progress tracker component
- Implement score meters
- Add success/error notifications
- Optimize performance
- Implement accessibility features

**Backend:**
- Implement score calculation via Bedrock
- Add caching layer
- Optimize Lambda cold starts
- Fine-tune error responses

**Deliverables:**
- Polished UI with animations
- Progress tracking and scores
- Performance optimizations
- Full accessibility compliance

### Deployment Checklist

- [ ] Environment variables configured
- [ ] AWS resources provisioned
- [ ] Database tables created with indexes
- [ ] S3 buckets configured with policies
- [ ] Lambda functions deployed
- [ ] API Gateway configured
- [ ] Cognito user pool set up
- [ ] CloudWatch alarms configured
- [ ] Frontend deployed to Vercel
- [ ] DNS and SSL certificates configured
- [ ] Monitoring dashboards created
- [ ] Backup policies enabled
- [ ] Rate limiting configured
- [ ] Security headers configured
- [ ] CORS policies set
- [ ] Smoke tests passing

---

This design document provides a comprehensive blueprint for building the DevSprint AI platform across all five phases, with detailed architecture, component specifications, data models, API definitions, correctness properties, error handling strategies, and testing approaches.
