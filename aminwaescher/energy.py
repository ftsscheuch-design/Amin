"""Energiebilanz: Reboiler-Duty, Kreuzwaermetauscher, Amin-Kuehler, Kondensator.

Reboiler-Duty setzt sich aus drei Anteilen zusammen (Standardansatz fuer
Amin-Regeneratoren, z.B. Kohl & Nielsen / Rochelle):
  1. sensible Waerme, um die reiche Loesung auf Sumpftemperatur zu bringen
  2. Reaktionswaerme zur Desorption des CO2 aus der Aminbindung
  3. Verdampfungswaerme fuer den Strippdampf (Stofftransport-Triebkraft im Stripper)

Fuer den Kreuzwaermetauscher (mager/reich) wird eine ausgeglichene Gegenstrom-
Konfiguration mit gleichen Massenstroemen/cp auf beiden Seiten angenommen, so
dass die Grädigkeiten an beiden Enden gleich gross sind (Standardnaeherung).
"""

from dataclasses import dataclass

from .inputs import ProcessInputs
from .mass_balance import MassBalanceResult


@dataclass
class EnergyBalanceResult:
    steam_mass_flow_kg_h: float

    q_sensible_kw: float
    q_reaction_kw: float
    q_vaporization_kw: float
    q_reboiler_total_kw: float

    q_cross_exchanger_kw: float
    q_lean_cooler_kw: float
    q_condenser_kw: float

    specific_reboiler_duty_gj_per_t_co2: float


def compute_energy_balance(mb: MassBalanceResult, inputs: ProcessInputs) -> EnergyBalanceResult:
    from .constants import HEAT_OF_ABSORPTION_CO2_MEA_KJ_MOL

    m_solvent_kg_h = mb.solvent_mass_flow_kg_h
    cp = inputs.solution_cp_kj_kgK

    # 1) sensible Waerme: der Kreuz-WT recycelt die Sensibelwaerme bis auf die
    #    Endgraedigkeit -> Reboiler muss nur diese Restdifferenz zusaetzlich liefern
    q_sensible_kj_h = m_solvent_kg_h * cp * inputs.cross_exchanger_approach_c

    # 2) Reaktionswaerme (Desorption)
    q_reaction_kj_h = mb.n_co2_captured_mol_h * HEAT_OF_ABSORPTION_CO2_MEA_KJ_MOL

    # 3) Strippdampf
    steam_mass_flow_kg_h = inputs.stripping_steam_ratio_kg_kg_co2 * mb.co2_captured_kg_h
    q_vaporization_kj_h = steam_mass_flow_kg_h * inputs.heat_of_vaporization_water_kj_kg

    q_reboiler_total_kj_h = q_sensible_kj_h + q_reaction_kj_h + q_vaporization_kj_h

    # Kreuzwaermetauscher: unter der Annahme gleicher Graedigkeit an beiden Enden
    # entspricht die Kuehllast des mageren Amins der gleichen sensiblen Restwaerme
    q_cross_exchanger_kj_h = m_solvent_kg_h * cp * (
        (inputs.reboiler_temperature_c - inputs.cross_exchanger_approach_c) - inputs.lean_solvent_temperature_c
    )
    q_lean_cooler_kj_h = q_sensible_kj_h  # symmetrische Graedigkeit, siehe Docstring

    q_condenser_kj_h = q_vaporization_kj_h  # vereinfachte Naeherung: kondensiert den Strippdampf zurueck

    kj_h_to_kw = 1.0 / 3600.0
    co2_t_h = mb.co2_captured_t_h

    q_reboiler_total_kw = q_reboiler_total_kj_h * kj_h_to_kw
    specific_duty_gj_per_t = (q_reboiler_total_kj_h / 1e6) / co2_t_h if co2_t_h > 0 else float("nan")

    return EnergyBalanceResult(
        steam_mass_flow_kg_h=steam_mass_flow_kg_h,
        q_sensible_kw=q_sensible_kj_h * kj_h_to_kw,
        q_reaction_kw=q_reaction_kj_h * kj_h_to_kw,
        q_vaporization_kw=q_vaporization_kj_h * kj_h_to_kw,
        q_reboiler_total_kw=q_reboiler_total_kw,
        q_cross_exchanger_kw=q_cross_exchanger_kj_h * kj_h_to_kw,
        q_lean_cooler_kw=q_lean_cooler_kj_h * kj_h_to_kw,
        q_condenser_kw=q_condenser_kj_h * kj_h_to_kw,
        specific_reboiler_duty_gj_per_t_co2=specific_duty_gj_per_t,
    )
