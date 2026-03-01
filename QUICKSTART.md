# DevSprint AI - Quick Start Guide

## 🚀 Get Running in 5 Minutes

### Step 1: Start the Backend (2 minutes)

```bash
# Navigate to backend directory
cd backend

# Install dependencies (first time only)
pip install -r requirements.txt

# Start the server
python run.py
```

✅ Backend running on `http://localhost:8000`

### Step 2: Start the Frontend (2 minutes)

Open a **new terminal**:

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies (first time only)
npm install

# Start the development server
npm run dev
```

✅ Frontend running on `http://localhost:3000`

### Step 3: Open the Platform (1 minute)

Open your browser and go to:
```
http://localhost:3000
```

## 🎯 Quick Demo Flow

### 1. Sign Up
- Click "Get Started"
- Email: `demo@test.com`
- Password: `Demo123!`
- Click "Sign Up"

### 2. Create a Project
- Click "+ New Project"
- Name: "AI Task Manager"
- Description: "Smart task management with AI"
- Click "Create Project"

### 3. Try Architecture Builder
- Click on your project card
- Click "Architecture Builder" in sidebar
- Add blocks from the left palette
- Drag to arrange them
- Click "Connect" and link blocks
- Click "Save"

### 4. Try DebugBuddy
- Click "DebugBuddy" in sidebar
- Paste some code
- Select language
- Click "Analyze Code"
- View AI-powered analysis

### 5. View Showcase
- Click "Showcase" in sidebar
- See all features and demos
- Try the interactive progress tracker

## 🎨 What You'll See

✨ **Beautiful UI**
- Glassmorphism design
- Smooth animations
- Gradient text
- Hover effects

🤖 **AI Features**
- Code analysis (mock in dev mode)
- Architecture suggestions
- Best practices

⚡ **Real-time Updates**
- WebSocket notifications
- Live project sync
- Toast messages

## 🔧 Troubleshooting

### Backend won't start?
```bash
# Make sure you're in the backend directory
cd backend

# Check Python version (need 3.11+)
python --version

# Try installing dependencies again
pip install -r requirements.txt

# Run the server
python run.py
```

### Frontend won't start?
```bash
# Make sure you're in the frontend directory
cd frontend

# Check Node version (need 18+)
node --version

# Try installing dependencies again
npm install

# Clear cache and restart
rm -rf .next
npm run dev
```

### Port already in use?
```bash
# Backend (port 8000)
# Kill the process using port 8000
# On Windows: netstat -ano | findstr :8000
# On Mac/Linux: lsof -ti:8000 | xargs kill

# Frontend (port 3000)
# Kill the process using port 3000
# On Windows: netstat -ano | findstr :3000
# On Mac/Linux: lsof -ti:3000 | xargs kill
```

### Can't see changes?
```bash
# Frontend: Hard refresh
# Windows: Ctrl + Shift + R
# Mac: Cmd + Shift + R

# Backend: Restart the server
# Ctrl + C to stop
# python run.py to start again
```

## 📝 Development Mode Notes

### No AWS Required!
The platform works perfectly without AWS credentials:
- ✅ All UI features work
- ✅ Authentication works (JWT)
- ✅ Projects are stored in memory
- ✅ Diagrams are stored in memory
- ✅ AI analysis returns mock data
- ✅ WebSocket works

### Want Real AI?
To enable real Amazon Bedrock AI:

1. Get AWS credentials
2. Create `backend/.env` file:
```env
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
AWS_REGION=us-east-1
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
```
3. Restart backend

## 🎬 Ready for Demo?

### Pre-Demo Checklist
- [ ] Backend running on port 8000
- [ ] Frontend running on port 3000
- [ ] Browser open to http://localhost:3000
- [ ] Test account created
- [ ] Sample project created
- [ ] Architecture diagram saved
- [ ] Debug analysis tested

### Demo Tips
1. **Start with landing page** - Show the beautiful design
2. **Create a project** - Show the smooth UX
3. **Build architecture** - Drag, drop, connect, save
4. **Analyze code** - Paste buggy code, get AI fixes
5. **Show showcase** - Interactive progress tracker
6. **Highlight tech stack** - Next.js, FastAPI, AWS, AI

## 🆘 Need Help?

### Check the logs
```bash
# Backend logs
# Look at the terminal where you ran `python run.py`

# Frontend logs
# Look at the terminal where you ran `npm run dev`
# Also check browser console (F12)
```

### Common Issues

**"Module not found"**
- Run `pip install -r requirements.txt` (backend)
- Run `npm install` (frontend)

**"Connection refused"**
- Make sure backend is running
- Check if port 8000 is accessible

**"WebSocket connection failed"**
- Backend must be running
- Check browser console for errors
- Try refreshing the page

**"AI analysis not working"**
- This is normal in dev mode (mock data)
- To enable real AI, add AWS credentials

## 📚 Next Steps

Once you're comfortable with the basics:

1. **Read the full README** - `README.md`
2. **Check the demo guide** - `DEMO_GUIDE.md`
3. **Explore the code** - Start with `frontend/app/page.tsx`
4. **Try AWS integration** - See `infrastructure/README.md`
5. **Run tests** - `pytest` (backend), `npm test` (frontend)

## 🎉 You're Ready!

The platform is now running and ready for your demo. Have fun building with DevSprint AI!

**Questions?** Check `DEMO_GUIDE.md` for detailed presentation tips.

---

⚡ **DevSprint AI** - Build Faster. Learn Smarter. Debug Better.
