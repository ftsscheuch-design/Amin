"""Orchestrator: fuehrt Stoffbilanz, Kolonnenauslegung und Energiebilanz zusammen."""

from dataclasses import dataclass, field

from .column import ColumnSizingResult, size_absorber, size_stripper
from .energy import EnergyBalanceResult, compute_energy_balance
from .inputs import ProcessInputs
from .mass_balance import MassBalanceResult, compute_mass_balance


@dataclass
class DesignResult:
    inputs: ProcessInputs
    mass_balance: MassBalanceResult
    absorber: ColumnSizingResult
    stripper: ColumnSizingResult
    energy: EnergyBalanceResult
    warnings: list = field(default_factory=list)


_SPECIFIC_DUTY_LITERATURE_RANGE_GJ_T = (2.5, 4.5)
_TOP_APPROACH_WARNING_THRESHOLD = 0.15


def run_design(inputs: ProcessInputs) -> DesignResult:
    mass_balance = compute_mass_balance(inputs)
    absorber = size_absorber(mass_balance, inputs)
    energy = compute_energy_balance(mass_balance, inputs)
    stripper = size_stripper(mass_balance, inputs, energy.steam_mass_flow_kg_h)

    warnings: list = []

    if absorber.top_approach_ratio < _TOP_APPROACH_WARNING_THRESHOLD:
        warnings.append(
            f"Absorber-Kopf nahe am Gleichgewichts-Pinch (Annaeherung "
            f"{absorber.top_approach_ratio:.1%}). Die reale, gekruemmte "
            f"Gleichgewichtskurve wuerde hier vermutlich mehr Packungshoehe "
            f"erfordern als dieses linearisierte Kurzverfahren berechnet."
        )

    low, high = _SPECIFIC_DUTY_LITERATURE_RANGE_GJ_T
    duty = energy.specific_reboiler_duty_gj_per_t_co2
    if not (low <= duty <= high):
        warnings.append(
            f"Spezifische Reboiler-Duty ({duty:.2f} GJ/t CO2) liegt ausserhalb des "
            f"typischen Literaturbereichs fuer 30 gew.-% MEA ({low:.1f}-{high:.1f} GJ/t CO2). "
            f"Eingaben (Beladungsfenster, Strippdampfverhaeltnis, Graedigkeit) pruefen."
        )

    if inputs.rich_loading > 0.5:
        warnings.append(
            "rich_loading > 0.5 mol CO2/mol MEA ist fuer MEA untypisch hoch "
            "(erhoehte Korrosion/Degradation in der Praxis) - Eingabe pruefen."
        )

    return DesignResult(
        inputs=inputs,
        mass_balance=mass_balance,
        absorber=absorber,
        stripper=stripper,
        energy=energy,
        warnings=warnings,
    )
