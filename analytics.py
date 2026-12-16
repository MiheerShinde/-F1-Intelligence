
import pandas as pd


def get_driver_laps(laps, driver_number):

    if laps.empty:
        return pd.DataFrame()

    data = laps[
        laps["driver_number"] == driver_number
    ].copy()

    data = data.dropna(subset=["lap_duration"])

    data = data[data["lap_duration"] > 0]

    if "is_pit_out_lap" in data.columns:
        data = data[data["is_pit_out_lap"] != True]

    data = data.rename(columns={
        "lap_number": "LapNumber",
        "lap_duration": "LapTimeSeconds"
    })

    return data.sort_values("LapNumber")


def calculate_driver_stats(laps):

    if laps.empty:
        return None

    return {
        "fastest_lap": laps["LapTimeSeconds"].min(),
        "average_lap": laps["LapTimeSeconds"].mean(),
        "slowest_lap": laps["LapTimeSeconds"].max(),
        "consistency": laps["LapTimeSeconds"].std(),
        "total_laps": len(laps)
    }


def format_lap_time(seconds):

    if pd.isna(seconds):
        return "N/A"

    minutes = int(seconds // 60)
    remaining = seconds % 60

    return f"{minutes}:{remaining:06.3f}"


def calculate_lap_delta(laps1, laps2):

    comparison = pd.merge(
        laps1[["LapNumber", "LapTimeSeconds"]],
        laps2[["LapNumber", "LapTimeSeconds"]],
        on="LapNumber",
        suffixes=("_D1", "_D2")
    )

    comparison["Delta"] = (
        comparison["LapTimeSeconds_D1"]
        - comparison["LapTimeSeconds_D2"]
    )

    return comparison


def get_fastest_lap_window(laps):

    if laps.empty:
        return None, None

    valid = laps.dropna(
        subset=["LapTimeSeconds", "date_start"]
    )

    if valid.empty:
        return None, None

    fastest = valid.loc[
        valid["LapTimeSeconds"].idxmin()
    ]

    # Corrected timestamp conversion
    start = pd.to_datetime(
        fastest["date_start"],
        format="ISO8601",
        utc=True,
        errors="coerce"
    )

    if pd.isna(start):
        return None, None

    end = start + pd.to_timedelta(
        fastest["LapTimeSeconds"],
        unit="s"
    )

    return start.isoformat(), end.isoformat()


def process_telemetry(data):

    if data.empty:
        return data

    data = data.copy()

    data["date"] = pd.to_datetime(
        data["date"],
        format="ISO8601",
        utc=True,
        errors="coerce"
    )

    data = data.dropna(subset=["date"])

    if data.empty:
        return data

    data = data.sort_values("date")

    data["ElapsedTime"] = (
        data["date"] - data["date"].iloc[0]
    ).dt.total_seconds()

    return data


def merge_location_speed(location, telemetry):

    if location.empty or telemetry.empty:
        return pd.DataFrame()

    location = location.copy()
    telemetry = telemetry.copy()

    # Convert location timestamps
    location["date"] = pd.to_datetime(
        location["date"],
        format="ISO8601",
        utc=True,
        errors="coerce"
    )

    # Convert telemetry timestamps
    telemetry["date"] = pd.to_datetime(
        telemetry["date"],
        format="ISO8601",
        utc=True,
        errors="coerce"
    )

    # Remove missing values
    location = location.dropna(
        subset=["date", "x", "y"]
    )

    telemetry = telemetry.dropna(
        subset=["date", "speed"]
    )

    if location.empty or telemetry.empty:
        return pd.DataFrame()

    # Sort by timestamp
    location = location.sort_values("date")
    telemetry = telemetry.sort_values("date")

    # Match location with recorded speed
    merged = pd.merge_asof(
        location,
        telemetry[["date", "speed"]],
        on="date",
        direction="nearest",
        tolerance=pd.Timedelta("500ms")
    )

    merged = merged.dropna(subset=["speed"])

    return merged
