"""Formatiert ein DesignResult als lesbaren Markdown-Report."""

from .design import DesignResult


def format_report(result: DesignResult) -> str:
    mb = result.mass_balance
    ab = result.absorber
    st = result.stripper
    en = result.energy
    inp = result.inputs

    lines = []
    lines.append("# Aminwaescher-Basisauslegung (Post-Combustion CO2-Abscheidung, MEA)")
    lines.append("")
    lines.append(
        "> Kurzverfahren fuer die Konzeptauslegung. Kein Ersatz fuer rigorose "
        "(rate-based) Prozesssimulation mit validierten Stoffdaten fuer "
        "Detail-Engineering."
    )
    lines.append("")

    lines.append("## 1. Eingaben")
    lines.append(f"- Rauchgasstrom: {inp.flue_gas_flow_nm3_h:,.0f} Nm3/h, CO2-Anteil {inp.co2_mole_fraction:.1%}")
    lines.append(f"- Abscheidegrad: {inp.capture_rate:.1%}")
    lines.append(f"- MEA-Konzentration: {inp.mea_wt_fraction:.0%} gew.")
    lines.append(f"- Beladungsfenster: {inp.lean_loading:.2f} (mager) - {inp.rich_loading:.2f} (reich) mol CO2/mol MEA")
    lines.append("")

    lines.append("## 2. Stoffbilanz")
    lines.append(f"- CO2 im Rohgas: {mb.n_co2_in_mol_h/1000:,.1f} kmol/h")
    lines.append(f"- CO2 abgeschieden: {mb.co2_captured_t_h:,.2f} t/h ({mb.n_co2_captured_mol_h/1000:,.1f} kmol/h)")
    lines.append(f"- CO2 im Reingas: {mb.n_co2_out_mol_h/1000:,.2f} kmol/h (y_CO2 = {mb.y_co2_top:.2%})")
    lines.append(f"- erforderlicher MEA-Molstrom: {mb.mea_molar_flow_mol_h/1000:,.1f} kmol/h ({mb.mea_mass_flow_kg_h:,.0f} kg/h)")
    lines.append(f"- Waschloesung gesamt: {mb.solvent_mass_flow_kg_h:,.0f} kg/h ({mb.solvent_volumetric_flow_m3_h:,.1f} m3/h)")
    lines.append("")

    lines.append("## 3. Absorber")
    lines.append(f"- Durchmesser: {ab.diameter_m:.2f} m (Querschnitt {ab.cross_section_area_m2:.1f} m2)")
    lines.append(f"- Gasgeschwindigkeit: {ab.superficial_gas_velocity_ms:.2f} m/s ({ab.flood_fraction_of_flood:.0%} der Flutgeschwindigkeit {ab.flooding_velocity_ms:.2f} m/s)")
    lines.append(f"- NTU_OG: {ab.ntu_og:.2f}, HTU_OG: {ab.htu_m:.2f} m")
    lines.append(f"- Packungshoehe: {ab.packing_height_m:.1f} m, Gesamthoehe (inkl. Zuschlag): {ab.total_height_m:.1f} m")
    lines.append(f"- Annaeherung an Gleichgewichts-Pinch am Kopf: {ab.top_approach_ratio:.1%}")
    lines.append("")

    lines.append("## 4. Stripper")
    lines.append(f"- Durchmesser: {st.diameter_m:.2f} m (Querschnitt {st.cross_section_area_m2:.1f} m2)")
    lines.append(f"- Gasgeschwindigkeit: {st.superficial_gas_velocity_ms:.2f} m/s ({st.flood_fraction_of_flood:.0%} der Flutgeschwindigkeit {st.flooding_velocity_ms:.2f} m/s)")
    lines.append(f"- theoretische Stufen: {st.ntu_og:.1f}, HETP/HTU: {st.htu_m:.2f} m")
    lines.append(f"- Packungshoehe: {st.packing_height_m:.1f} m, Gesamthoehe (inkl. Zuschlag): {st.total_height_m:.1f} m")
    lines.append(f"- Strippdampf: {en.steam_mass_flow_kg_h:,.0f} kg/h")
    lines.append("")

    lines.append("## 5. Energiebilanz")
    lines.append(f"- Reboiler sensibel: {en.q_sensible_kw:,.0f} kW")
    lines.append(f"- Reboiler Reaktionswaerme: {en.q_reaction_kw:,.0f} kW")
    lines.append(f"- Reboiler Strippdampf: {en.q_vaporization_kw:,.0f} kW")
    lines.append(f"- **Reboiler-Duty gesamt: {en.q_reboiler_total_kw:,.0f} kW** ({en.specific_reboiler_duty_gj_per_t_co2:.2f} GJ/t CO2)")
    lines.append(f"- Kreuzwaermetauscher (Waermerueckgewinnung): {en.q_cross_exchanger_kw:,.0f} kW")
    lines.append(f"- Amin-Kuehler (mager, vor Absorber): {en.q_lean_cooler_kw:,.0f} kW")
    lines.append(f"- Kopfkondensator Stripper: {en.q_condenser_kw:,.0f} kW")
    lines.append("")

    if result.warnings:
        lines.append("## 6. Hinweise / Pruefpunkte")
        for w in result.warnings:
            lines.append(f"- [!] {w}")
        lines.append("")

    return "\n".join(lines)
