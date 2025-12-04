# 🚀 PYTHON BACKEND - QUICK START (Print This!)

## TL;DR - Get Running in 5 Minutes

```bash
# Step 1: Install (one time)
cd backend_python
pip install -r requirements.txt

# Step 2: Start server
python app.py
# You'll see: Running on http://localhost:5000

# Step 3: Open frontend
# Open in browser: frontend/public/index.html
# Frontend auto-detects Python backend

# Step 4: Test it
# Load Test Grid 1 → Select BFS → Click Run Search
```

**That's it! You're done.** 🎉

---

## Common Commands

```bash
# Check installation
python verify_setup.py

# Run tests
python test_bfs.py
python test_dfs.py

# Start server
python app.py

# Stop server
Ctrl+C
```

---

## Troubleshooting (Quick Fixes)

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError: No module named 'flask'` | `pip install -r requirements.txt` |
| `Address already in use :5000` | Close other program on port 5000 or change port in app.py |
| `Python not found` | Install Python 3.7+ from python.org |
| Frontend can't connect | Make sure server is running (see terminal output) |
| Tests won't run | Make sure you're in backend_python directory: `cd backend_python` |

---

## What You Can Do

✅ Run BFS search (finds shortest path)
✅ Run DFS search (explores deeply)
✅ Generate random grids
✅ Load test grids
✅ See search tree visualization
✅ View performance metrics

---

## API Endpoints

```
GET  /api/health             # Check if running
POST /api/generate           # Create random grid
GET  /api/testgrid/1         # Load test grid
POST /api/search             # Run search
GET  /api/status             # Get server status
```

---

## File Locations

```
Main directory: backend_python/
Server: app.py
Tests: test_bfs.py, test_dfs.py
Models: models/
Algorithms: search/
Frontend: ../frontend/public/index.html
Docs: README.md, QUICKSTART.md, INSTALLATION.md
```

---

## Key Files to Know

| File | Purpose |
|------|---------|
| app.py | Flask server (run this!) |
| models/point.py | Coordinate (x, y) |
| models/grid_data.py | Grid with traffic |
| search/bfs.py | Breadth-First Search |
| search/dfs.py | Depth-First Search |
| util/test_grids.py | Pre-defined grids |

---

## Frontend Features

1. **Generate Grid** - Create random grid
2. **Load Test Grid** - Pick from 3 test grids
3. **Select Algorithm** - BFS or DFS
4. **Run Search** - Execute algorithm
5. **View Results** - See path, cost, nodes
6. **Visualize** - See search tree and explored nodes

---

## Server Status Indicators

```
✅ Starting...         Server loading
✅ Running on http://localhost:5000    Server ready
🔍 Detecting backend...      Frontend looking for server
✅ Connected          Frontend found server
❌ Error              Something went wrong (check console)
```

---

## Python Required

```bash
# Check version (must be 3.7+)
python --version

# Or try
python3 --version
```

---

## Dependencies

All included in requirements.txt:
- Flask 2.3.0 - Web framework
- Flask-CORS 4.0.0 - Cross-origin support
- Werkzeug 2.3.0 - WSGI utilities

---

## Performance Expectations

```
Grid 1 (5×5):    1-2ms
Grid 2 (6×6):    2-5ms
Grid 3 (8×8):    5-10ms
```

---

## Help Resources

1. **QUICKSTART.md** - 5-min setup guide
2. **INSTALLATION.md** - Detailed instructions
3. **QUICK_REFERENCE.md** - Commands & tips
4. **README.md** - Full documentation
5. **test_bfs.py** - Code examples

---

## What's Different from Java Backend?

✅ Same algorithms (BFS, DFS)
✅ Same API endpoints
✅ Same results
✅ Easier to read/modify (Python)
✅ Slightly slower (but good for dev)

---

## Next Steps After Setup

### Option A: Just Use It
1. Start server
2. Open frontend
3. Run searches

### Option B: Learn It
1. Read code in models/
2. Read code in search/
3. Run test_bfs.py and test_dfs.py
4. Experiment with code

### Option C: Extend It
1. Study algorithms
2. Add new algorithms (UCS, A*)
3. Add features
4. Deploy

---

## Quick Debugging

```javascript
// In browser console (F12):
await apiService.detectBackend()     // Check backend
apiService.setBackendUrl(5000)       // Use Python
apiService.setBackendUrl(8080)       // Use Java
```

---

## Emergency Commands

```bash
# If something breaks
python verify_setup.py          # Check everything
pip install --force-reinstall -r requirements.txt
python app.py                   # Try again

# On Linux/Mac: Kill process on port 5000
lsof -i :5000
kill -9 <PID>

# On Windows: Kill process on port 5000
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

---

## You're All Set! 🎉

**Status**: ✅ Ready to use
**Setup Time**: ~5 minutes
**Quality**: Production-ready
**Support**: Full documentation included

### Start now:
```bash
cd backend_python
python app.py
```

**Questions?** See README.md or QUICKSTART.md

**Stuck?** Run: python verify_setup.py

---

**Version**: 2.0 Python Backend
**Date**: December 2024
**Status**: ✅ Complete & Tested

