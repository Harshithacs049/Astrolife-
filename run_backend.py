# ==============================================================================
# ASTRO HEALTH - BACKEND LAUNCHER
# Executes the FastAPI server on port 8000 with auto-reload
# ==============================================================================

import os
import sys
import subprocess

def main():
    backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend")
    os.chdir(backend_dir)
    print("✦ Starting ASTRO HEALTH FastAPI Backend Server...")
    print("✦ Swagger API Documentation will be available at: http://127.0.0.1:8000/docs")
    print("✦ Telemetry REST Endpoints will be available at: http://127.0.0.1:8000/api/v1/status")
    
    try:
        import uvicorn
        uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
    except ImportError:
        print("Installing required backend packages (fastapi, uvicorn, sqlalchemy, pydantic)...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        import uvicorn
        uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

if __name__ == "__main__":
    main()
