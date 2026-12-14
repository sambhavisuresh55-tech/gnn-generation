
import pandapower as pp
from src.power_system.power_flow import run_power_flow
from src.safety.verifier import verify_power_flow

net = pp.create_empty_network()

bus1 = pp.create_bus(net, vn_kv=0.4)
bus2 = pp.create_bus(net, vn_kv=0.4)

pp.create_ext_grid(net, bus=bus1, vm_pu=1.0)

pp.create_line_from_parameters(
    net,
    from_bus=bus1,
    to_bus=bus2,
    length_km=0.1,
    r_ohm_per_km=0.2,
    x_ohm_per_km=0.1,
    c_nf_per_km=0,
    max_i_ka=0.4
)

pp.create_load(net, bus=bus2, p_mw=0.05, q_mvar=0.01)

# Run power flow
result = run_power_flow(net)

if not result.get("converged", False):
    raise RuntimeError("Power flow did not converge.")

# Test line overload detection
result["line_loading_percent"][0] = 120.0

safety_result = verify_power_flow(result)

print("SAFETY VERIFICATION")
print("-------------------")
print("Safe:", safety_result["safe"])
print("Violations:", safety_result["violations"])

print("\nPOWER FLOW TEST")
print("----------------")
for key, value in result.items():
    print(key, ":", value)
