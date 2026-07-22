"""Streamlit-GUI fuer die Aminwaescher-Basisauslegung (Post-Combustion CO2-Abscheidung, MEA).

Start:
    streamlit run app.py
"""

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

from aminwaescher import ProcessInputs, format_report, run_design

st.set_page_config(page_title="Aminwaescher-Basisauslegung", layout="wide")

st.title("Aminwaescher-Basisauslegung")
st.caption(
    "Kurzverfahren fuer die Konzeptauslegung einer Post-Combustion CO2-Waesche mit "
    "waessrigem MEA. Kein Ersatz fuer rigorose (rate-based) Prozesssimulation."
)

with st.sidebar:
    st.header("Rauchgas")
    flue_gas_flow_nm3_h = st.number_input("Rauchgasstrom [Nm3/h]", min_value=1.0, value=100_000.0, step=1000.0)
    co2_mole_fraction = st.slider("CO2-Molanteil im Rohgas [%]", 1.0, 25.0, 12.0, 0.5) / 100.0
    flue_gas_temperature_c = st.number_input("Gastemperatur Absorbereintritt [C]", value=40.0, step=1.0)
    flue_gas_pressure_bar = st.number_input("Absorberdruck [bar]", value=1.05, step=0.05)
    capture_rate = st.slider("CO2-Abscheidegrad [%]", 50.0, 99.0, 90.0, 1.0) / 100.0

    st.header("Solvent (waessriges MEA)")
    mea_wt_fraction = st.slider("MEA-Konzentration [gew.-%]", 15.0, 40.0, 30.0, 1.0) / 100.0
    lean_loading = st.slider("Beladung mager [mol CO2/mol MEA]", 0.05, 0.35, 0.20, 0.01)
    rich_loading = st.slider("Beladung reich [mol CO2/mol MEA]", 0.30, 0.55, 0.47, 0.01)
    solution_density_kg_m3 = st.number_input("Dichte Waschloesung [kg/m3]", value=1015.0, step=5.0)
    solution_cp_kj_kgK = st.number_input("cp Waschloesung [kJ/(kg*K)]", value=3.6, step=0.1)

    st.header("Absorber")
    equilibrium_slope = st.slider(
        "Gleichgewichtssteigung m [-] (linearisiert, siehe Hinweis)", 0.01, 0.30, 0.05, 0.01
    )
    absorber_htu_m = st.number_input("HTU_OG Absorber [m]", value=0.7, step=0.05)
    absorber_packing_capacity_factor_ms = st.number_input("Csb Absorber [m/s]", value=0.10, step=0.01)
    absorber_flood_fraction = st.slider("Auslegung [% der Flutgeschwindigkeit]", 50, 90, 75, 5) / 100.0

    st.header("Stripper")
    reboiler_temperature_c = st.number_input("Sumpftemperatur Stripper [C]", value=120.0, step=1.0)
    stripper_pressure_bar = st.number_input("Stripper-Druck [bar]", value=1.8, step=0.1)
    cross_exchanger_approach_c = st.number_input("Graedigkeit Kreuz-WT [C]", value=10.0, step=1.0)
    stripping_steam_ratio_kg_kg_co2 = st.slider(
        "Strippdampfverhaeltnis [kg Dampf/kg CO2]", 0.1, 1.0, 0.35, 0.05
    )
    stripper_theoretical_stages = st.number_input("theoretische Stufen Stripper", value=4.0, step=0.5)
    stripper_htu_m = st.number_input("HETP/HTU Stripper [m]", value=0.7, step=0.05)
    lean_solvent_temperature_c = st.number_input("magere Amintemperatur vor Absorber [C]", value=40.0, step=1.0)

try:
    inputs = ProcessInputs(
        flue_gas_flow_nm3_h=flue_gas_flow_nm3_h,
        co2_mole_fraction=co2_mole_fraction,
        flue_gas_temperature_c=flue_gas_temperature_c,
        flue_gas_pressure_bar=flue_gas_pressure_bar,
        capture_rate=capture_rate,
        mea_wt_fraction=mea_wt_fraction,
        lean_loading=lean_loading,
        rich_loading=rich_loading,
        solution_density_kg_m3=solution_density_kg_m3,
        solution_cp_kj_kgK=solution_cp_kj_kgK,
        equilibrium_slope=equilibrium_slope,
        absorber_htu_m=absorber_htu_m,
        absorber_packing_capacity_factor_ms=absorber_packing_capacity_factor_ms,
        absorber_flood_fraction=absorber_flood_fraction,
        reboiler_temperature_c=reboiler_temperature_c,
        stripper_pressure_bar=stripper_pressure_bar,
        cross_exchanger_approach_c=cross_exchanger_approach_c,
        stripping_steam_ratio_kg_kg_co2=stripping_steam_ratio_kg_kg_co2,
        stripper_theoretical_stages=stripper_theoretical_stages,
        stripper_htu_m=stripper_htu_m,
        lean_solvent_temperature_c=lean_solvent_temperature_c,
    )
    result = run_design(inputs)
except ValueError as exc:
    st.error(f"Auslegung nicht moeglich: {exc}")
    st.stop()

mb = result.mass_balance
ab = result.absorber
st_col = result.stripper
en = result.energy

for warning in result.warnings:
    st.warning(warning)

col1, col2, col3, col4 = st.columns(4)
col1.metric("CO2 abgeschieden", f"{mb.co2_captured_t_h:,.1f} t/h")
col2.metric("MEA-Umlauf", f"{mb.solvent_mass_flow_kg_h:,.0f} kg/h")
col3.metric("Reboiler-Duty", f"{en.q_reboiler_total_kw:,.0f} kW")
col4.metric("spez. Duty", f"{en.specific_reboiler_duty_gj_per_t_co2:.2f} GJ/t CO2")

tab_balance, tab_columns, tab_energy, tab_report = st.tabs(
    ["Stoffbilanz", "Kolonnen", "Energiebilanz", "Report"]
)

with tab_balance:
    st.subheader("Stoffbilanz")
    st.table(
        {
            "Groesse": [
                "Rauchgasstrom (gesamt)",
                "CO2 im Rohgas",
                "CO2 abgeschieden",
                "CO2 im Reingas",
                "CO2-Molanteil Reingas",
                "MEA-Molstrom",
                "MEA-Massenstrom",
                "Waschloesung gesamt",
                "Waschloesung (volumetrisch)",
            ],
            "Wert": [
                f"{mb.n_total_in_mol_h/1000:,.1f} kmol/h",
                f"{mb.n_co2_in_mol_h/1000:,.1f} kmol/h",
                f"{mb.co2_captured_t_h:,.2f} t/h",
                f"{mb.n_co2_out_mol_h/1000:,.2f} kmol/h",
                f"{mb.y_co2_top:.2%}",
                f"{mb.mea_molar_flow_mol_h/1000:,.1f} kmol/h",
                f"{mb.mea_mass_flow_kg_h:,.0f} kg/h",
                f"{mb.solvent_mass_flow_kg_h:,.0f} kg/h",
                f"{mb.solvent_volumetric_flow_m3_h:,.1f} m3/h",
            ],
        }
    )

with tab_columns:
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Absorber")
        st.write(f"Durchmesser: **{ab.diameter_m:.2f} m**")
        st.write(f"Gasgeschwindigkeit: {ab.superficial_gas_velocity_ms:.2f} m/s ({ab.flood_fraction_of_flood:.0%} von {ab.flooding_velocity_ms:.2f} m/s Flutgeschwindigkeit)")
        st.write(f"NTU_OG: {ab.ntu_og:.2f}, HTU_OG: {ab.htu_m:.2f} m")
        st.write(f"Packungshoehe: **{ab.packing_height_m:.1f} m** (Gesamthoehe {ab.total_height_m:.1f} m)")
        st.write(f"Annaeherung an Pinch (Kopf): {ab.top_approach_ratio:.1%}")

    with col_b:
        st.subheader("Stripper")
        st.write(f"Durchmesser: **{st_col.diameter_m:.2f} m**")
        st.write(f"Gasgeschwindigkeit: {st_col.superficial_gas_velocity_ms:.2f} m/s ({st_col.flood_fraction_of_flood:.0%} von {st_col.flooding_velocity_ms:.2f} m/s Flutgeschwindigkeit)")
        st.write(f"theoretische Stufen: {st_col.ntu_og:.1f}, HETP: {st_col.htu_m:.2f} m")
        st.write(f"Packungshoehe: **{st_col.packing_height_m:.1f} m** (Gesamthoehe {st_col.total_height_m:.1f} m)")
        st.write(f"Strippdampf: {en.steam_mass_flow_kg_h:,.0f} kg/h")

    st.subheader("Betriebs- und (linearisierte) Gleichgewichtslinie im Absorber")
    st.caption(
        "Molverhaeltnis-Darstellung (X = mol CO2/mol MEA, Y = mol CO2/mol CO2-freies Gas). "
        "Die Gleichgewichtslinie ist zur Vereinfachung LINEARISIERT - die reale CO2-MEA-"
        "Gleichgewichtskurve kruemmt sich stark, insbesondere am mageren Ende (Kopf)."
    )

    y_bottom = inputs.co2_mole_fraction / (1.0 - inputs.co2_mole_fraction)
    y_top = mb.y_co2_top / (1.0 - mb.y_co2_top)
    x_top = inputs.lean_loading
    x_bottom = inputs.rich_loading

    x_vals = np.linspace(0, max(x_bottom, x_top) * 1.2, 50)
    y_eq = inputs.equilibrium_slope * x_vals

    fig, ax = plt.subplots()
    ax.plot([x_top, x_bottom], [y_top, y_bottom], marker="o", label="Betriebslinie")
    ax.plot(x_vals, y_eq, linestyle="--", label="Gleichgewichtslinie (linearisiert)")
    ax.set_xlabel("X = mol CO2 / mol MEA (Beladung)")
    ax.set_ylabel("Y = mol CO2 / mol Inertgas")
    ax.legend()
    ax.grid(True, alpha=0.3)
    st.pyplot(fig)

with tab_energy:
    st.subheader("Reboiler-Duty (Zusammensetzung)")
    fig2, ax2 = plt.subplots()
    labels = ["sensibel", "Reaktion", "Strippdampf"]
    values = [en.q_sensible_kw, en.q_reaction_kw, en.q_vaporization_kw]
    ax2.bar(labels, values)
    ax2.set_ylabel("kW")
    for i, v in enumerate(values):
        ax2.text(i, v, f"{v:,.0f}", ha="center", va="bottom")
    st.pyplot(fig2)

    st.table(
        {
            "Groesse": [
                "Reboiler sensibel",
                "Reboiler Reaktionswaerme",
                "Reboiler Strippdampf",
                "Reboiler-Duty gesamt",
                "spez. Reboiler-Duty",
                "Kreuzwaermetauscher",
                "Amin-Kuehler (mager)",
                "Kopfkondensator Stripper",
            ],
            "Wert": [
                f"{en.q_sensible_kw:,.0f} kW",
                f"{en.q_reaction_kw:,.0f} kW",
                f"{en.q_vaporization_kw:,.0f} kW",
                f"{en.q_reboiler_total_kw:,.0f} kW",
                f"{en.specific_reboiler_duty_gj_per_t_co2:.2f} GJ/t CO2",
                f"{en.q_cross_exchanger_kw:,.0f} kW",
                f"{en.q_lean_cooler_kw:,.0f} kW",
                f"{en.q_condenser_kw:,.0f} kW",
            ],
        }
    )

with tab_report:
    report_text = format_report(result)
    st.markdown(report_text)
    st.download_button("Report als Markdown herunterladen", report_text, file_name="aminwaescher_auslegung.md")
