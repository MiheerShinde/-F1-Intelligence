
import requests
import pandas as pd
import streamlit as st

BASE_URL = "https://api.openf1.org/v1"


@st.cache_data(ttl=86400, show_spinner=False)
def fetch_data(endpoint, params):

    response = requests.get(
        f"{BASE_URL}/{endpoint}",
        params=params,
        timeout=60
    )

    if response.status_code == 404:
        return pd.DataFrame()

    response.raise_for_status()

    return pd.DataFrame(response.json())


def get_sessions(year):

    return fetch_data(
        "sessions",
        {
            "year": year,
            "session_name": "Race"
        }
    )


def get_drivers(session_key):

    return fetch_data(
        "drivers",
        {"session_key": session_key}
    )


def get_lap_data(session_key):

    return fetch_data(
        "laps",
        {"session_key": session_key}
    )


def get_race_results(session_key):

    return fetch_data(
        "session_result",
        {"session_key": session_key}
    )


def get_telemetry(session_key, driver_number,
                  start_time, end_time):

    return fetch_data(
        "car_data",
        {
            "session_key": int(session_key),
            "driver_number": int(driver_number),
            "date>": start_time,
            "date<": end_time
        }
    )


def get_location_data(session_key, driver_number,
                      start_time, end_time):

    return fetch_data(
        "location",
        {
            "session_key": int(session_key),
            "driver_number": int(driver_number),
            "date>": start_time,
            "date<": end_time
        }
    )
