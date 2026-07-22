"""Referenzfall: Aminwaescher-Basisauslegung fuer eine mittelgrosse Industrie-CCS-Anlage.

Rauchgas: 100.000 Nm3/h, 12 vol.-% CO2 (z.B. Zementofen- oder Kraftwerksabgas)
Ziel: 90 % CO2-Abscheidung mit 30 gew.-% MEA.

Aufruf:
    python examples/beispiel_kraftwerk_ccs.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from aminwaescher import ProcessInputs, format_report, run_design


def main() -> None:
    inputs = ProcessInputs(
        flue_gas_flow_nm3_h=100_000.0,
        co2_mole_fraction=0.12,
        flue_gas_temperature_c=40.0,
        capture_rate=0.90,
        mea_wt_fraction=0.30,
        lean_loading=0.20,
        rich_loading=0.47,
    )

    result = run_design(inputs)
    print(format_report(result))


if __name__ == "__main__":
    main()
