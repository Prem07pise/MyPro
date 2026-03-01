# 🎯 DevSprint AI - Demo Cheat Sheet

Quick reference for live demonstrations

---

## 🚀 Quick Start Commands

### Start Backend
```bash
cd backend
venv\Scripts\activate
python run.py
```
✅ Running at `http://localhost:8000`

### Start Frontend
```bash
cd frontend
npm run dev
```
✅ Running at `http://localhost:3000`

---

## 📍 Key URLs

| Page | URL | Purpose |
|------|-----|---------|
| Landing | `http://localhost:3000` | First impression |
| Login | `http://localhost:3000/login` | Authentication |
| Signup | `http://localhost:3000/signup` | Registration |
| Dashboard | `http://localhost:3000/dashboard` | Project management |
| Architecture | `http://localhost:3000/architecture` | Diagram builder |
| Debug | `http://localhost:3000/debug` | Code analyzer |
| API Docs | `http://localhost:8000/docs` | Swagger UI |

---

## 🎬 5-Minute Demo Script

### 1. Landing Page (30s)
**Show**: Animated background, gradient text, feature cards
**Say**: "DevSprint AI combines AI-powered architecture generation, instant debugging, and real-time updates"
**Action**: Click "Get Started"

### 2. Sign Up (30s)
**Show**: Glassmorphism form, password strength, validation
**Say**: "Notice the smooth animations and real-time validation"
**Action**: Create account → See success animation

### 3. Dashboard (1m)
**Show**: Project grid, real-time indicator, create modal
**Say**: "The green indicator shows our WebSocket connection is live"
**Action**: Create project → Show card → Point to real-time indicator

### 4. Architecture Builder (1.5m)
**Show**: Block palette, drag-drop, connectors, zoom
**Say**: "Add components, drag them around, connect with arrows, double-click to edit"
**Action**: 
- Add Frontend block
- Add Backend block
- Connect them
- Edit labels
- Zoom in/out

### 5. DebugBuddy (1.5m)
**Show**: Code editor, language selector, analysis results
**Say**: "Paste buggy code, get instant AI analysis with fixes and best practices"
**Action**:
- Paste sample code
- Select language
- Click Analyze
- Show results
- Copy improved code

### 6. Technical Deep Dive (30s)
**Show**: DevTools WebSocket, code structure, API docs
**Say**: "Real-time WebSocket, TypeScript throughout, AWS-ready infrastructure"
**Action**: Open DevTools → Network → WS filter

---

## 💻 Sample Code for DebugBuddy Demo

### Python (Buggy)
```python
def divide(a, b):
    return a / b

result = divide(10, 0)
print(result)
```

### JavaScript (Buggy)
```javascript
function processArray(arr) {
  for (let i = 0; i <= arr.length; i++) {
    console.log(arr[i].toUpperCase());
  }
}

processArray([1, 2, 3]);
```

---

## 🎨 UI Features to Highlight

### Design Elements
- ✨ Animated gradient background
- 🔮 Glassmorphism effects
- 🌈 Gradient text headings
- 💫 Smooth hover animations
- 📱 Responsive design

### Interactive Elements
- 🖱️ Drag-and-drop blocks
- ✏️ Double-click to edit
- 🔍 Zoom controls (10%-300%)
- 🤚 Pan with Shift+Drag
- 🔗 Connect mode

---

## 🔧 Keyboard Shortcuts

### Architecture Builder
- `Scroll` - Zoom in/out
- `Shift + Drag` - Pan canvas
- `Double-click` - Edit label
- `Delete` - Remove selected
- `Escape` - Deselect

### Code Editor
- `Tab` - Indent (2 spaces)
- `Ctrl/Cmd + Enter` - Analyze

---

## 💡 Key Talking Points

### Innovation (Repeat 3x)
1. "Real-time WebSocket updates"
2. "AI-powered architecture generation"
3. "Production-ready cloud infrastructure"

### Technical Depth (Repeat 3x)
1. "Full-stack TypeScript and Python"
2. "AWS multi-service integration"
3. "Comprehensive error handling"

### User Experience (Repeat 3x)
1. "Stunning glassmorphism design"
2. "Smooth 60fps animations"
3. "Accessibility-first approach"

---

## 🐛 Troubleshooting

### Backend Not Starting
```bash
# Check port 8000
netstat -ano | findstr :8000
# Kill process if needed
taskkill /PID <pid> /F
```

### Frontend Not Starting
```bash
# Check port 3000
netstat -ano | findstr :3000
# Use different port
npm run dev -- -p 3001
```

### WebSocket Not Connecting
1. Check backend is running
2. Verify token in localStorage
3. Check browser console for errors

### CORS Errors
1. Verify frontend URL in backend CORS settings
2. Check `backend/app/main.py` allow_origins

---

## 📊 Metrics to Mention

### Performance
- ⚡ < 2 second page load
- ⚡ < 200ms API response
- ⚡ < 50ms WebSocket latency
- ⚡ 60fps animations

### Scale
- 👥 100+ concurrent users
- 📦 < 500KB bundle size
- 🔄 Auto-reconnect
- 💾 Serverless scaling

---

## 🎯 Judge Questions & Answers

### "How does the AI work?"
"We use AWS Bedrock with Claude 3 Sonnet. Users describe their project, we send a structured prompt, and the AI returns a JSON schema with blocks and connectors that we render on the canvas."

### "What about scalability?"
"We're using AWS serverless architecture. Lambda auto-scales, DynamoDB is on-demand, and we have CloudFront CDN for global distribution. We can handle 100+ concurrent users."

### "How is this different?"
"Most tools are either manual drag-and-drop OR AI-only. We combine both—AI generation with manual editing—plus real-time collaboration via WebSocket. It's specialized for hackathons."

### "What about security?"
"JWT authentication, input validation and sanitization, rate limiting (100 req/min), project ownership verification, and S3 encryption. All AWS resources use least-privilege IAM roles."

### "Can you show the code?"
"Absolutely! [Open VS Code] Here's our WebSocket manager, React hook, and API endpoint. Everything is well-documented and follows best practices."

---

## 🎨 Color Palette Reference

```css
--background: #0a0e27    /* Deep navy */
--foreground: #e2e8f0    /* Light gray */
--primary: #6366f1       /* Indigo */
--secondary: #8b5cf6     /* Purple */
--accent: #3b82f6        /* Blue */
```

---

## 📱 Demo Device Setup

### Laptop/Desktop
- ✅ Backend running
- ✅ Frontend running
- ✅ Browser with DevTools ready
- ✅ VS Code with code open
- ✅ Clear browser cache/localStorage

### Backup
- ✅ Screenshots of key features
- ✅ Video recording of demo
- ✅ Printed documentation

---

## ⏱️ Time Management

| Section | Time | Must Show |
|---------|------|-----------|
| Landing | 30s | Animations, features |
| Auth | 30s | Validation, success |
| Dashboard | 1m | Cards, real-time |
| Architecture | 1.5m | Drag-drop, connect |
| Debug | 1.5m | Analysis, results |
| Technical | 30s | WebSocket, code |

**Total**: 5 minutes
**Buffer**: 1 minute for questions

---

## 🎤 Opening & Closing

### Opening (30s)
"Imagine you're at a hackathon with 24 hours to build something amazing. You're stuck on architecture design, your code has bugs, and you're losing track of progress. What if AI could help with all of that—in real-time? Hi, I'm [Name], and this is DevSprint AI."

### Closing (30s)
"DevSprint AI represents the future of hackathon development—where AI assists, real-time updates keep you in sync, and beautiful design makes the experience enjoyable. We've built something that's not just technically impressive, but genuinely useful. Thank you!"

---

## ✅ Pre-Demo Checklist

- [ ] Backend running on port 8000
- [ ] Frontend running on port 3000
- [ ] Browser cache cleared
- [ ] localStorage cleared
- [ ] DevTools ready (Network tab)
- [ ] VS Code open with code
- [ ] Sample code ready to paste
- [ ] Presentation mode (hide notifications)
- [ ] Full screen browser
- [ ] Backup screenshots ready

---

## 🎯 Success Criteria

### Must Demonstrate
- ✅ Smooth animations
- ✅ Real-time WebSocket
- ✅ Drag-and-drop functionality
- ✅ AI analysis results
- ✅ Code structure
- ✅ API documentation

### Nice to Have
- ✅ Mobile responsive view
- ✅ Error handling
- ✅ Toast notifications
- ✅ Loading states

---

## 🏆 Winning Factors

1. **Visual Impact**: Stunning UI grabs attention
2. **Technical Depth**: WebSocket + AWS shows expertise
3. **Practical Value**: Solves real hackathon problems
4. **Completeness**: Full-stack, production-ready
5. **Innovation**: Real-time + AI combination

---

<div align="center">

**You've Got This! 🚀**

*Confidence + Clarity + Enthusiasm = Win*

</div>
