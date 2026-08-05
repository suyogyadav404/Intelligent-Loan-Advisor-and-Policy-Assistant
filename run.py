
import os
import subprocess
import sys
import time
from pathlib import Path

import requests

ROOT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ROOT_DIR / "backend"
FRONTEND_DIR = ROOT_DIR / "frontend"

API_HOST = os.environ.get("API_HOST", "0.0.0.0")
API_PORT = os.environ.get("API_PORT", "8000")
HEALTH_URL = f"http://localhost:{API_PORT}/health"
STARTUP_TIMEOUT_SECONDS = 60


def wait_for_backend(timeout: int) -> bool:
    """Poll the backend's /health endpoint until it responds or we time out"""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            resp = requests.get(HEALTH_URL, timeout=2)
            if resp.status_code == 200:
                return True
        except requests.exceptions.RequestException:
            pass
        time.sleep(1)
    return False


def main():
    if not (BACKEND_DIR / "__init__.py").exists():
        print(f"ERROR: {BACKEND_DIR / '__init__.py'} not found. "
              "The restructured backend needs backend/__init__.py to be "
              "importable as a package (required for relative imports like "
              "'from .config import settings' to work).")
        sys.exit(1)

    print(f"Starting backend (uvicorn, package mode) from {ROOT_DIR} ...")
    backend_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.api:app",
         "--host", API_HOST, "--port", API_PORT],
        cwd=str(ROOT_DIR),  # must be project root, NOT backend/, for backend.api to resolve
    )

    try:
        print(f"Waiting for backend to become healthy at {HEALTH_URL} ...")
        if not wait_for_backend(STARTUP_TIMEOUT_SECONDS):
            print(f"Backend did not become healthy within {STARTUP_TIMEOUT_SECONDS}s. "
                  "Check the backend logs above for errors.")
            backend_process.terminate()
            sys.exit(1)

        print("Backend is healthy. Starting frontend (Streamlit) ...")
        env = os.environ.copy()
        env.setdefault("LOAN_ADVISOR_API_URL", f"http://localhost:{API_PORT}")

        frontend_process = subprocess.Popen(
            ["streamlit", "run", "app.py"],
            cwd=str(FRONTEND_DIR),
            env=env,
        )

        # Block here until the frontend exits (e.g. user presses Ctrl+C in this terminal)
        frontend_process.wait()

    except KeyboardInterrupt:
        print("\nShutting down ...")
    finally:
        backend_process.terminate()
        try:
            backend_process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            backend_process.kill()
        print("Backend stopped.")


if __name__ == "__main__":
    main()
