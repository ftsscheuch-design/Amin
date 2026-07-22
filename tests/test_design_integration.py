import pytest

from aminwaescher.design import run_design
from aminwaescher.inputs import ProcessInputs
from aminwaescher.report import format_report


@pytest.fixture
def reference_inputs() -> ProcessInputs:
    return ProcessInputs(
        flue_gas_flow_nm3_h=100_000.0,
        co2_mole_fraction=0.12,
        capture_rate=0.90,
    )


def test_run_design_end_to_end_no_warnings_for_default_case(reference_inputs):
    result = run_design(reference_inputs)
    assert result.warnings == []
    assert result.mass_balance.co2_captured_t_h > 0
    assert result.absorber.diameter_m > 0
    assert result.stripper.diameter_m > 0
    assert result.energy.q_reboiler_total_kw > 0


def test_run_design_warns_on_high_rich_loading(reference_inputs):
    reference_inputs.rich_loading = 0.6
    result = run_design(reference_inputs)
    assert any("rich_loading" in w for w in result.warnings)


def test_run_design_warns_near_pinch(reference_inputs):
    reference_inputs.equilibrium_slope = 0.06
    reference_inputs.lean_loading = 0.20
    result = run_design(reference_inputs)
    assert any("Pinch" in w for w in result.warnings)


def test_format_report_contains_key_sections(reference_inputs):
    result = run_design(reference_inputs)
    report = format_report(result)
    assert "Stoffbilanz" in report
    assert "Absorber" in report
    assert "Stripper" in report
    assert "Reboiler-Duty gesamt" in report


def test_infeasible_design_raises_clear_error():
    inputs = ProcessInputs(
        flue_gas_flow_nm3_h=100_000.0,
        co2_mole_fraction=0.12,
        capture_rate=0.999999,
        equilibrium_slope=0.6,
        lean_loading=0.20,
        rich_loading=0.47,
    )
    with pytest.raises(ValueError):
        run_design(inputs)
