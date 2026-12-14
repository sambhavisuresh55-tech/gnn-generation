import pandapower as pp
import math


def convert_to_pandapower(graph):
    net = pp.create_empty_network()
    bus_mapping = {}

    # Create buses and their loads/generation
    for bus_id, bus in graph.buses.items():
        bus_mapping[bus_id] = pp.create_bus(
            net,
            vn_kv=bus.voltage_kv,
            name=f"Bus {bus_id}"
        )

        if bus.load_kw > 0:
            pp.create_load(
                net,
                bus=bus_mapping[bus_id],
                p_mw=bus.load_kw / 1000,
                q_mvar=0
            )

        if bus.generation_kw > 0:
            pp.create_sgen(
                net,
                bus=bus_mapping[bus_id],
                p_mw=bus.generation_kw / 1000,
                q_mvar=0
            )

    # Create physical line models
    for line in graph.lines.values():
        voltage_kv = graph.buses[line.from_bus].voltage_kv

        if not math.isclose(
            voltage_kv,
            graph.buses[line.to_bus].voltage_kv
        ):
            raise ValueError("Connected buses must have equal voltage levels.")

        max_current_ka = (
            line.capacity_kw / 1000
        ) / (math.sqrt(3) * voltage_kv)

        pp.create_line_from_parameters(
            net,
            from_bus=bus_mapping[line.from_bus],
            to_bus=bus_mapping[line.to_bus],
            length_km=1.0,
            r_ohm_per_km=line.resistance_ohm,
            x_ohm_per_km=line.reactance_ohm,
            c_nf_per_km=0,
            max_i_ka=max_current_ka,
            in_service=line.in_service,
            name=f"Line {line.line_id}"
        )

    return net
