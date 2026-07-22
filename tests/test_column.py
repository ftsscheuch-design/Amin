import math

import pytest

from aminwaescher.column import _flooding_velocity, _kremser_ntu_og, size_absorber, size_stripper
from aminwaescher.energy import compute_energy_balance
from aminwaescher.inputs import ProcessInputs
from aminwaescher.mass_balance import compute_mass_balance


@pytest.fixture
def reference_inputs() -> ProcessInputs:
    return ProcessInputs(
        flue_gas_flow_nm3_h=100_000.0,
        co2_mole_fraction=0.12,
        capture_rate=0.90,
    )


def test_flooding_velocity_formula():
    v = _flooding_velocity(rho_l=1000.0, rho_g=1.0, csb=0.1)
    assert v == pytest.approx(0.1 * math.sqrt(999.0))


def test_kremser_ntu_matches_hand_calc():
    # Handrechnung: y_bottom=0.13636, y_top=0.013636, x_top=0.20, m=0.05, A=9.09
    ntu = _kremser_ntu_og(y_bottom=0.136364, y_top=0.013636, x_top=0.20, m=0.05, absorption_factor=9.09)
    assert ntu == pytest.approx(3.86, rel=2e-2)


def test_kremser_raises_on_infeasible_pinch():
    with pytest.raises(ValueError):
        _kremser_ntu_og(y_bottom=0.1, y_top=0.05, x_top=0.20, m=1.0, absorption_factor=2.0)


def test_absorber_sizing_reference_case(reference_inputs):
    mb = compute_mass_balance(reference_inputs)
    ab = size_absorber(mb, reference_inputs)
    assert ab.diameter_m == pytest.approx(4.25, rel=1e-2)
    assert ab.ntu_og == pytest.approx(3.86, rel=1e-2)
    assert ab.packing_height_m == pytest.approx(ab.ntu_og * reference_inputs.absorber_htu_m)
    assert ab.total_height_m == pytest.approx(ab.packing_height_m + reference_inputs.absorber_end_space_m)
    assert 0.0 < ab.superficial_gas_velocity_ms < ab.flooding_velocity_ms


def test_stripper_sizing_reference_case(reference_inputs):
    mb = compute_mass_balance(reference_inputs)
    energy = compute_energy_balance(mb, reference_inputs)
    st = size_stripper(mb, reference_inputs, energy.steam_mass_flow_kg_h)
    assert st.diameter_m == pytest.approx(1.5, rel=2e-2)
    assert st.packing_height_m == pytest.approx(
        reference_inputs.stripper_theoretical_stages * reference_inputs.stripper_htu_m
    )
    assert 0.0 < st.superficial_gas_velocity_ms < st.flooding_velocity_ms


def test_higher_capture_rate_needs_more_ntu(reference_inputs):
    mb_90 = compute_mass_balance(reference_inputs)
    ab_90 = size_absorber(mb_90, reference_inputs)

    # moderate Erhoehung, die mit dem gegebenen Beladungsfenster/equilibrium_slope
    # noch physikalisch erreichbar ist (siehe test_kremser_raises_on_infeasible_pinch:
    # bei zu hohem Abscheidegrad relativ zur Beladung/Steigung schneidet die
    # Gleichgewichtslinie die Betriebslinie und die Auslegung wird unerreichbar)
    reference_inputs.capture_rate = 0.91
    mb_91 = compute_mass_balance(reference_inputs)
    ab_91 = size_absorber(mb_91, reference_inputs)

    assert ab_91.ntu_og > ab_90.ntu_og


def test_infeasible_capture_rate_raises(reference_inputs):
    reference_inputs.capture_rate = 0.95
    mb = compute_mass_balance(reference_inputs)
    with pytest.raises(ValueError):
        size_absorber(mb, reference_inputs)
