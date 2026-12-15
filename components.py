
import streamlit as st
import re
from html import escape
from pathlib import Path


def load_css():

    css_path = Path(__file__).parent / "styles.css"

    if css_path.exists():

        css = css_path.read_text(encoding="utf-8")

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )


def render_header():

    st.markdown("""
        <div class="hero-banner">
            <div class="hero-title">
                🏎️ F1 INTELLIGENCE
            </div>
            <div class="hero-subtitle">
                FORMULA 1 RACING ANALYTICS PLATFORM
                <br><br>
                Driver Analytics · Historical Telemetry
                · Circuit Visualization
            </div>
        </div>
    """, unsafe_allow_html=True)



def render_driver_card(driver):

    name = escape(str(
        driver.get("full_name", "Unknown")
    ))

    team = escape(str(
        driver.get("team_name", "Unknown")
    ))

    number = escape(str(
        driver.get("driver_number", "")
    ))

    acronym = escape(str(
        driver.get("name_acronym", "")
    ))

    color = str(
        driver.get("team_colour", "E10600")
    ).strip().lstrip("#")

    if not re.fullmatch(r"[0-9A-Fa-f]{6}", color):
        color = "E10600"

    html = f"""
<div class="driver-card" style="border-top: 4px solid #{color};">
<div class="driver-number" style="color: #{color};">{number}</div>
<div class="driver-name">{name}</div>
<div class="driver-team">{team} | {acronym}</div>
</div>
"""

    st.markdown(html, unsafe_allow_html=True)



def render_footer():

    st.markdown("""
        <div class="dashboard-footer">
            F1 Intelligence | Racing Analytics Platform
            <br>
            Powered by OpenF1, Python, Streamlit & Plotly
            <br>
            Independent educational project.
            Not affiliated with Formula 1.
        </div>
    """, unsafe_allow_html=True)
