from workflow.tool.utils import get_file_path
from workflow.payloader import Payload
import pandas as pd
import httpx
from config import API_BASEURL
from time import sleep


def save_data(payload: Payload) -> tuple[list, str]:
    path = get_file_path(suffix=".csv")

    # Get the data
    fetch_data(payload, path)

    # Import the data
    df = pd.read_csv(path)

    # Check for issues
    issues = []
    if df.empty:
        issues.append("Empty dataset")
    if df.isnull().any().any():
        issues.append("Null values found")
    if df.duplicated().any():
        issues.append("Duplicate rows found")

    if issues:
        print("❌ Data issues found: " + ", ".join(issues))
    else:
        print("✅ Data is clean and ready for use.")

    return (payload.indicators, path)


def fetch_data(payload: Payload, path: str) -> None:
    client = httpx.Client(base_url=API_BASEURL)

    for _ in range(3):
        response = client.post("/query", json=payload.model_dump())
        print(f"Fetching data... Status code: {response.status_code}")
        if response.status_code == 200:
            with open(path, "w", encoding="utf-8") as file:
                file.write(response.text)
            print("✅ Data successfully retrieved and saved to file.")
            return None
        sleep(1)

    response.raise_for_status()
