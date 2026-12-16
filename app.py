
import streamlit as st

from data_loader import (
    get_sessions,
    get_drivers,
    get_lap_data,
    get_race_results
)

from analytics import (
    get_driver_laps,
    calculate_driver_stats,
    format_lap_time,
    calculate_lap_delta
)

from visualizations import (
    plot_lap_comparison,
    plot_lap_delta
)

from data_loader import get_telemetry

from analytics import (
    get_fastest_lap_window,
    process_telemetry
)

from visualizations import plot_telemetry


from data_loader import get_location_data
from analytics import merge_location_speed
from visualizations import plot_circuit_heatmap


from components import (
    load_css,
    render_header,
    render_driver_card,
    render_footer
)

from ml_dashboard import render_ml_dashboard


st.set_page_config(
    page_title="F1 Intelligence",
    page_icon="🏎️",
    layout="wide"
)

load_css()
render_header()

# SIDEBAR


st.sidebar.title("🏁 F1 INTELLIGENCE")

st.sidebar.caption(
    "RACING ANALYTICS PLATFORM"
)

st.sidebar.divider()

st.sidebar.header("Race Configuration")


year = st.sidebar.selectbox(
    "Select Season",
    [2025, 2024, 2023]
)

try:
    sessions = get_sessions(year)
except Exception as e:
    st.error(f"Unable to retrieve sessions: {e}")
    st.stop()

if sessions.empty:
    st.warning("No sessions available.")
    st.stop()

sessions = sessions.sort_values("date_start")

race = st.sidebar.selectbox(
    "Select Grand Prix",
    sessions["session_key"].tolist(),
    format_func=lambda key: sessions.loc[
        sessions["session_key"] == key,
        "country_name"
    ].iloc[0]
)

session_key = int(race)

if st.sidebar.button("Load F1 Data"):

    try:
        with st.spinner("Fetching F1 race data..."):

            drivers = get_drivers(session_key)
            laps = get_lap_data(session_key)
            results = get_race_results(session_key)

            st.session_state["race_data"] = {
                "drivers": drivers,
                "laps": laps,
                "results": results,
                "session_key": session_key
            }

    except Exception as e:
        st.error(f"API Error: {e}")

if "race_data" not in st.session_state:
    st.info("Select a Grand Prix and click Load F1 Data.")
    st.stop()

data = st.session_state["race_data"]

if data["session_key"] != session_key:
    st.info("Click Load F1 Data to load the selected race.")
    st.stop()

drivers = data["drivers"]
laps = data["laps"]
results = data["results"]

if drivers.empty or laps.empty:
    st.warning("Insufficient race data.")
    st.stop()

st.success("F1 data loaded successfully!")

# RACE OVERVIEW

st.header("Race Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Drivers", len(drivers))
col2.metric("Lap Records", len(laps))
col3.metric("Teams", drivers["team_name"].nunique())


tab1, tab2, tab3, tab4 = st.tabs([
    "🏆 Race Results",
    "👥 Drivers",
    "📊 Driver Comparison",
    "🧠 ML Analytics"
])


with tab1:

    st.subheader("Race Results")

    if not results.empty:
        st.dataframe(results, hide_index=True)
    else:
        st.info("Race results unavailable.")

with tab2:

    st.subheader("Driver Information")

    st.dataframe(
        drivers[[
            "driver_number",
            "full_name",
            "name_acronym",
            "team_name"
        ]],
        hide_index=True
    )

with tab3:

    st.header("Driver Performance Comparison")

    driver_map = dict(zip(
        drivers["driver_number"],
        drivers["full_name"]
    ))

    numbers = list(driver_map.keys())

    if len(numbers) < 2:
        st.warning("Not enough drivers.")
        st.stop()

    col1, col2 = st.columns(2)

    driver1 = col1.selectbox(
        "First Driver",
        numbers,
        format_func=lambda x: driver_map[x],
        index=0
    )

    driver2 = col2.selectbox(
        "Second Driver",
        numbers,
        format_func=lambda x: driver_map[x],
        index=1
    )

    if driver1 == driver2:
        st.warning("Select two different drivers.")
        st.stop()
        

    profile1 = drivers[
        drivers["driver_number"] == driver1
    ].iloc[0]

    profile2 = drivers[
        drivers["driver_number"] == driver2
    ].iloc[0]

    card1, card2 = st.columns(2)

    with card1:
        render_driver_card(profile1)

    with card2:
        render_driver_card(profile2)

    laps1 = get_driver_laps(laps, driver1)
    laps2 = get_driver_laps(laps, driver2)


    laps1 = get_driver_laps(laps, driver1)
    laps2 = get_driver_laps(laps, driver2)

    stats1 = calculate_driver_stats(laps1)
    stats2 = calculate_driver_stats(laps2)

    if stats1 is None or stats2 is None:
        st.warning("Insufficient lap data.")
        st.stop()

    col1, col2 = st.columns(2)

    for col, number, stats in [
        (col1, driver1, stats1),
        (col2, driver2, stats2)
    ]:

        with col:

            st.subheader(driver_map[number])

            st.metric(
                "Fastest Lap",
                format_lap_time(stats["fastest_lap"])
            )

            st.metric(
                "Average Lap",
                format_lap_time(stats["average_lap"])
            )

            st.metric(
                "Consistency",
                f'{stats["consistency"]:.3f} s'
            )

            st.metric(
                "Analyzed Laps",
                stats["total_laps"]
            )

    st.plotly_chart(
        plot_lap_comparison(
            laps1,
            laps2,
            driver_map[driver1],
            driver_map[driver2]
        )
    )

    comparison = calculate_lap_delta(laps1, laps2)

    if not comparison.empty:

        st.plotly_chart(
            plot_lap_delta(
                comparison,
                driver_map[driver1],
                driver_map[driver2]
            )
        )


# PHASE 4 - TELEMETRY ANALYSIS

st.divider()

st.header("📡 Historical Telemetry Analysis")

st.caption(
    "Explore recorded sensor data from "
    "the selected drivers' fastest valid laps."
)

if st.button("Load Telemetry Data"):

    try:

        with st.spinner("Downloading telemetry..."):

            start1, end1 = get_fastest_lap_window(laps1)
            start2, end2 = get_fastest_lap_window(laps2)

            if start1 is None or start2 is None:

                st.warning("Lap timestamps unavailable.")

            else:

                telemetry1 = get_telemetry(
                    session_key,
                    driver1,
                    start1,
                    end1
                )

                telemetry2 = get_telemetry(
                    session_key,
                    driver2,
                    start2,
                    end2
                )

                telemetry1 = process_telemetry(
                    telemetry1
                )

                telemetry2 = process_telemetry(
                    telemetry2
                )

                if telemetry1.empty or telemetry2.empty:

                    st.warning(
                        "Telemetry data unavailable."
                    )

                else:

                    st.session_state["telemetry"] = {
                        "key": (
                            session_key,
                            driver1,
                            driver2
                        ),
                        "data1": telemetry1,
                        "data2": telemetry2
                    }

    except Exception as e:

        st.error(f"Telemetry Error: {e}")


saved = st.session_state.get("telemetry")

if saved and saved["key"] == (
    session_key, driver1, driver2
):

    telemetry1 = saved["data1"]
    telemetry2 = saved["data2"]

    st.success("Telemetry loaded successfully!")

    st.plotly_chart(
        plot_telemetry(
            telemetry1,
            telemetry2,
            driver_map[driver1],
            driver_map[driver2]
        )
    )

    with st.expander("View Raw Telemetry Data"):

        st.subheader(driver_map[driver1])
        st.dataframe(telemetry1, hide_index=True)

        st.subheader(driver_map[driver2])
        st.dataframe(telemetry2, hide_index=True)


# PHASE 5 - CIRCUIT HEATMAP

st.divider()
st.header("🗺️ Circuit Speed Heatmap")

st.caption(
    "Visualize historical recorded speeds "
    "across the selected circuit."
)

current_key = (
    session_key,
    driver1,
    driver2
)

saved_telemetry = st.session_state.get(
    "telemetry"
)

if (
    saved_telemetry
    and saved_telemetry["key"] == current_key
):

    if st.button("Generate Circuit Heatmap"):

        try:

            with st.spinner(
                "Reconstructing circuit..."
            ):

                start1, end1 = (
                    get_fastest_lap_window(laps1)
                )

                start2, end2 = (
                    get_fastest_lap_window(laps2)
                )

                if start1 is None or start2 is None:
                    st.warning(
                        "Lap timestamps unavailable."
                    )
                    st.stop()

                location1 = get_location_data(
                    session_key,
                    driver1,
                    start1,
                    end1
                )

                location2 = get_location_data(
                    session_key,
                    driver2,
                    start2,
                    end2
                )

                circuit1 = merge_location_speed(
                    location1,
                    saved_telemetry["data1"]
                )

                circuit2 = merge_location_speed(
                    location2,
                    saved_telemetry["data2"]
                )

                if circuit1.empty or circuit2.empty:

                    st.warning(
                        "Insufficient location data."
                    )

                else:

                    st.session_state["circuit"] = {
                        "key": current_key,
                        "data1": circuit1,
                        "data2": circuit2
                    }

        except Exception as e:

            st.error(f"Circuit Error: {e}")

    saved_circuit = st.session_state.get(
        "circuit"
    )

    if (
        saved_circuit
        and saved_circuit["key"] == current_key
    ):

        circuit1 = saved_circuit["data1"]
        circuit2 = saved_circuit["data2"]

        speed_min = min(
            circuit1["speed"].min(),
            circuit2["speed"].min()
        )

        speed_max = max(
            circuit1["speed"].max(),
            circuit2["speed"].max()
        )

        st.success(
            "Circuit reconstructed successfully!"
        )

        col1, col2 = st.columns(2)

        with col1:

            st.plotly_chart(
                plot_circuit_heatmap(
                    circuit1,
                    driver_map[driver1],
                    speed_min,
                    speed_max
                ),
                key="circuit_driver1"
            )

        with col2:

            st.plotly_chart(
                plot_circuit_heatmap(
                    circuit2,
                    driver_map[driver2],
                    speed_min,
                    speed_max
                ),
                key="circuit_driver2"
            )

        with st.expander("View Circuit Dataset"):

            st.subheader(driver_map[driver1])

            st.dataframe(
                circuit1[["x", "y", "speed"]],
                hide_index=True
            )

            st.subheader(driver_map[driver2])

            st.dataframe(
                circuit2[["x", "y", "speed"]],
                hide_index=True
            )

else:

    st.info(
        "Load telemetry data before "
        "generating the circuit heatmap."
    )

render_footer()

