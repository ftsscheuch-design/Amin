import pytest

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


def test_reboiler_duty_is_sum_of_components(reference_inputs):
    mb = compute_mass_balance(reference_inputs)
    en = compute_energy_balance(mb, reference_inputs)
    assert en.q_reboiler_total_kw == pytest.approx(
        en.q_sensible_kw + en.q_reaction_kw + en.q_vaporization_kw, rel=1e-9
    )


def test_reference_case_golden_values(reference_inputs):
    mb = compute_mass_balance(reference_inputs)
    en = compute_energy_balance(mb, reference_inputs)
    assert en.q_reboiler_total_kw == pytest.approx(19_144, rel=1e-3)
    assert en.specific_reboiler_duty_gj_per_t_co2 == pytest.approx(3.25, rel=1e-2)
    assert en.steam_mass_flow_kg_h == pytest.approx(7_422, rel=1e-3)


def test_specific_duty_within_literature_range_for_default_case(reference_inputs):
    mb = compute_mass_balance(reference_inputs)
    en = compute_energy_balance(mb, reference_inputs)
    # typischer Literaturbereich fuer 30 gew.-% MEA post-combustion capture
    assert 2.5 <= en.specific_reboiler_duty_gj_per_t_co2 <= 4.5


def test_more_stripping_steam_increases_reboiler_duty(reference_inputs):
    mb = compute_mass_balance(reference_inputs)
    en_low = compute_energy_balance(mb, reference_inputs)

    reference_inputs.stripping_steam_ratio_kg_kg_co2 = 0.6
    en_high = compute_energy_balance(mb, reference_inputs)

    assert en_high.q_reboiler_total_kw > en_low.q_reboiler_total_kw
