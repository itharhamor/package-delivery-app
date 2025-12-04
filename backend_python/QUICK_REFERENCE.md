# Quick Reference Card - Python Backend

## Installation (One-Time)

```bash
cd backend_python
pip install -r requirements.txt
python verify_setup.py
```

## Running the Server

```bash
cd backend_python
python app.py
# Access: http://localhost:5000
```

## Running Tests

```bash
cd backend_python
python test_bfs.py    # Test BFS
python test_dfs.py    # Test DFS
```

## Using the Frontend

1. Start Python backend: `python app.py`
2. Open in browser: `frontend/public/index.html`
3. Frontend auto-detects backend at port 5000
4. Select algorithm and run search

## API Endpoints

```
GET  http://localhost:5000/api/health
POST http://localhost:5000/api/generate
GET  http://localhost:5000/api/testgrid/1
POST http://localhost:5000/api/search
GET  http://localhost:5000/api/status
```

## Common Issues

| Issue | Solution |
|-------|----------|
| ModuleNotFoundError | `pip install -r requirements.txt` |
| Port 5000 in use | Change port in app.py or kill process |
| Import errors | Make sure you're in backend_python directory |
| Flask not found | `pip install Flask==2.3.0 Flask-CORS==4.0.0` |

## Project Files

```
backend_python/
├── models/          # Data models (Point, Grid, State, Node, Tunnel)
├── search/          # Algorithms (GenericSearch, BFS, DFS)
├── util/            # Test grids and utilities
├── app.py           # Flask server
├── delivery_search.py   # Search coordination
├── test_bfs.py      # BFS tests
├── test_dfs.py      # DFS tests
├── verify_setup.py  # Setup verification
└── requirements.txt # Dependencies
```

## Core Classes

### Point
```python
from models import Point
p = Point(x, y)
```

### GridData
```python
from models import GridData, Point
grid = GridData(width, height)
grid.stores.append(Point(0, 0))
grid.customers.append(Point(3, 3))
grid.traffic[(from_point, to_point)] = cost
```

### Search Algorithms
```python
from search import BreadthFirstSearch, DepthFirstSearch
from models import GridData, Point

grid = GridData(5, 5)
# ... setup grid ...

bfs = BreadthFirstSearch(grid, start_point, target_point)
result = bfs.search()

dfs = DepthFirstSearch(grid, start_point, target_point)
result = dfs.search()
```

## Getting Results

```python
if result:
    path = result.get_path_actions()  # List of actions
    cost = result.path_cost           # Total cost
    depth = result.depth               # Depth in tree
    parent = result.parent             # Parent node
```

## Environment Setup

### Windows
```bash
python --version                        # Check Python
pip install -r requirements.txt         # Install deps
python app.py                          # Run server
```

### macOS/Linux
```bash
python3 --version                      # Check Python
pip3 install -r requirements.txt       # Install deps
python3 app.py                         # Run server
```

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+C` | Stop server |
| `F12` | Open browser console |
| `Ctrl+Shift+K` | Clear console |

## Documentation Files

| File | Purpose |
|------|---------|
| `README.md` | Full documentation |
| `QUICKSTART.md` | 5-minute setup |
| `INSTALLATION.md` | Detailed install |
| `../README_PYTHON.md` | System overview |

## Debugging

### Enable verbose output
Edit `app.py` and add:
```python
print(f"Request: {request.json}")
print(f"Result: {result.to_dict()}")
```

### Check browser console
Open DevTools (F12):
- Network tab: API requests/responses
- Console tab: JavaScript errors
- Application tab: Stored data

### Test detection
In browser console:
```javascript
await apiService.detectBackend()  // Auto-detect
apiService.setBackendUrl(5000)    // Set Python
apiService.setBackendUrl(8080)    // Set Java
```

## Port Configuration

Default ports:
- Python backend: **5000**
- Java backend: **8080**

To change Python port, edit `app.py`:
```python
app.run(host='0.0.0.0', port=5001, debug=True)
```

## Dependencies

```
Flask==2.3.0         # Web framework
Flask-CORS==4.0.0    # CORS support
Werkzeug==2.3.0      # WSGI utilities
```

Install with:
```bash
pip install -r requirements.txt
```

## Test Grids

Pre-defined grids available:
1. **Grid 1**: 5×5, simple, uniform traffic
2. **Grid 2**: 6×6, with obstacles
3. **Grid 3**: 8×8, complex with tunnels

Load with:
```
GET /api/testgrid/1
GET /api/testgrid/2
GET /api/testgrid/3
```

## Performance Stats

Typical execution times:

| Grid | Size | BFS | DFS |
|------|------|-----|-----|
| 1 | 5×5 | 1ms | 1ms |
| 2 | 6×6 | 2-5ms | 2-5ms |
| 3 | 8×8 | 5-10ms | 5-10ms |

## Next Steps

1. Install: `pip install -r requirements.txt`
2. Verify: `python verify_setup.py`
3. Test: `python test_bfs.py`
4. Run: `python app.py`
5. Use: Open `frontend/public/index.html`

## Support

- Full docs: See `README.md` and `INSTALLATION.md`
- Issues: Check browser console (F12)
- Tests: Run `test_bfs.py` and `test_dfs.py`
- Verify: Run `verify_setup.py`

---
**Python Backend v2.0 - Ready to Use!**

