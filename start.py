import subprocess
import sys
import time
import os

print("Starting FastAPI Backend on port 8000...")
backend_cmd = [sys.executable, "-m", "uvicorn", "app.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
backend = subprocess.Popen(backend_cmd)

# Give uvicorn a moment to start and bind port
time.sleep(2)

print("Starting Streamlit Frontend on port 8501...")
frontend_cmd = [sys.executable, "-m", "streamlit", "run", "frontend/streamlit_app.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
frontend = subprocess.Popen(frontend_cmd)

try:
    while True:
        time.sleep(1)
        # Check if either process died
        if backend.poll() is not None:
            print("Backend stopped unexpectedly! Exiting...")
            frontend.terminate()
            sys.exit(1)
        if frontend.poll() is not None:
            print("Frontend stopped unexpectedly! Exiting...")
            backend.terminate()
            sys.exit(1)
except KeyboardInterrupt:
    print("Convene Boardroom terminated by user. Shutting down services...")
    backend.terminate()
    frontend.terminate()
