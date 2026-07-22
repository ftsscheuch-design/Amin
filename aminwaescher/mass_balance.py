"""Stoffbilanz: Rauchgas-CO2-Bilanz und Solvent-Umlaufmenge."""

from dataclasses import dataclass

from .constants import M_CO2, M_H2O, M_MEA, MOLAR_VOLUME_STP_L
from .inputs import ProcessInputs


@dataclass
class MassBalanceResult:
    n_total_in_mol_h: float       # gesamter molarer Rauchgasstrom, Eintritt [mol/h]
    n_co2_in_mol_h: float         # CO2-Molstrom Eintritt [mol/h]
    n_co2_captured_mol_h: float   # abgeschiedener CO2-Molstrom [mol/h]
    n_co2_out_mol_h: float        # CO2-Molstrom im Reingas (Kamin) [mol/h]
    n_inert_gas_mol_h: float      # CO2-freier ("inerter") Gasstrom, konstant durch Absorber [mol/h]
    y_co2_top: float              # CO2-Molanteil im Reingas [-]

    co2_captured_kg_h: float
    co2_captured_t_h: float

    mea_molar_flow_mol_h: float   # erforderlicher MEA-Molstrom (= "Ls", Traegerstrom) [mol/h]
    mea_mass_flow_kg_h: float
    water_mass_flow_kg_h: float
    solvent_mass_flow_kg_h: float
    solvent_volumetric_flow_m3_h: float


def compute_mass_balance(inputs: ProcessInputs) -> MassBalanceResult:
    n_total_in = inputs.flue_gas_flow_nm3_h * 1000.0 / MOLAR_VOLUME_STP_L  # mol/h

    n_co2_in = n_total_in * inputs.co2_mole_fraction
    n_co2_captured = n_co2_in * inputs.capture_rate
    n_co2_out = n_co2_in - n_co2_captured

    n_inert_gas = n_total_in - n_co2_in  # CO2-freier Gasstrom, bleibt im Absorber konstant
    y_co2_top = n_co2_out / (n_inert_gas + n_co2_out)

    co2_captured_kg_h = n_co2_captured * M_CO2 / 1000.0

    delta_loading = inputs.rich_loading - inputs.lean_loading
    mea_molar_flow = n_co2_captured / delta_loading  # mol/h

    mea_mass_flow = mea_molar_flow * M_MEA / 1000.0  # kg/h
    solvent_mass_flow = mea_mass_flow / inputs.mea_wt_fraction
    water_mass_flow = solvent_mass_flow - mea_mass_flow
    solvent_volumetric_flow = solvent_mass_flow / inputs.solution_density_kg_m3

    return MassBalanceResult(
        n_total_in_mol_h=n_total_in,
        n_co2_in_mol_h=n_co2_in,
        n_co2_captured_mol_h=n_co2_captured,
        n_co2_out_mol_h=n_co2_out,
        n_inert_gas_mol_h=n_inert_gas,
        y_co2_top=y_co2_top,
        co2_captured_kg_h=co2_captured_kg_h,
        co2_captured_t_h=co2_captured_kg_h / 1000.0,
        mea_molar_flow_mol_h=mea_molar_flow,
        mea_mass_flow_kg_h=mea_mass_flow,
        water_mass_flow_kg_h=water_mass_flow,
        solvent_mass_flow_kg_h=solvent_mass_flow,
        solvent_volumetric_flow_m3_h=solvent_volumetric_flow,
    )
