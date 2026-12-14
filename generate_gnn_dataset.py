
import os
import random
import pandas as pd
import pandapower as pp

from src.power_system.network import (
    Bus,
    Line,
    MicrogridNetwork
)

from src.power_system.converter import convert_to_pandapower
from src.power_system.power_flow import run_power_flow
from src.optimization.baseline import optimize_reconfiguration


# -----------------------------------
# SETTINGS
# -----------------------------------

NUMBER_OF_SCENARIOS = 100
OUTPUT_FOLDER = "data/gnn"

random.seed(42)


# -----------------------------------
# CREATE MICROGRID
# -----------------------------------

def create_network():

    network = MicrogridNetwork()

    network.add_bus(Bus(1, 0.4))
    network.add_bus(Bus(2, 0.4))
    network.add_bus(Bus(3, 0.4))

    network.add_line(
        Line(1, 1, 2, 0.02, 0.01, 200)
    )

    network.add_line(
        Line(2, 2, 3, 0.02, 0.01, 200)
    )

    network.add_line(
        Line(3, 1, 3, 0.03, 0.015, 200, False)
    )

    return network


# -----------------------------------
# GENERATE ONE SCENARIO
# -----------------------------------

def generate_scenario(scenario_id):

    network = create_network()

    # Generate operating conditions
    load_2 = random.uniform(20, 100)
    load_3 = random.uniform(20, 100)
    generation = random.uniform(100, 250)

    network.buses[2].load_kw = load_2
    network.buses[3].load_kw = load_3
    network.buses[3].generation_kw = generation

    # Choose a valid initial radial configuration.
    # Each configuration has exactly two closed lines.
    initial_configurations = [
        (1, 1, 0),
        (1, 0, 1),
        (0, 1, 1)
    ]

    initial_states = random.choice(initial_configurations)

    for line_id, state in zip(
        network.lines.keys(),
        initial_states
    ):
        network.lines[line_id].in_service = bool(state)

    # --------------------------------
    # INITIAL POWER FLOW
    # --------------------------------

    net = convert_to_pandapower(network)

    slack_index = list(network.buses).index(1)

    pp.create_ext_grid(
        net,
        bus=slack_index,
        vm_pu=1.0
    )

    initial_result = run_power_flow(net)

    if not initial_result["converged"]:
        print(f"Scenario {scenario_id}: Initial power flow failed")
        return None, None

    # --------------------------------
    # SAVE INITIAL NODE FEATURES
    # --------------------------------

    node_records = []

    for bus_index, (bus_id, bus) in enumerate(
        network.buses.items()
    ):

        node_records.append({
            "scenario_id": scenario_id,
            "bus_id": bus_id,
            "voltage_kv": bus.voltage_kv,
            "load_kw": bus.load_kw,
            "generation_kw": bus.generation_kw,
            "voltage_pu": initial_result["bus_voltage_pu"][bus_index]
        })

    # --------------------------------
    # RUN OPTIMIZER
    # --------------------------------

    result = optimize_reconfiguration(
        network,
        switchable_line_ids=[1, 2, 3],
        slack_bus_id=1
    )

    if result["best_configuration"] is None:
        print(f"Scenario {scenario_id}: No safe configuration")
        return None, None

    best = result["best_configuration"]

    # --------------------------------
    # SAVE LINE FEATURES AND TARGETS
    # --------------------------------

    target_states = {
        line_id: int(line_id in best["closed_lines"])
        for line_id in network.lines
    }

    line_records = []

    for line_id, line in network.lines.items():

        line_records.append({
            "scenario_id": scenario_id,
            "line_id": line_id,
            "from_bus": line.from_bus,
            "to_bus": line.to_bus,
            "resistance_ohm": line.resistance_ohm,
            "reactance_ohm": line.reactance_ohm,
            "capacity_kw": line.capacity_kw,
            "switch_state": int(initial_states[line_id - 1]),
            "target_switch_state": target_states[line_id]
        })

    return node_records, line_records


# -----------------------------------
# GENERATE COMPLETE DATASET
# -----------------------------------

def main():

    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    all_nodes = []
    all_lines = []

    successful = 0

    for scenario_id in range(
        1, NUMBER_OF_SCENARIOS + 1
    ):

        nodes, lines = generate_scenario(scenario_id)

        if nodes is None:
            continue

        all_nodes.extend(nodes)
        all_lines.extend(lines)

        successful += 1

        print(
            f"Scenario {scenario_id}: Generated successfully"
        )

    # Save CSV files
    nodes_df = pd.DataFrame(all_nodes)
    lines_df = pd.DataFrame(all_lines)

    nodes_df.to_csv(
        os.path.join(OUTPUT_FOLDER, "nodes.csv"),
        index=False
    )

    lines_df.to_csv(
        os.path.join(OUTPUT_FOLDER, "lines.csv"),
        index=False
    )

    print("\n===== DATASET GENERATION COMPLETE =====")
    print("Successful scenarios:", successful)
    print("Node records:", len(nodes_df))
    print("Line records:", len(lines_df))
    print("Output folder:", OUTPUT_FOLDER)


if __name__ == "__main__":
    main()
