# Python Backend - Complete Installation Guide

## Overview

This guide will walk you through setting up the Python backend for the Package Delivery AI system. The Python backend provides the same functionality as the Java backend but uses Flask and is easier to modify.

## Prerequisites

### Required
- **Python 3.7** or higher
- **pip** (Python package manager) - usually comes with Python

### Optional
- A code editor (VS Code, PyCharm, etc.)
- Git (for version control)

## Step 1: Install Python

### Windows
1. Download Python from https://www.python.org/downloads/
2. Run the installer
3. **IMPORTANT**: Check "Add Python to PATH"
4. Click "Install Now"

Verify installation:
```bash
python --version
```

Should output: `Python 3.x.x`

### macOS
```bash
# Using Homebrew (if installed)
brew install python3

# Or download from python.org and run the installer
```

### Linux
```bash
# Ubuntu/Debian
sudo apt-get install python3 python3-pip

# Fedora
sudo dnf install python3 python3-pip

# Arch
sudo pacman -S python python-pip
```

## Step 2: Navigate to Backend Directory

```bash
# From project root
cd backend_python
```

Verify you're in the correct directory:
```bash
# You should see these files/folders:
# - app.py
# - models/
# - search/
# - util/
# - requirements.txt
```

## Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- **Flask 2.3.0** - Web framework
- **Flask-CORS 4.0.0** - Cross-Origin Resource Sharing support
- **Werkzeug 2.3.0** - WSGI utilities

### Troubleshooting Installation

**"pip: command not found"**
```bash
# Try pip3 instead
pip3 install -r requirements.txt

# Or use python -m pip
python -m pip install -r requirements.txt
```

**"Permission denied" (Linux/Mac)**
```bash
# Use --user flag
pip install --user -r requirements.txt
```

**Proxy issues (corporate network)**
```bash
pip install -r requirements.txt --proxy [user:passwd@]proxy.server:port
```

## Step 4: Verify Installation

Run the verification script:

```bash
python verify_setup.py
```

This will check:
- ✅ Python version
- ✅ Required modules
- ✅ Project structure
- ✅ Flask installation
- ✅ Data models
- ✅ Search algorithms
- ✅ Simple search functionality

Expected output:
```
╔════════════════════════════════════════╗
║   Backend Setup Verification           ║
╚════════════════════════════════════════╝

✅ Python Version
✅ Built-in Imports
✅ Project Structure
✅ Flask Installation
✅ Data Models
✅ Search Algorithms
✅ Simple Search Test

Total: 7/7 checks passed
🎉 All checks passed! Backend is ready to use.
```

## Step 5: Run the Server

### Quick Start
```bash
python app.py
```

### Expected Output
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000

╔════════════════════════════════════════╗
║   Package Delivery API Server (Python) ║
║   Running on http://localhost:5000    ║
╚════════════════════════════════════════╝

Endpoints:
  GET  /api/health    - Health check
  POST /api/generate  - Generate grid
  POST /api/search    - Run search algorithm
  GET  /api/testgrid/<n> - Load test grid
  GET  /api/status    - Get server status

Press Ctrl+C to stop the server
```

### Access the API
- Health Check: http://localhost:5000/api/health
- Frontend: Open `frontend/public/index.html` in your browser

## Step 6: Run Tests

### Test BFS Algorithm
```bash
python test_bfs.py
```

### Test DFS Algorithm
```bash
python test_dfs.py
```

Expected output:
```
╔════════════════════════════════════════╗
║       BFS Test Suite                   ║
╚════════════════════════════════════════╝

=== Test 1: Simple 3×3 Grid ===
...
✅ TEST PASSED

✅ ALL TESTS PASSED
```

## Project Structure

```
backend_python/
├── models/                 # Data models
│   ├── __init__.py
│   ├── point.py           # Point(x, y) coordinate
│   ├── grid_data.py       # Grid with traffic
│   ├── state.py           # Search state
│   ├── node.py            # Search tree node
│   └── tunnel.py          # Tunnel connection
├── search/                # Search algorithms
│   ├── __init__.py
│   ├── generic_search.py  # Base search class
│   ├── bfs.py             # BFS implementation
│   └── dfs.py             # DFS implementation
├── util/                  # Utilities
│   ├── __init__.py
│   └── test_grids.py      # Pre-defined test grids
├── app.py                 # Flask HTTP server
├── delivery_search.py     # Search coordination
├── test_bfs.py            # BFS tests
├── test_dfs.py            # DFS tests
├── verify_setup.py        # Installation verification
├── requirements.txt       # Dependencies
├── run.bat                # Windows startup
├── run.sh                 # Linux/Mac startup
├── README.md              # Detailed documentation
├── QUICKSTART.md          # Quick reference
└── __init__.py            # Package initialization
```

## Common Issues and Solutions

### Issue: "ModuleNotFoundError: No module named 'flask'"

**Solution:**
```bash
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt

# Or install manually
pip install Flask==2.3.0 Flask-CORS==4.0.0 Werkzeug==2.3.0
```

### Issue: "Address already in use" on port 5000

**Solution:**
```bash
# Find process using port 5000
# Windows:
netstat -ano | findstr :5000

# Linux/Mac:
lsof -i :5000

# Kill the process
# Windows:
taskkill /PID <PID> /F

# Linux/Mac:
kill -9 <PID>
```

Or modify `app.py` to use different port:
```python
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)  # Use 5001
```

### Issue: "Permission denied" error

**Solution:**
```bash
# Run with --user flag
pip install --user -r requirements.txt

# Or use virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

### Issue: Tests fail with import errors

**Solution:**
```bash
# Make sure you're in backend_python directory
cd backend_python

# Run tests from correct location
python test_bfs.py
python test_dfs.py
```

### Issue: Frontend can't connect to backend

**Solution:**
1. Verify backend is running: Check console output
2. Check port is correct: Should be 5000
3. Check CORS is enabled: It is by default in app.py
4. Try manual detection: Open browser console and run:
   ```javascript
   await apiService.detectBackend()
   ```

## Development

### Running in Debug Mode

The server already runs in debug mode by default:
```bash
python app.py
```

Features in debug mode:
- Auto-reload on file changes
- Detailed error messages
- Interactive debugger

### Disabling Debug Mode

Edit `app.py` and change:
```python
app.run(host='0.0.0.0', port=5000, debug=True)
# to
app.run(host='0.0.0.0', port=5000, debug=False)
```

### Adding New Search Algorithm

1. Create file in `search/` directory:
   ```python
   # search/my_algorithm.py
   from search.generic_search import GenericSearch
   
   class MyAlgorithm(GenericSearch):
       def search(self):
           # Implement your algorithm
           pass
   ```

2. Update `delivery_search.py`:
   ```python
   from search import MyAlgorithm
   
   def _create_search(...):
       # Add case for your algorithm
       if strategy_upper == 'MY':
           return MyAlgorithm(grid_data, start, target)
   ```

3. Test your algorithm:
   ```python
   # Create test file
   # test_my_algorithm.py
   ```

## Performance Notes

Typical performance on test grids (Python backend):

| Grid | Size | Time | Notes |
|------|------|------|-------|
| Test 1 | 5×5 | 1-2ms | Simple, uniform traffic |
| Test 2 | 6×6 | 2-5ms | With obstacles |
| Test 3 | 8×8 | 5-10ms | Complex, with tunnels |

Python backend is suitable for:
- ✅ Development and testing
- ✅ Learning and experimentation
- ✅ Prototyping features
- ✅ Education

For production with large grids, use Java backend.

## Next Steps

1. **Verify Installation**
   ```bash
   python verify_setup.py
   ```

2. **Run Tests**
   ```bash
   python test_bfs.py
   python test_dfs.py
   ```

3. **Start Server**
   ```bash
   python app.py
   ```

4. **Open Frontend**
   - Open `frontend/public/index.html` in browser
   - Frontend auto-detects Python backend at port 5000

5. **Load Test Grid**
   - Click "Load Test Grid 1"
   - Select BFS or DFS
   - Click "Run Search"

## Support Resources

- **Quick Start**: See `QUICKSTART.md`
- **Full Documentation**: See `README.md`
- **API Reference**: See `app.py` for endpoint documentation
- **Examples**: Check `test_bfs.py` and `test_dfs.py`

## Getting Help

### Check Logs
The server prints detailed logs to console:
```
Exploring: Point{x=0, y=0} (depth=0, cost=0)
Exploring: Point{x=0, y=1} (depth=1, cost=1)
...
✓ Goal found at: Point{x=3, y=3}
```

### Enable Verbose Output
Edit `app.py`:
```python
# Add debugging
print(f"Request received: {request.json}")
print(f"Search result: {result.to_dict()}")
```

### Check Browser Console
Open browser DevTools (F12) and check:
1. Network tab for API requests/responses
2. Console tab for JavaScript errors
3. Application tab for stored data

## Uninstalling

To remove Python backend:
```bash
# Remove only Flask packages
pip uninstall Flask Flask-CORS Werkzeug -y

# Or remove everything from requirements.txt
pip uninstall -r requirements.txt -y
```

To remove Python entirely: Use system package manager or uninstaller.

---

**Version**: 2.0  
**Last Updated**: December 2024  
**Status**: Production Ready

