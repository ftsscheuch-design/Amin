import pytest

from aminwaescher.inputs import ProcessInputs
from aminwaescher.mass_balance import compute_mass_balance


@pytest.fixture
def reference_inputs() -> ProcessInputs:
    return ProcessInputs(
        flue_gas_flow_nm3_h=100_000.0,
        co2_mole_fraction=0.12,
        capture_rate=0.90,
    )


def test_co2_balance_closes(reference_inputs):
    mb = compute_mass_balance(reference_inputs)
    assert mb.n_co2_in_mol_h == pytest.approx(mb.n_co2_captured_mol_h + mb.n_co2_out_mol_h, rel=1e-9)


def test_reference_case_golden_values(reference_inputs):
    mb = compute_mass_balance(reference_inputs)
    assert mb.n_total_in_mol_h == pytest.approx(4_461_497, rel=1e-4)
    assert mb.n_co2_captured_mol_h == pytest.approx(481_842, rel=1e-4)
    assert mb.co2_captured_t_h == pytest.approx(21.21, rel=1e-3)
    assert mb.mea_mass_flow_kg_h == pytest.approx(109_003, rel=1e-4)
    assert mb.solvent_mass_flow_kg_h == pytest.approx(363_344, rel=1e-4)
    assert mb.solvent_volumetric_flow_m3_h == pytest.approx(358.0, rel=1e-3)


def test_capture_rate_scales_captured_co2(reference_inputs):
    mb_90 = compute_mass_balance(reference_inputs)
    reference_inputs.capture_rate = 0.95
    mb_95 = compute_mass_balance(reference_inputs)
    assert mb_95.n_co2_captured_mol_h > mb_90.n_co2_captured_mol_h
    assert mb_95.mea_molar_flow_mol_h > mb_90.mea_molar_flow_mol_h


def test_wider_loading_window_reduces_solvent_flow(reference_inputs):
    mb_narrow = compute_mass_balance(reference_inputs)
    reference_inputs.rich_loading = 0.55
    mb_wide = compute_mass_balance(reference_inputs)
    assert mb_wide.mea_molar_flow_mol_h < mb_narrow.mea_molar_flow_mol_h


def test_invalid_loading_window_raises():
    with pytest.raises(ValueError):
        ProcessInputs(
            flue_gas_flow_nm3_h=100_000.0,
            co2_mole_fraction=0.12,
            lean_loading=0.5,
            rich_loading=0.3,
        )
