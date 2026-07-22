"""Physikalische Konstanten und Stoffdaten fuer die Aminwaescher-Basisauslegung."""

# universelle Gaskonstante [J/(mol*K)]
R_GAS = 8.314462618

# molares Normvolumen bei 0 C, 1.01325 bar (ideales Gas) [L/mol]
MOLAR_VOLUME_STP_L = 22.414

# Molmassen [g/mol]
M_CO2 = 44.01
M_MEA = 61.08
M_H2O = 18.02

# Referenz-Reaktionsenthalpie der CO2-Absorption in waessrigem MEA [kJ/mol CO2]
# typischer Literaturwert fuer 30 gew.-% MEA, ca. 80-85 kJ/mol (z.B. Kohl & Nielsen,
# "Gas Purification"; Rochelle-Gruppe). Muss fuer Detail-Engineering mit
# validierten Stoffdaten (Aspen Properties, NeqSim, o.ae.) abgeglichen werden.
HEAT_OF_ABSORPTION_CO2_MEA_KJ_MOL = 82.0

# Standardbedingungen fuer "Nm3" in diesem Tool
T_STP_C = 0.0
P_STP_BAR = 1.01325

KELVIN_OFFSET = 273.15
