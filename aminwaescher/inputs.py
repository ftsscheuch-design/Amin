"""Eingabeparameter fuer die Aminwaescher-Basisauslegung (Post-Combustion CO2-Abscheidung).

Alle Defaultwerte sind typische, in der CCS-Literatur haeufig zitierte Groessenordnungen
fuer eine 30 gew.-% MEA-Waesche. Sie ersetzen KEINE validierten Stoffdaten oder
Prozesssimulation und sollten fuer ein reales Projekt kalibriert/ueberprueft werden.
"""

from dataclasses import dataclass


@dataclass
class ProcessInputs:
    # --- Rauchgas (Absorber-Eintritt) -----------------------------------------
    flue_gas_flow_nm3_h: float          # Rauchgas-Volumenstrom, Normzustand [Nm3/h]
    co2_mole_fraction: float            # CO2-Molanteil im Rohgas [mol/mol]
    flue_gas_temperature_c: float = 40.0   # Gastemperatur am Absorber-Eintritt [C], typ. 30-50 C nach DCC
    flue_gas_pressure_bar: float = 1.05    # Absorberdruck [bar], nahe atmosphaerisch bei Post-Combustion
    capture_rate: float = 0.90          # CO2-Abscheidegrad [-], Standard-Zielwert 90 %

    # --- Solvent (waessriges MEA) ----------------------------------------------
    mea_wt_fraction: float = 0.30        # MEA-Massenanteil in der Waschloesung [-], Standard 30 gew.-%
    lean_loading: float = 0.20           # Beladung mageres Amin [mol CO2/mol MEA]
    rich_loading: float = 0.47           # Beladung reiches Amin [mol CO2/mol MEA]
    solution_density_kg_m3: float = 1015.0   # Dichte der Waschloesung [kg/m3]
    solution_cp_kj_kgK: float = 3.6      # spez. Waermekapazitaet der Loesung [kJ/(kg*K)]

    # --- Absorber-Kolonne --------------------------------------------------
    equilibrium_slope: float = 0.05      # lokale Steigung der (linearisierten) Gleichgewichtslinie
                                          # Y* = equilibrium_slope * X (Molverhaeltnis CO2/MEA), [-]
                                          # ACHTUNG: die reale CO2-MEA-Gleichgewichtskurve ist stark
                                          # gekruemmt (v.a. am Kopf/mageren Ende). Dieser Wert ist ein
                                          # illustrativer Platzhalter und sollte durch validierte
                                          # VLE-Daten / Prozesssimulation ersetzt werden.
    absorber_htu_m: float = 0.7          # HTU_OG der Packung [m], typ. 0.4-1.0 m fuer Strukturpackung
    absorber_packing_capacity_factor_ms: float = 0.10   # Souders-Brown Csb bei Flutpunkt [m/s]
    absorber_flood_fraction: float = 0.75   # Auslegung als Anteil der Flutgeschwindigkeit [-]
    absorber_end_space_m: float = 3.5    # Zuschlag fuer Sumpf/Kopfraum/Verteiler [m]

    # --- Stripper (Regenerator) ---------------------------------------------
    reboiler_temperature_c: float = 120.0    # Sumpftemperatur Stripper [C], typ. 110-125 C bei 1.5-2 bar
    cross_exchanger_approach_c: float = 10.0  # Grädigkeit Kreuz-WT (heisses Ende) [C]
    stripping_steam_ratio_kg_kg_co2: float = 0.35   # Strippdampfbedarf [kg Dampf / kg CO2], typ. 0.3-0.5 (optimiert)
    heat_of_vaporization_water_kj_kg: float = 2200.0  # Verdampfungsenthalpie Wasser bei Reboiler-Bedingungen [kJ/kg]
    stripper_theoretical_stages: float = 4.0   # aequivalente theoretische Stufen Stripper, typ. 3-6
    stripper_htu_m: float = 0.7          # HETP/HTU Stripper-Packung [m]
    stripper_packing_capacity_factor_ms: float = 0.09
    stripper_flood_fraction: float = 0.75
    stripper_end_space_m: float = 4.0
    stripper_pressure_bar: float = 1.8   # Stripper-Betriebsdruck [bar]

    # --- Absorber lean-in / Kuehlung -----------------------------------------
    lean_solvent_temperature_c: float = 40.0   # magere Amintemperatur am Absorbereintritt [C]

    def __post_init__(self) -> None:
        if not 0.0 < self.co2_mole_fraction < 1.0:
            raise ValueError("co2_mole_fraction muss zwischen 0 und 1 liegen")
        if not 0.0 < self.capture_rate <= 1.0:
            raise ValueError("capture_rate muss zwischen 0 und 1 liegen")
        if not 0.0 < self.mea_wt_fraction < 1.0:
            raise ValueError("mea_wt_fraction muss zwischen 0 und 1 liegen")
        if self.rich_loading <= self.lean_loading:
            raise ValueError("rich_loading muss groesser als lean_loading sein")
        if self.equilibrium_slope <= 0:
            raise ValueError("equilibrium_slope muss positiv sein")
