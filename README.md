# DevSprint AI Platform 🚀

> Your AI-powered Hackathon Copilot for rapid prototyping, intelligent debugging, and seamless collaboration

[![Next.js](https://img.shields.io/badge/Next.js-14-black)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688)](https://fastapi.tiangolo.com/)
[![AWS](https://img.shields.io/badge/AWS-Bedrock-FF9900)](https://aws.amazon.com/bedrock/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0-blue)](https://www.typescriptlang.org/)
[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://www.python.org/)

## 🌟 Features

### 🏗️ Architecture Builder
- **Drag-and-drop visual designer** with 5 component types (Frontend, Backend, Database, AI, AWS)
- **Real-time canvas** with zoom, pan, and grid snapping
- **Smart connectors** for visualizing relationships
- **Save/Load functionality** with S3 and DynamoDB integration
- **Export to PNG** for presentations

### 🐛 DebugBuddy AI
- **Multi-language support**: Python, JavaScript, TypeScript, Java, C++, Go
- **AI-powered analysis** using Amazon Bedrock Claude 3
- **Error explanations** with detailed context
- **Fix suggestions** and improved code generation
- **Best practices** recommendations
- **Session history** with pagination

### ⚡ Real-time Collaboration
- **WebSocket connections** for live updates
- **Auto-reconnect** with exponential backoff
- **Toast notifications** for all events
- **Project synchronization** across devices

### 📊 Progress Tracking
- **Visual timeline** showing project stages (Idea → Architecture → Workflow → Docs)
- **Animated transitions** between stages
- **Progress indicators** on project cards
- **Innovation & confidence scores** (AI-powered)

## 🎨 Design Highlights

- **Glassmorphism UI** with frosted glass effects
- **Dark theme** with deep navy background (#0a0e27)
- **Gradient accents** (blue-purple-cyan)
- **Smooth animations** (fade-in, slide-in, scale, pulse)
- **Hover effects** with lift and glow
- **Responsive design** for all screen sizes
- **Accessibility** with ARIA labels and keyboard navigation

## 🛠️ Tech Stack

### Frontend
- **Next.js 14** with App Router
- **TypeScript** for type safety
- **Tailwind CSS** for styling
- **React Hooks** for state management
- **WebSocket** for real-time updates

### Backend
- **FastAPI** for high-performance API
- **Python 3.11** with async/await
- **JWT** authentication
- **Pydantic** for data validation
- **WebSocket** server with connection manager

### AWS Services
- **Amazon Bedrock** (Claude 3 Sonnet) for AI
- **DynamoDB** for NoSQL data storage
- **S3** for object storage
- **Cognito** for user authentication
- **Lambda** for serverless compute
- **API Gateway** for routing
- **CloudWatch** for monitoring

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ and npm
- Python 3.11+
- AWS account (optional for development)

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/devsprint-ai.git
cd devsprint-ai
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Run the server
python run.py
```

Backend will run on `http://localhost:8000`

### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Create .env.local file
cp .env.example .env.local

# Run the development server
npm run dev
```

Frontend will run on `http://localhost:3000`

### 4. Access the Platform
- Landing Page: `http://localhost:3000`
- Dashboard: `http://localhost:3000/dashboard`
- Architecture Builder: `http://localhost:3000/architecture`
- DebugBuddy: `http://localhost:3000/debug`
- Showcase: `http://localhost:3000/showcase`

## 📁 Project Structure

```
devsprint-ai/
├── frontend/                 # Next.js frontend
│   ├── app/                 # App Router pages
│   │   ├── page.tsx        # Landing page
│   │   ├── dashboard/      # Dashboard page
│   │   ├── architecture/   # Architecture Builder
│   │   ├── debug/          # DebugBuddy
│   │   └── showcase/       # Feature showcase
│   ├── components/          # React components
│   │   ├── architecture/   # Canvas, Block, Connector
│   │   ├── debug/          # CodeEditor, AnalysisResult
│   │   ├── projects/       # ProjectCard, Dashboard
│   │   ├── layout/         # Sidebar, AppLayout
│   │   └── ui/             # Toast, Spinner, Button
│   ├── contexts/           # React contexts
│   ├── lib/                # Utilities and API client
│   └── types/              # TypeScript types
│
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── routers/        # API endpoints
│   │   │   ├── auth.py    # Authentication
│   │   │   ├── projects.py # Project management
│   │   │   ├── diagrams.py # Architecture diagrams
│   │   │   ├── debug.py   # Code analysis
│   │   │   └── websocket.py # WebSocket
│   │   ├── services/       # Business logic
│   │   │   ├── auth_service.py
│   │   │   ├── project_service.py
│   │   │   ├── architecture_service.py
│   │   │   ├── debug_service.py
│   │   │   └── websocket_manager.py
│   │   ├── middleware/     # Auth, error handling
│   │   ├── models/         # Data models
│   │   ├── utils/          # AWS helpers, validators
│   │   └── config.py       # Configuration
│   └── tests/              # Unit and integration tests
│
├── infrastructure/          # AWS CloudFormation templates
│   ├── cloudformation/     # IaC templates
│   └── scripts/            # Deployment scripts
│
└── .kiro/                  # Spec and documentation
    └── specs/
        └── devsprint-ai-platform/
            ├── requirements.md
            ├── design.md
            └── tasks.md
```

## 🔧 Configuration

### Backend Environment Variables (.env)
```env
# JWT Configuration
JWT_SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=1440

# AWS Configuration (Optional for development)
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key

# Cognito (Optional)
COGNITO_USER_POOL_ID=your-pool-id
COGNITO_CLIENT_ID=your-client-id

# DynamoDB Tables
DYNAMODB_USERS_TABLE=devsprint-users-dev
DYNAMODB_PROJECTS_TABLE=devsprint-projects-dev
DYNAMODB_DIAGRAMS_TABLE=devsprint-diagrams-dev
DYNAMODB_DEBUG_SESSIONS_TABLE=devsprint-debug-sessions-dev

# S3 Storage
S3_STORAGE_BUCKET=devsprint-storage-dev

# Bedrock
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
```

### Frontend Environment Variables (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 🎯 Development Mode

The platform works in **two modes**:

### 1. Development Mode (No AWS)
- Uses in-memory storage for data
- Mock AI analysis responses
- JWT authentication (no Cognito)
- All features functional for demo

### 2. Production Mode (With AWS)
- DynamoDB for data persistence
- S3 for file storage
- Amazon Bedrock for real AI analysis
- Cognito for authentication
- Auto-scales with serverless architecture

## 📚 API Documentation

Once the backend is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Key Endpoints

#### Authentication
- `POST /v1/auth/signup` - Create new account
- `POST /v1/auth/login` - Login and get JWT token
- `POST /v1/auth/logout` - Logout
- `GET /v1/auth/verify` - Verify token

#### Projects
- `POST /v1/projects` - Create project
- `GET /v1/projects` - List projects
- `GET /v1/projects/{id}` - Get project
- `PUT /v1/projects/{id}` - Update project
- `DELETE /v1/projects/{id}` - Delete project

#### Diagrams
- `POST /v1/projects/{id}/diagrams` - Create diagram
- `GET /v1/projects/{id}/diagrams` - List diagrams
- `GET /v1/projects/{id}/diagrams/{diagramId}` - Get diagram
- `PUT /v1/projects/{id}/diagrams/{diagramId}` - Update diagram
- `DELETE /v1/projects/{id}/diagrams/{diagramId}` - Delete diagram

#### Debug
- `POST /v1/projects/{id}/debug` - Analyze code
- `GET /v1/projects/{id}/debug/sessions` - List sessions
- `GET /v1/projects/{id}/debug/sessions/{sessionId}` - Get session

#### WebSocket
- `WS /ws?token={jwt}` - WebSocket connection

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 🚢 Deployment

### AWS Deployment

1. **Set up AWS infrastructure**:
```bash
cd infrastructure
./scripts/deploy-all.sh
```

2. **Deploy backend to Lambda**:
```bash
cd backend
./deploy.sh
```

3. **Deploy frontend to Vercel**:
```bash
cd frontend
vercel deploy --prod
```

See `infrastructure/README.md` for detailed deployment instructions.

## 📖 Documentation

- **[Demo Guide](DEMO_GUIDE.md)** - Complete guide for jury presentation
- **[Progress Update](PROGRESS_UPDATE.md)** - Latest development progress
- **[Features Showcase](FEATURES_SHOWCASE.md)** - Detailed feature descriptions
- **[Infrastructure Guide](infrastructure/README.md)** - AWS setup instructions

## 🎬 Demo Video

[Link to demo video] - Coming soon!

## 🤝 Contributing

This is a hackathon project. Contributions are welcome!

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Team

- **Your Name** - Full Stack Developer - [GitHub](https://github.com/yourusername)

## 🙏 Acknowledgments

- Amazon Bedrock for AI capabilities
- Next.js team for the amazing framework
- FastAPI for the high-performance backend
- Tailwind CSS for the beautiful styling
- All open-source contributors

## 📞 Contact

- **Email**: demo@devsprint.ai
- **Website**: https://devsprint.ai
- **Twitter**: @DevSprintAI

---

**Built with ❤️ for hackathon winners**

⚡ DevSprint AI - Build Faster. Learn Smarter. Debug Better.
