# Aminwaescher-Basisauslegung

Python-Tool fuer die **Basisauslegung (Kurzverfahren)** einer Post-Combustion
CO2-Waesche mit waessrigem Monoethanolamin (MEA, Standard 30 gew.-%). Deckt
Stoffbilanz, Absorber-/Stripper-Sizing und Energiebilanz (Reboiler-Duty) ab.

> **Wichtig:** Dies ist ein Kurzverfahren fuer die Konzept-/Vorauslegung mit
> analytischen Standardmethoden (Kremser/NTU-HTU, Souders-Brown-Flooding).
> Es ersetzt **keine** rigorose, ratenbasierte Prozesssimulation (z. B. Aspen
> Plus mit RateSep, ProTreat, gCCS) mit validierten Stoffdaten, wie sie fuer
> Detail-Engineering/FEED erforderlich ist. Siehe Abschnitt "Limitationen".

## Umfang

- Anwendungsfall: Rauchgas-CO2-Abscheidung (Post-Combustion CCS), ca. 1 bar,
  30 gew.-% MEA
- Stoffbilanz: CO2-Abscheidung, MEA-/Solvent-Umlaufmenge aus Beladungsfenster
- Absorber: Durchmesser (Flooding), Packungshoehe (NTU/HTU, linearisiertes
  Gleichgewicht)
- Stripper: Durchmesser (Dampf-/CO2-Verkehr), Packungshoehe (theoretische Stufen)
- Energiebilanz: Reboiler-Duty (sensibel + Reaktionswaerme + Strippdampf),
  Kreuzwaermetauscher, Amin-Kuehler, Kopfkondensator

## Installation

```bash
pip install -r requirements.txt
```

## Nutzung als Bibliothek

```python
from aminwaescher import ProcessInputs, run_design, format_report

inputs = ProcessInputs(
    flue_gas_flow_nm3_h=100_000.0,   # Rauchgasstrom, Normzustand [Nm3/h]
    co2_mole_fraction=0.12,          # CO2-Molanteil im Rohgas [-]
    capture_rate=0.90,               # Ziel-Abscheidegrad [-]
)

result = run_design(inputs)
print(format_report(result))
```

Beispielskript mit demselben Referenzfall:

```bash
python examples/beispiel_kraftwerk_ccs.py
```

## Interaktive Oberflaeche (Streamlit)

```bash
streamlit run app.py
```

Alle Prozessparameter sind in der Seitenleiste einstellbar (Rauchgas, Solvent,
Absorber, Stripper). Die Oberflaeche zeigt Stoffbilanz, Kolonnenauslegung
(inkl. Betriebs-/Gleichgewichtslinien-Diagramm), Energiebilanz und einen
herunterladbaren Markdown-Report.

## Tests

```bash
pytest
```

## Methodik und Annahmen

### Stoffbilanz
- Rauchgas-Molstrom aus Normvolumenstrom (`V/22.414 L/mol`, ideales Gas, 0 C/1.01325 bar)
- MEA-Molstrom aus CO2-Bilanz und Beladungsfenster:
  `n_MEA = n_CO2,abgeschieden / (alpha_reich - alpha_mager)`
- Waschloesung aus MEA-Massenanteil; Volumenstrom aus vorgegebener Dichte

### Absorber-Durchmesser
Souders-Brown-Flutpunktkorrelation:
`u_flood = Csb * sqrt((rho_L - rho_G) / rho_G)`, Auslegung bei
`absorber_flood_fraction` (Standard 75 %) der Flutgeschwindigkeit. `Csb` ist
ein **packungsspezifischer Kurzverfahren-Parameter** (Standardwert fuer
Strukturpackung, muss fuer reale Projekte mit Herstellerkorrelationen/GPDC-
Diagrammen abgeglichen werden).

### Absorber-Packungshoehe
Mole-ratio-Formulierung (X = mol CO2/mol MEA, Y = mol CO2/mol CO2-freies Gas),
Kremser/Colburn-Gleichung fuer NTU_OG mit **linearisierter** Gleichgewichtslinie
`Y* = m * X`:

```
A = L_s / (m * G_s)
NTU_OG = A/(A-1) * ln[ (1 - 1/A) * (Y_unten - m*X_oben)/(Y_oben - m*X_oben) + 1/A ]
Z = NTU_OG * HTU_OG
```

**Wesentliche Limitation:** Die reale CO2-MEA-Gleichgewichtskurve ist stark
gekruemmt, insbesondere am mageren Ende (Kolonnenkopf), wo in der Praxis oft
ein Pinch auftritt. Die Linearisierung mit einer einzigen Steigung `m`
unterschaetzt daher tendenziell die benoetigte Packungshoehe im Vergleich zu
einer rigorosen Auslegung. Das Tool warnt, wenn die Annaeherung an den
Gleichgewichts-Pinch am Kopf klein wird, ersetzt aber keine validierten
VLE-Daten.

### Stripper
Durchmesser analog per Souders-Brown mit dem CO2+Wasserdampf-Verkehr am
Kolonnenkopf. Packungshoehe aus vorgegebener Anzahl theoretischer Stufen
(Standard 4, typischer Bereich 3-6 fuer MEA-Regeneratoren) x HETP/HTU.

### Energiebilanz (Reboiler-Duty)
Drei Anteile (Standardansatz fuer Amin-Regeneratoren):

1. **Sensible Waerme**: Der Kreuzwaermetauscher (mager/reich) wird als
   ausgeglichener Gegenstromapparat mit gleichen Massenstroemen/cp auf
   beiden Seiten angenommen, wodurch beide Endgraedigkeiten gleich gross
   sind. Der Reboiler muss dann nur die Restdifferenz
   `m_Loesung * cp * Graedigkeit` zusaetzlich aufbringen.
2. **Reaktionswaerme**: `n_CO2,abgeschieden * Delta_H_Absorption` mit einem
   typischen Literaturwert (~82 kJ/mol CO2 fuer 30 gew.-% MEA).
3. **Strippdampf**: `m_Dampf * Delta_H_Verdampfung`, mit
   `m_Dampf = stripping_steam_ratio_kg_kg_co2 * m_CO2,abgeschieden`.

Die spezifische Reboiler-Duty (GJ/t CO2) wird gegen den in der CCS-Literatur
gaengigen Bereich (ca. 2.5-4.5 GJ/t CO2 fuer 30 gew.-% MEA) geprueft; Werte
ausserhalb loesen eine Warnung aus.

## Limitationen (bitte vor Nutzung lesen)

- **Linearisiertes Gleichgewicht**: Ein einziger Steigungsparameter `m`
  ersetzt keine vollstaendige CO2-MEA-VLE-Korrelation (z. B. Kent-Eisenberg-
  oder e-NRTL-Modelle). Fuer belastbare Ergebnisse muessen `equilibrium_slope`,
  Beladungsfenster und Temperaturen gegen validierte Daten oder eine
  Prozesssimulation kalibriert werden.
- **Konstante Stoffdaten**: Dichte, cp und Verdampfungsenthalpie werden als
  Konstanten uebergeben statt temperatur-/beladungsabhaengig berechnet.
- **Keine Druckverlustberechnung** der Packung (nur Flutpunkt-Kurzformel).
- **Keine Abschaetzung von Degradation, Corrosion, Foam/Schaumbildung,
  Amin-Verlusten** oder Emissionsschutz (z. B. Aerosolbildung, Waescher
  nach dem Absorber).
- **Kein Kompressionsteil** fuer das CO2-Produkt.

Fuer FEED/Detail-Engineering sind rigorose, ratenbasierte Simulationen mit
validierten thermodynamischen und kinetischen Modellen erforderlich.

## Projektstruktur

```
aminwaescher/
    inputs.py        ProcessInputs (alle Eingabeparameter mit Defaults)
    constants.py      physikalische Konstanten, Molmassen
    mass_balance.py   Stoffbilanz
    column.py         Absorber-/Stripper-Sizing (Flooding, NTU/HTU)
    energy.py         Energiebilanz (Reboiler-Duty etc.)
    design.py         Orchestrator run_design() + Plausibilitaets-Warnungen
    report.py         Markdown-Report-Generierung
examples/
    beispiel_kraftwerk_ccs.py   durchgerechneter Referenzfall
tests/                pytest-Tests (Referenzwerte + Konsistenzchecks)
app.py                Streamlit-GUI
```
