import tempfile
import os

# API configuration
API_BASEURL = "http://127.0.0.1:8000/query"

# Plotting configuration
PLOT_API_ENDPOINT = "http://127.0.0.1:8001/plot/"
PLOT_FOLDER = tempfile.gettempdir() + "/plots"
if not os.path.exists(PLOT_FOLDER):
    os.makedirs(PLOT_FOLDER)
