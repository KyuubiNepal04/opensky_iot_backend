#print("Hello World! This is the OpenSky IoT project.")

import sys

import urllib.request
import urllib.parse
import json
import csv
import time
from datetime import datetime

# ----------------------------
# CONFIGURATION
# ----------------------------

BASE_URL = "https://opensky-network.org/api/states/all"

# Perak, Malaysia bounding box
PARAMS = {
    "lamin": 3.5,
    "lamax": 6.5,
    "lomin": 99.0,
    "lomax": 102.0
}

FETCH_INTERVAL = 30  # seconds
CSV_FILE = "flight_data.csv"

# ----------------------------
# INITIALIZE CSV FILE
# ----------------------------

def init_csv():
    try:
        with open(CSV_FILE, mode="a", newline="") as file:
            writer = csv.writer(file)
            if file.tell() == 0:
                writer.writerow([
                    "timestamp",
                    "icao24",
                    "callsign",
                    "latitude",
                    "longitude",
                    "altitude"
                ])
    except Exception as e:
        print("CSV init error:", e)

# ----------------------------
# FETCH DATA FROM OPENSKY
# ----------------------------

# def fetch_flight_data():
#     try:
#         query_string = urllib.parse.urlencode(PARAMS)
#         url = f"{BASE_URL}?{query_string}"

#         with urllib.request.urlopen(url, timeout=15) as response:
#             if response.status != 200:
#                 print("API error:", response.status)
#                 return []

#             raw_data = response.read().decode("utf-8")
#             data = json.loads(raw_data)
#             return data.get("states", [])

#     except Exception as e:
#         print("Connection error:", e)
#         return []

def fetch_flight_data():
    try:
        query_string = urllib.parse.urlencode(PARAMS)
        url = f"{BASE_URL}?{query_string}"

        with urllib.request.urlopen(url, timeout=15) as response:
            if response.status != 200:
                print("API error:", response.status)
                return []   # ALWAYS return a list

            raw_data = response.read().decode("utf-8")
            data = json.loads(raw_data)

            states = data.get("states")
            if states is None:
                return []   # OpenSky sometimes returns null

            return states

    except Exception as e:
        print("Connection error:", e, flush=True)
        return []           # NEVER return None


# SAVE DATA TO CSV


def save_to_csv(states):
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

    with open(CSV_FILE, mode="a", newline="") as file:
        writer = csv.writer(file)

        for state in states:
            try:
                icao24 = state[0]
                callsign = state[1].strip() if state[1] else "N/A"
                longitude = state[5]
                latitude = state[6]
                altitude = state[7]

                # Skip invalid location data
                if latitude is None or longitude is None:
                    continue

                writer.writerow([
                    timestamp,
                    icao24,
                    callsign,
                    latitude,
                    longitude,
                    altitude
                ])

            except Exception as e:
                print("Data processing error:", e)

# ----------------------------
# MAIN LOOP
# ----------------------------

# def main():
#     print("Starting OpenSky data collection (stdlib only)...")
#     init_csv()

#     while True:
#         print("Fetching data at", datetime.utcnow())
#         states = fetch_flight_data()
#         save_to_csv(states)
#         time.sleep(FETCH_INTERVAL)

def main():
    print("Starting OpenSky data collection (stdlib only)...")
    init_csv()

    while True:
        print("Fetching data at", datetime.utcnow(), flush=True)
        states = fetch_flight_data()

        if not states:
            print("No aircraft data received.", flush=True)
        else:
            save_to_csv(states)

        time.sleep(FETCH_INTERVAL)

# ----------------------------
# ENTRY POINT
# ----------------------------

if __name__ == "__main__":
    main()

