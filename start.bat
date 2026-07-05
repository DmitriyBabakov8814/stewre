@echo off
echo Starting Zitar local mirror at http://localhost:8765/
echo Press Ctrl+C to stop.
start http://localhost:8765/
python -m http.server 8765
