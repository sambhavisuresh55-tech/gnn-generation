import pandapower as pp

def run_power_flow(network):
    """
    Run AC power-flow analysis on a pandapower network.
    """

    try:
        pp.runpp(network)

        return {
            "converged": network.converged,
            "bus_voltage_pu": network.res_bus.vm_pu.tolist(),
            "bus_voltage_angle": network.res_bus.va_degree.tolist(),
            "line_loading_percent": network.res_line.loading_percent.tolist(),
            "total_real_losses_mw": float(network.res_line.pl_mw.sum())
        }

    except pp.LoadflowNotConverged:
        return {
            "converged": False,
            "error": "Power-flow calculation did not converge."
        }
