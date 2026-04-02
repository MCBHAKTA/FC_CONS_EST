import streamlit as st
import pandas as pd
import altair as alt
from dataclasses import dataclass

# -----------------------------
# MODEL
# -----------------------------

@dataclass
class StadiumInput:
    capacity: int
    matches_per_year: int
    kwh_per_match: float
    base_load_kwh: float
    pitch_kwh: float
    co2_factor: float
    renewable_offset: float = 0.0


def calculate_energy(data: StadiumInput) -> dict:
    match_energy = data.matches_per_year * data.kwh_per_match
    total_energy = match_energy + data.base_load_kwh + data.pitch_kwh
    
    net_energy = total_energy * (1 - data.renewable_offset)
    co2_tonnes = (net_energy * data.co2_factor) / 1000

    return {
        "match_energy": match_energy,
        "base_load": data.base_load_kwh,
        "pitch": data.pitch_kwh,
        "total_kwh": total_energy,
        "net_kwh": net_energy,
        "co2_tonnes": co2_tonnes,
        "kwh_per_seat": total_energy / data.capacity
    }

# -----------------------------
# UI CONFIG
# -----------------------------

st.set_page_config(page_title="Stadium Energy Model", layout="wide")

st.title("⚡ Football Stadium Energy & CO₂ Model")

st.markdown("""
### 📘 About this model
This tool estimates stadium energy consumption using **engineering assumptions + industry benchmarks**.

It is designed for scenarios where **real metered data is unavailable** (common outside top-tier clubs).

---

### 🔍 Key Assumptions
- Matchday energy is a small portion of annual total (~10–20%)
- Base load includes offices, concourses, standby systems
- Pitch systems include grow lights, irrigation, heating
- CO₂ is calculated using grid emission factors

---
""")

# -----------------------------
# SIDEBAR INPUTS
# -----------------------------

st.sidebar.header("⚙️ Scenario Inputs")

capacity = st.sidebar.number_input("Capacity", value=29000)
matches = st.sidebar.number_input("Matches per year", value=30)
kwh_match = st.sidebar.number_input("kWh per match", value=15000)
base_load = st.sidebar.number_input("Base load (kWh/year)", value=3_000_000)
pitch = st.sidebar.number_input("Pitch systems (kWh/year)", value=1_000_000)
co2 = st.sidebar.number_input("CO₂ factor (kg/kWh)", value=0.233)
renewables = st.sidebar.slider("Renewable offset (%)", 0, 100, 0) / 100

# -----------------------------
# CURRENT SCENARIO
# -----------------------------

current_input = StadiumInput(
    capacity=capacity,
    matches_per_year=matches,
    kwh_per_match=kwh_match,
    base_load_kwh=base_load,
    pitch_kwh=pitch,
    co2_factor=co2,
    renewable_offset=renewables
)

current = calculate_energy(current_input)

# -----------------------------
# FUTURE SCENARIO (PRESET)
# -----------------------------

future = calculate_energy(StadiumInput(
    capacity=62000,
    matches_per_year=30,
    kwh_per_match=25000,
    base_load_kwh=5_000_000,
    pitch_kwh=1_000_000,
    co2_factor=0.12,
    renewable_offset=0.3
))

# -----------------------------
# METRICS
# -----------------------------

st.subheader("📊 Key Metrics")

col1, col2, col3 = st.columns(3)

col1.metric("Total Energy (GWh)", f"{current['total_kwh']/1e6:.2f}")
col2.metric("CO₂ Emissions (tonnes)", f"{current['co2_tonnes']:.0f}")
col3.metric("Energy per Seat (kWh)", f"{current['kwh_per_seat']:.1f}")

st.markdown("""
### 🧠 Interpretation
- **Energy per seat** is a key efficiency metric
- Lower CO₂ with higher capacity = better design
- Renewable offset directly reduces emissions
""")

# -----------------------------
# ENERGY BREAKDOWN CHART
# -----------------------------

st.subheader("🔌 Energy Breakdown")

breakdown_df = pd.DataFrame({
    "Component": ["Matchday", "Base Load", "Pitch Systems"],
    "Energy (kWh)": [
        current["match_energy"],
        current["base_load"],
        current["pitch"]
    ]
})

chart = alt.Chart(breakdown_df).mark_bar().encode(
    x="Component",
    y="Energy (kWh)",
    tooltip=["Component", "Energy (kWh)"]
)

st.altair_chart(chart, use_container_width=True)

st.markdown("""
### 📌 Insight
- Base load dominates total consumption
- Matchday energy is often **overestimated** in naive models
""")

# -----------------------------
# CURRENT VS FUTURE COMPARISON
# -----------------------------

st.subheader("⚖️ Current vs Future Stadium")

comparison_df = pd.DataFrame({
    "Scenario": ["Current", "Future"],
    "Energy (GWh)": [current["total_kwh"]/1e6, future["total_kwh"]/1e6],
    "CO2 (tonnes)": [current["co2_tonnes"], future["co2_tonnes"]]
})

energy_chart = alt.Chart(comparison_df).mark_bar().encode(
    x="Scenario",
    y="Energy (GWh)",
    tooltip=["Scenario", "Energy (GWh)"]
)

co2_chart = alt.Chart(comparison_df).mark_bar().encode(
    x="Scenario",
    y="CO2 (tonnes)",
    tooltip=["Scenario", "CO2 (tonnes)"]
)

colA, colB = st.columns(2)
colA.altair_chart(energy_chart, use_container_width=True)
colB.altair_chart(co2_chart, use_container_width=True)

st.markdown("""
### 🧠 Key Insight
Even though total energy increases in a larger stadium:
- Efficiency per seat improves significantly
- CO₂ can decrease due to renewables and better systems

This is the core argument for modern stadium redevelopment.
""")

# -----------------------------
# EFFICIENCY COMPARISON
# -----------------------------

st.subheader("📉 Efficiency Comparison")

metric_df = pd.DataFrame({
    "Scenario": ["Current", "Future"],
    "kWh per Seat": [current["kwh_per_seat"], future["kwh_per_seat"]]
})

metric_chart = alt.Chart(metric_df).mark_bar().encode(
    x="Scenario",
    y="kWh per Seat",
    tooltip=["Scenario", "kWh per Seat"]
)

st.altair_chart(metric_chart, use_container_width=True)

st.markdown("""
### 🎯 Final Takeaway
- Absolute energy ↑ (bigger stadium)
- Relative efficiency ↑↑
- Emissions ↓ (if renewables used)

👉 This is how clubs justify large-scale redevelopment projects.
""")
