import os
import sys
from pathlib import Path

import pandas as pd
from tqdm import tqdm

# Environment variables
data_folder = os.getenv("DATA_FOLDER")
if data_folder is None:
    print("Missing 'DATA_FOLDER' environment variable")
    sys.exit(1)
output_folder = os.getenv("OUTPUT_FOLDER")
if output_folder is None:
    print("Missing 'OUTPUT_FOLDER' environment variable")
    sys.exit(1)

# Folders
aemo_folder_path = Path(data_folder) / "aemo"
bom_folder_path = Path(data_folder) / "bom"
output_folder_path = Path(output_folder)

# DataFrame output type
data_frame_type = {
    "timestamp": pd.Series(dtype="datetime64[ns]"),
    "temperature_min": pd.Series(dtype="float"),
    "temperature_max": pd.Series(dtype="float"),
    "humidity_min": pd.Series(dtype="int"),
    "humidity_max": pd.Series(dtype="int"),
    "solar_radiation": pd.Series(dtype="float"),
    "demand": pd.Series(dtype="float"),
    "price": pd.Series(dtype="float"),
}

# Regions
nsw = pd.DataFrame(data_frame_type)
qld = pd.DataFrame(data_frame_type)
sa = pd.DataFrame(data_frame_type)
tas = pd.DataFrame(data_frame_type)
vic = pd.DataFrame(data_frame_type)

# BOM weather stations
sydney_airport_amo = {}
brisbane_aero = {}
adelaide_airport = {}
hobart_airport = {}
melbourne_airport = {}


# Fill weather station data for each day
for file in tqdm(bom_folder_path.iterdir()):
    csv = pd.read_csv(file, skiprows=12, encoding="cp1252")

    for _, row in tqdm(csv.iterrows()):
        if row.iloc[0] == "Totals:":
            break

        date = pd.to_datetime(row.iloc[1], dayfirst=True)
        temperature_min = float(row.iloc[6])
        temperature_max = float(row.iloc[5])
        humidity_min = int(row.iloc[8])
        humidity_max = int(row.iloc[7])
        solar_radiation = float(row.iloc[10])

        data = {
            "temperature_min": temperature_min,
            "temperature_max": temperature_max,
            "humidity_min": humidity_min,
            "humidity_max": humidity_max,
            "solar_radiation": solar_radiation,
        }

        if file.stem.startswith("sydney_airport_amo"):
            sydney_airport_amo[date] = data
        elif file.stem.startswith("brisbane_aero"):
            brisbane_aero[date] = data
        elif file.stem.startswith("adelaide_airport"):
            adelaide_airport[date] = data
        elif file.stem.startswith("hobart_airport"):
            hobart_airport[date] = data
        elif file.stem.startswith("melbourne_airport"):
            melbourne_airport[date] = data
        else:
            print("Unknown weather station: " + file.stem)


# Aggregate data for each region DataFrame
for file in tqdm(aemo_folder_path.iterdir()):
    csv = pd.read_csv(file, parse_dates=["SETTLEMENTDATE"])

    for _, row in csv.iterrows():
        timestamp = row.loc["SETTLEMENTDATE"]
        demand = row.loc["TOTALDEMAND"]
        price = row.loc["RRP"]

        date = timestamp.normalize()

        if file.stem.endswith("NSW1"):
            weather = sydney_airport_amo[date]
            temperature_min = weather["temperature_min"]
            temperature_max = weather["temperature_max"]
            humidity_min = weather["humidity_min"]
            humidity_max = weather["humidity_max"]
            solar_radiation = weather["solar_radiation"]

            nsw.loc[len(nsw)] = [
                timestamp,
                temperature_min,
                temperature_max,
                humidity_min,
                humidity_max,
                solar_radiation,
                demand,
                price,
            ]
        elif file.stem.endswith("QLD1"):
            weather = brisbane_aero[date]
            temperature_min = weather["temperature_min"]
            temperature_max = weather["temperature_max"]
            humidity_min = weather["humidity_min"]
            humidity_max = weather["humidity_max"]
            solar_radiation = weather["solar_radiation"]

            qld.loc[len(qld)] = [
                timestamp,
                temperature_min,
                temperature_max,
                humidity_min,
                humidity_max,
                solar_radiation,
                demand,
                price,
            ]
        elif file.stem.endswith("SA1"):
            weather = adelaide_airport[date]
            temperature_min = weather["temperature_min"]
            temperature_max = weather["temperature_max"]
            humidity_min = weather["humidity_min"]
            humidity_max = weather["humidity_max"]
            solar_radiation = weather["solar_radiation"]

            sa.loc[len(sa)] = [
                timestamp,
                temperature_min,
                temperature_max,
                humidity_min,
                humidity_max,
                solar_radiation,
                demand,
                price,
            ]
        elif file.stem.endswith("TAS1"):
            weather = hobart_airport[date]
            temperature_min = weather["temperature_min"]
            temperature_max = weather["temperature_max"]
            humidity_min = weather["humidity_min"]
            humidity_max = weather["humidity_max"]
            solar_radiation = weather["solar_radiation"]

            tas.loc[len(tas)] = [
                timestamp,
                temperature_min,
                temperature_max,
                humidity_min,
                humidity_max,
                solar_radiation,
                demand,
                price,
            ]
        elif file.stem.endswith("VIC1"):
            weather = melbourne_airport[date]
            temperature_min = weather["temperature_min"]
            temperature_max = weather["temperature_max"]
            humidity_min = weather["humidity_min"]
            humidity_max = weather["humidity_max"]
            solar_radiation = weather["solar_radiation"]

            vic.loc[len(vic)] = [
                timestamp,
                temperature_min,
                temperature_max,
                humidity_min,
                humidity_max,
                solar_radiation,
                demand,
                price,
            ]
        else:
            print("Unknown region: " + file.stem)


# Save DataFrame output for each region to output
nsw.to_csv(output_folder_path / "nsw.csv", index=False)
qld.to_csv(output_folder_path / "qld.csv", index=False)
sa.to_csv(output_folder_path / "sa.csv", index=False)
tas.to_csv(output_folder_path / "tas.csv", index=False)
vic.to_csv(output_folder_path / "vic.csv", index=False)

print("Saved data to output folder")
