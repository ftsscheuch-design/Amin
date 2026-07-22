"""Kolonnenauslegung fuer Absorber und Stripper (Basis-/Kurzverfahren).

Durchmesser: Souders-Brown-Flutpunktkorrelation mit einem packungsspezifischen
Kapazitaetsfaktor Csb (Kurzverfahren; ersetzt keine GPDC-Auslegung mit
Herstellerkorrelationen).

Packungshoehe: NTU/HTU-Methode mit LINEARISIERTER Gleichgewichtslinie
(Y* = m * X, Molverhaeltnis-Basis) und der Kremser/Colburn-Formel fuer NTU_OG.
Die reale CO2-Amin-Gleichgewichtskurve ist stark gekruemmt (Pinch am mageren
Ende) - siehe Hinweis in inputs.py.
"""

import math
from dataclasses import dataclass

from .constants import KELVIN_OFFSET, M_CO2, M_H2O, R_GAS
from .inputs import ProcessInputs
from .mass_balance import MassBalanceResult


@dataclass
class ColumnSizingResult:
    name: str
    diameter_m: float
    cross_section_area_m2: float
    superficial_gas_velocity_ms: float
    flooding_velocity_ms: float
    flood_fraction_of_flood: float
    ntu_og: float
    htu_m: float
    packing_height_m: float
    total_height_m: float
    top_approach_ratio: float   # (Y_top - m*X_top) / Y_top ; klein -> nahe am Gleichgewichts-Pinch


def _flooding_velocity(rho_l: float, rho_g: float, csb: float) -> float:
    return csb * math.sqrt(max(rho_l - rho_g, 0.0) / rho_g)


def _kremser_ntu_og(y_bottom: float, y_top: float, x_top: float, m: float, absorption_factor: float) -> float:
    a = absorption_factor
    driving_bottom = y_bottom - m * x_top
    driving_top = y_top - m * x_top
    if driving_top <= 0 or driving_bottom <= 0:
        raise ValueError(
            "Gleichgewichtslinie schneidet die Betriebslinie (kein positiver Treibkraft-Verlauf) - "
            "equilibrium_slope zu hoch oder Beladungen/Abscheidegrad nicht erreichbar."
        )
    if abs(a - 1.0) < 1e-9:
        return driving_bottom / driving_top - 1.0
    ratio = (1.0 - 1.0 / a) * (driving_bottom / driving_top) + 1.0 / a
    return (a / (a - 1.0)) * math.log(ratio)


def size_absorber(mb: MassBalanceResult, inputs: ProcessInputs) -> ColumnSizingResult:
    t_kelvin = inputs.flue_gas_temperature_c + KELVIN_OFFSET
    p_pa = inputs.flue_gas_pressure_bar * 1e5

    # Gasvolumenstrom bei Betriebsbedingungen (ideales Gas)
    n_total_mol_s = mb.n_total_in_mol_h / 3600.0
    v_gas_actual_m3_s = n_total_mol_s * R_GAS * t_kelvin / p_pa

    # mittlere Gasdichte am Absorbereintritt (vereinfachte ideale-Gas-Abschaetzung,
    # mittlere Molmasse Rauchgas ~ 30 g/mol als Naeherung fuer N2/CO2/H2O-Gemisch)
    m_avg_flue_gas_g_mol = 30.0
    rho_g = (p_pa * m_avg_flue_gas_g_mol * 1e-3) / (R_GAS * t_kelvin)  # kg/m3
    rho_l = inputs.solution_density_kg_m3

    u_flood = _flooding_velocity(rho_l, rho_g, inputs.absorber_packing_capacity_factor_ms)
    u_design = inputs.absorber_flood_fraction * u_flood

    area = v_gas_actual_m3_s / u_design
    diameter = math.sqrt(4.0 * area / math.pi)

    y_bottom = inputs.co2_mole_fraction / (1.0 - inputs.co2_mole_fraction)
    y_top = mb.y_co2_top / (1.0 - mb.y_co2_top)
    x_top = inputs.lean_loading

    absorption_factor = mb.mea_molar_flow_mol_h / (inputs.equilibrium_slope * mb.n_inert_gas_mol_h)

    ntu = _kremser_ntu_og(y_bottom, y_top, x_top, inputs.equilibrium_slope, absorption_factor)
    packing_height = ntu * inputs.absorber_htu_m
    total_height = packing_height + inputs.absorber_end_space_m

    top_approach_ratio = (y_top - inputs.equilibrium_slope * x_top) / y_top

    return ColumnSizingResult(
        name="Absorber",
        diameter_m=diameter,
        cross_section_area_m2=area,
        superficial_gas_velocity_ms=u_design,
        flooding_velocity_ms=u_flood,
        flood_fraction_of_flood=inputs.absorber_flood_fraction,
        ntu_og=ntu,
        htu_m=inputs.absorber_htu_m,
        packing_height_m=packing_height,
        total_height_m=total_height,
        top_approach_ratio=top_approach_ratio,
    )


def size_stripper(mb: MassBalanceResult, inputs: ProcessInputs, steam_mass_flow_kg_h: float) -> ColumnSizingResult:
    t_kelvin = inputs.reboiler_temperature_c + KELVIN_OFFSET
    p_pa = inputs.stripper_pressure_bar * 1e5

    n_co2_mol_s = mb.n_co2_captured_mol_h / 3600.0
    n_steam_mol_s = (steam_mass_flow_kg_h / M_H2O) / 3600.0
    n_vapor_total_mol_s = n_co2_mol_s + n_steam_mol_s

    v_vapor_actual_m3_s = n_vapor_total_mol_s * R_GAS * t_kelvin / p_pa

    m_avg_vapor_g_mol = (
        n_co2_mol_s * M_CO2 + n_steam_mol_s * M_H2O
    ) / n_vapor_total_mol_s
    rho_g = (p_pa * m_avg_vapor_g_mol * 1e-3) / (R_GAS * t_kelvin)
    rho_l = inputs.solution_density_kg_m3

    u_flood = _flooding_velocity(rho_l, rho_g, inputs.stripper_packing_capacity_factor_ms)
    u_design = inputs.stripper_flood_fraction * u_flood

    area = v_vapor_actual_m3_s / u_design
    diameter = math.sqrt(4.0 * area / math.pi)

    packing_height = inputs.stripper_theoretical_stages * inputs.stripper_htu_m
    total_height = packing_height + inputs.stripper_end_space_m

    return ColumnSizingResult(
        name="Stripper",
        diameter_m=diameter,
        cross_section_area_m2=area,
        superficial_gas_velocity_ms=u_design,
        flooding_velocity_ms=u_flood,
        flood_fraction_of_flood=inputs.stripper_flood_fraction,
        ntu_og=inputs.stripper_theoretical_stages,
        htu_m=inputs.stripper_htu_m,
        packing_height_m=packing_height,
        total_height_m=total_height,
        top_approach_ratio=float("nan"),
    )
