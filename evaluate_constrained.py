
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


# 1. Load dataset
nodes = pd.read_csv("data/gnn/nodes.csv")
lines = pd.read_csv("data/gnn/lines.csv")

node_columns = [
    "voltage_kv", "load_kw", "generation_kw", "voltage_pu"
]

edge_columns = [
    "resistance_ohm", "reactance_ohm",
    "capacity_kw", "switch_state"
]


# 2. Recreate the original training/test split
scenario_ids = sorted(nodes["scenario_id"].unique())

train_ids, test_ids = train_test_split(
    scenario_ids,
    test_size=0.2,
    random_state=42
)

train_nodes = nodes[nodes.scenario_id.isin(train_ids)]
train_lines = lines[lines.scenario_id.isin(train_ids)]

node_scaler = StandardScaler().fit(train_nodes[node_columns])
edge_scaler = StandardScaler().fit(train_lines[edge_columns])


# 3. Load trained model
model = MicrogridGNN(node_features=4, hidden_features=32)

model.load_state_dict(
    torch.load("gnn_model.pth", map_location="cpu")
)

model.eval()


# 4. Prepare graph inputs
def create_graph(scenario_id):

    n = nodes[
        nodes.scenario_id == scenario_id
    ].sort_values("bus_id")

    l = lines[
        lines.scenario_id == scenario_id
    ].sort_values("line_id")

    x = torch.tensor(
        node_scaler.transform(n[node_columns]),
        dtype=torch.float32
    )

    edge_features = torch.tensor(
        edge_scaler.transform(l[edge_columns]),
        dtype=torch.float32
    )

    bus_ids = n.bus_id.tolist()
    bus_index = {
        bus_id: i for i, bus_id in enumerate(bus_ids)
    }

    source = [
        bus_index[int(v)] for v in l.from_bus
    ]

    destination = [
        bus_index[int(v)] for v in l.to_bus
    ]

    edge_index = torch.tensor(
        [source, destination],
        dtype=torch.long
    )

    adjacency = torch.zeros(
        (len(bus_ids), len(bus_ids))
    )

    for _, line in l.iterrows():

        if int(line.switch_state) == 1:

            i = bus_index[int(line.from_bus)]
            j = bus_index[int(line.to_bus)]

            adjacency[i, j] = 1
            adjacency[j, i] = 1

    return x, adjacency, edge_index, edge_features


# 5. Allowed radial configurations
valid_configurations = [
    [0, 1, 1],
    [1, 1, 0]
]


# 6. Evaluate constrained predictions
correct_topologies = 0
safe_predictions = 0
unsafe_predictions = 0

print("\n===== CONSTRAINT-AWARE GNN EVALUATION =====")

for scenario_id in test_ids:

    x, adjacency, edge_index, edge_features = create_graph(
        scenario_id
    )

    with torch.no_grad():

        scores = model(
            x,
            adjacency,
            edge_index,
            edge_features
        )

    # Select the valid configuration with the highest total score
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

    actual = lines[
        lines.scenario_id == scenario_id
    ].sort_values("line_id")

    actual_states = (
        actual.target_switch_state.astype(int).tolist()
    )

    if predicted_states == actual_states:
        correct_topologies += 1

    # 7. Build predicted network
    network = MicrogridNetwork()

    scenario_nodes = nodes[
        nodes.scenario_id == scenario_id
    ].sort_values("bus_id")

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

    for index, (_, line) in enumerate(actual.iterrows()):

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

    # 8. Run power flow
    net = convert_to_pandapower(network)

    pp.create_ext_grid(net, bus=0, vm_pu=1.0)

    result = run_power_flow(net)

    if not result.get("converged", False):

        unsafe_predictions += 1

        print(
            f"Scenario {scenario_id}: "
            "Power flow did not converge."
        )

        continue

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

    if safety["safe"]:

        safe_predictions += 1

    else:

        unsafe_predictions += 1

        print(f"\nSafety violation in scenario {scenario_id}")
        print("Predicted configuration:", predicted_states)
        print("Violations:", safety["violations"])


# 9. Final report
total = len(test_ids)

print("\n===== FINAL RESULTS =====")

print("Test scenarios:", total)

print(
    "Complete topology accuracy:",
    round(100 * correct_topologies / total, 2),
    "%"
)

print(
    "Electrically safe predictions:",
    safe_predictions
)

print(
    "Unsafe predictions:",
    unsafe_predictions
)

print(
    "Safety pass rate:",
    round(100 * safe_predictions / total, 2),
    "%"
)
