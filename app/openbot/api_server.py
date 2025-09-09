import subprocess
from api import main
import uvicorn


if __name__ == "__main__":
    # Ensure that there are not any other fastapi servers running
    subprocess.run(["pkill", "-f", "uvicorn"])
    # Start the FastAPI server
    uvicorn.run(main.app, host="127.0.0.1", port=8000, log_level="info")
