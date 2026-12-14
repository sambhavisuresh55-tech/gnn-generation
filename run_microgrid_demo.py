
import sys
import pandas as pd
import torch
import pandapower as pp

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from src.gnn.model import MicrogridGNN
from src.power_system.network import Bus, Line, MicrogridNetwork
from src.power_system.converter import convert_to_pandapower
from src.power_system.power_flow import run_power_flow
from src.safety.verifier import verify_power_flow


# --------------------------------------------------
# 1. Load the generated GNN dataset
# --------------------------------------------------

nodes = pd.read_csv("data/gnn/nodes.csv")
lines = pd.read_csv("data/gnn/lines.csv")

node_columns = [
    "voltage_kv",
    "load_kw",
    "generation_kw",
    "voltage_pu"
]

edge_columns = [
    "resistance_ohm",
    "reactance_ohm",
    "capacity_kw",
    "switch_state"
]


# --------------------------------------------------
# 2. Recreate the original train/test split
# --------------------------------------------------

scenario_ids = sorted(nodes["scenario_id"].unique())

train_ids, test_ids = train_test_split(
    scenario_ids,
    test_size=0.2,
    random_state=42
)

train_nodes = nodes[nodes.scenario_id.isin(train_ids)]
train_lines = lines[lines.scenario_id.isin(train_ids)]

node_scaler = StandardScaler().fit(
    train_nodes[node_columns]
)

edge_scaler = StandardScaler().fit(
    train_lines[edge_columns]
)


# --------------------------------------------------
# 3. Select a test scenario
# --------------------------------------------------

if len(sys.argv) > 1:
    scenario_id = int(sys.argv[1])
else:
    scenario_id = int(test_ids[0])

if scenario_id not in test_ids:
    raise ValueError(
        f"Scenario {scenario_id} is not in the test set."
    )

print("\n======================================")
print("   GNN-BASED MICROGRID DEMONSTRATION")
print("======================================")

print("Scenario ID:", scenario_id)


# --------------------------------------------------
# 4. Prepare GNN input
# --------------------------------------------------

scenario_nodes = nodes[
    nodes.scenario_id == scenario_id
].sort_values("bus_id")

scenario_lines = lines[
    lines.scenario_id == scenario_id
].sort_values("line_id")

x = torch.tensor(
    node_scaler.transform(
        scenario_nodes[node_columns]
    ),
    dtype=torch.float32
)

edge_features = torch.tensor(
    edge_scaler.transform(
        scenario_lines[edge_columns]
    ),
    dtype=torch.float32
)

bus_ids = scenario_nodes.bus_id.tolist()

bus_index = {
    bus_id: index
    for index, bus_id in enumerate(bus_ids)
}

source = [
    bus_index[int(bus_id)]
    for bus_id in scenario_lines.from_bus
]

destination = [
    bus_index[int(bus_id)]
    for bus_id in scenario_lines.to_bus
]

edge_index = torch.tensor(
    [source, destination],
    dtype=torch.long
)

adjacency = torch.zeros(
    (len(bus_ids), len(bus_ids))
)

for _, line in scenario_lines.iterrows():

    if int(line.switch_state) == 1:

        i = bus_index[int(line.from_bus)]
        j = bus_index[int(line.to_bus)]

        adjacency[i, j] = 1
        adjacency[j, i] = 1


# --------------------------------------------------
# 5. Load the trained GNN
# --------------------------------------------------

model = MicrogridGNN(
    node_features=4,
    hidden_features=32
)

model.load_state_dict(
    torch.load(
        "gnn_model.pth",
        map_location="cpu"
    )
)

model.eval()


# --------------------------------------------------
# 6. Predict line switch configuration
# --------------------------------------------------

with torch.no_grad():

    scores = model(
        x,
        adjacency,
        edge_index,
        edge_features
    )

print("\n--- GNN PREDICTION ---")

print("Line prediction scores:",
      [round(float(s), 4) for s in scores])


# Only the two predefined radial configurations
valid_configurations = [
    [0, 1, 1],
    [1, 1, 0]
]

candidate_scores = []

for configuration in valid_configurations:

    score = sum(
        float(scores[i]) if configuration[i] == 1
        else -float(scores[i])
        for i in range(len(configuration))
    )

    candidate_scores.append(score)

best_index = candidate_scores.index(
    max(candidate_scores)
)

predicted_states = valid_configurations[best_index]

print("Predicted switch configuration:",
      predicted_states)

print("1 = Closed, 0 = Open")


# --------------------------------------------------
# 7. Build the predicted microgrid network
# --------------------------------------------------

network = MicrogridNetwork()

for _, bus in scenario_nodes.iterrows():

    network.add_bus(
        Bus(
            int(bus.bus_id),
            float(bus.voltage_kv),
            float(bus.load_kw),
            float(bus.generation_kw),
            float(bus.voltage_pu)
        )
    )

for index, (_, line) in enumerate(
    scenario_lines.iterrows()
):

    network.add_line(
        Line(
            int(line.line_id),
            int(line.from_bus),
            int(line.to_bus),
            float(line.resistance_ohm),
            float(line.reactance_ohm),
            float(line.capacity_kw),
            bool(predicted_states[index])
        )
    )


# --------------------------------------------------
# 8. Validate connectivity and radiality
# --------------------------------------------------

def check_topology(network):

    adjacency_list = network.get_adjacency_list()

    bus_ids = list(network.buses.keys())

    if not bus_ids:
        return False, False

    visited = set()
    stack = [bus_ids[0]]

    while stack:

        current = stack.pop()

        if current in visited:
            continue

        visited.add(current)

        for neighbour in adjacency_list[current]:

            if neighbour not in visited:
                stack.append(neighbour)

    connected = len(visited) == len(bus_ids)

    active_lines = sum(
        line.in_service
        for line in network.lines.values()
    )

    radial = (
        connected
        and active_lines == len(bus_ids) - 1
    )

    return connected, radial


print("\n--- TOPOLOGY VALIDATION ---")

connected, radial = check_topology(network)

print("Connected:", connected)
print("Radial:", radial)

if not connected or not radial:

    print("\nFINAL DECISION: REJECTED")
    print("Reason: Invalid network topology.")

    sys.exit(0)

print("Topology validation: PASSED")


# --------------------------------------------------
# 9. Run electrical power-flow analysis
# --------------------------------------------------

print("\n--- POWER FLOW ANALYSIS ---")

net = convert_to_pandapower(network)

# First bus is used as the reference/slack bus
pp.create_ext_grid(
    net,
    bus=0,
    vm_pu=1.0
)

result = run_power_flow(net)

if not result.get("converged", False):

    print("Power flow: FAILED")
    print("Reason:", result.get("error", "Did not converge."))
    print("\nFINAL DECISION: REJECTED")

    sys.exit(0)

print("Power flow: CONVERGED")

print(
    "Total real power losses:",
    round(result["total_real_losses_mw"], 6),
    "MW"
)


# --------------------------------------------------
# 10. Check electrical safety constraints
# --------------------------------------------------

active_indices = [
    index
    for index, line in enumerate(network.lines.values())
    if line.in_service
]

result["line_loading_percent"] = [
    result["line_loading_percent"][index]
    for index in active_indices
]

safety = verify_power_flow(result)

print("\n--- SAFETY VERIFICATION ---")

print("Voltage limits: 0.95 - 1.05 p.u.")
print("Maximum line loading: 100%")

print("\nBus voltages:")

for index, voltage in enumerate(
    result["bus_voltage_pu"]
):

    print(
        f"Bus {index + 1}: {voltage:.4f} p.u."
    )

print("\nActive line loading:")

for index, loading in enumerate(
    result["line_loading_percent"]
):

    print(
        f"Line {index + 1}: {loading:.2f}%"
    )

if safety["safe"]:

    print("\nElectrical safety: PASSED")

else:

    print("\nElectrical safety: FAILED")

    for violation in safety["violations"]:
        print(" -", violation)


# --------------------------------------------------
# 11. Final decision
# --------------------------------------------------

print("\n======================================")

if connected and radial and safety["safe"]:

    print("FINAL DECISION: ACCEPTED")
    print("Predicted configuration passed all checks.")

else:

    print("FINAL DECISION: REJECTED")
    print("Predicted configuration failed safety checks.")

print("======================================")
