
from src.safety.verifier import verify_power_flow


def create_normal_result():
    return {
        "converged": True,
        "bus_voltage_pu": [1.0, 0.99, 1.01],
        "line_loading_percent": [40.0, 60.0]
    }


def test_normal_network_is_safe():
    result = create_normal_result()

    safety = verify_power_flow(result)

    assert safety["safe"] is True
    assert safety["violations"] == []


def test_high_voltage_is_detected():
    result = create_normal_result()
    result["bus_voltage_pu"][1] = 1.10

    safety = verify_power_flow(result)

    assert safety["safe"] is False
    assert any("Voltage violation" in item for item in safety["violations"])


def test_low_voltage_is_detected():
    result = create_normal_result()
    result["bus_voltage_pu"][0] = 0.80

    safety = verify_power_flow(result)

    assert safety["safe"] is False
    assert any("Voltage violation" in item for item in safety["violations"])


def test_line_overload_is_detected():
    result = create_normal_result()
    result["line_loading_percent"][0] = 120.0

    safety = verify_power_flow(result)

    assert safety["safe"] is False
    assert any("Overloaded" in item for item in safety["violations"])


def test_non_converged_power_flow_is_unsafe():
    result = create_normal_result()
    result["converged"] = False

    safety = verify_power_flow(result)

    assert safety["safe"] is False
    assert "Power flow did not converge." in safety["violations"]
