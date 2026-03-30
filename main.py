import os
import time
import logging
import requests
import pandas as pd
from dotenv import load_dotenv


# =========================
# PART 1: DATA CONNECTOR
# =========================


# =========================
# CONFIGURATION
# =========================
# Load environment variables defined in the .env file
load_dotenv() 

# Base URL of the EIA endpoint for nuclear outage data
BASE_URL = "https://api.eia.gov/v2/nuclear-outages/us-nuclear-outages/data/"

# Number of records per request (maximum allowed by the API to optimize downloads)
PAGE_SIZE = 5000

# Number of retries in case of temporary network errors
MAX_RETRIES = 2

# Minimum required fields for a record to be considered valid
REQUIRED_FIELDS = ["period", "capacity", "outage", "percentOutage"]

# =========================
# LOGGING
# =========================
# Configure logging to track execution and errors with timestamps
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

# =========================
# FUNCTIONS
# =========================

def get_api_key():
    """
    Retrieves the API key from environment variables.
    Raises an error if EIA_API_KEY is not configured.
    """
    api_key = os.getenv("EIA_API_KEY")
    
    if not api_key:
        logging.error("API key not found in .env (EIA_API_KEY).")
        raise ValueError("Missing API key")
    
    return api_key


def fetch_page(api_key, offset):
    """
    Sends a GET request to the EIA API for a specific data block (offset).
    Implements retry logic in case of network failures.
    """
    params = {
        "api_key": api_key,
        "frequency": "daily",
        "data[0]": "capacity",
        "data[1]": "outage",
        "data[2]": "percentOutage",
        "sort[0][column]": "period",
        "sort[0][direction]": "desc",
        "offset": offset,
        "length": PAGE_SIZE
    }

    attempt = 0
    while attempt <= MAX_RETRIES:
        try:
            # Request with a 10-second timeout to prevent hanging
            response = requests.get(BASE_URL, params=params, timeout=10)

            # Check for authentication/authorization errors
            if response.status_code in [401, 403]:
                logging.error("Invalid API key or insufficient permissions.")
                raise Exception("Invalid API key")

            # Raise exception for HTTP errors
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            # On network error, wait 2 seconds before retrying
            logging.warning(f"Network error (attempt {attempt + 1}): {e}")
            attempt += 1
            time.sleep(2)

    logging.error("Request failed after multiple attempts.")
    return None


def validate_record(record):
    """
    Validates data integrity by ensuring required fields exist in the record.
    """
    return all(field in record for field in REQUIRED_FIELDS)


def extract_all_data(api_key):
    """
    Controls pagination process. Iterates by increasing the offset until
    no more records are returned or the last page is reached.
    """
    all_data = []
    offset = 0

    while True:
        logging.info(f"Downloading data with offset={offset}")

        json_data = fetch_page(api_key, offset)

        if not json_data:
            logging.warning("Page skipped due to error.")
            offset += PAGE_SIZE
            continue

        # Extract records list from nested JSON structure
        records = json_data.get("response", {}).get("data", [])

        if not records:
            logging.info("No more data available.")
            break

        # Filter valid records using validation function
        valid_records = [r for r in records if validate_record(r)]
        invalid_count = len(records) - len(valid_records)

        if invalid_count > 0:
            logging.warning(f"{invalid_count} invalid records discarded.")

        all_data.extend(valid_records)

        # If fewer records than PAGE_SIZE are returned, it's the last page
        if len(records) < PAGE_SIZE:
            logging.info("Last page reached.")
            break

        offset += PAGE_SIZE

    return all_data


def save_to_parquet(data):
    """
    Converts the list of dictionaries into a Pandas DataFrame,
    normalizes the date format, and exports it as a Parquet file.
    """
    if not data:
        logging.warning("No data to save.")
        return

    df = pd.DataFrame(data)

    # Convert 'period' column to Pandas datetime format
    if "period" in df.columns:
        df["period"] = pd.to_datetime(df["period"], errors="coerce")

    # Output file path
    output_file = "data/nuclear_outages.parquet"
    df.to_parquet(output_file, index=False)

    logging.info(f"Data saved to {output_file}")


# =========================
# MAIN 
# =========================

def main():
    """
    Orchestrates the full pipeline: authentication -> extraction -> storage.
    """
    try:
        logging.info("---- Starting Nuclear Outages pipeline ----")

        # 1. Get API credentials
        api_key = get_api_key()

        # Informational debug log
        logging.info(f"API key detected: {'Yes' if api_key else 'No'}")

        # 2. Extract all paginated data
        data = extract_all_data(api_key)

        logging.info(f"Total records retrieved: {len(data)}")

        # 3. Save results
        save_to_parquet(data)

        logging.info("Pipeline completed successfully")

    except Exception as e:
        # Catch critical errors that stop execution
        logging.error(f"Critical pipeline error: {e}")


if __name__ == "__main__":
    # Run main function if script is executed directly
    main()