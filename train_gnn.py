
import pandas as pd
import torch
import torch.nn as nn
import json

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from src.gnn.model import MicrogridGNN

# 1. Load dataset
nodes = pd.read_csv("data/gnn/nodes.csv")
lines = pd.read_csv("data/gnn/lines.csv")

# 2. Feature columns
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

# 3. Split scenarios
scenario_ids = nodes["scenario_id"].unique()

train_ids, test_ids = train_test_split(
    scenario_ids,
    test_size=0.2,
    random_state=42
)

# 4. Fit scalers using training data only
train_nodes = nodes[nodes["scenario_id"].isin(train_ids)]
train_lines = lines[lines["scenario_id"].isin(train_ids)]

node_scaler = StandardScaler().fit(
    train_nodes[node_columns]
)

edge_scaler = StandardScaler().fit(
    train_lines[edge_columns]
)

# 5. Save preprocessing information
scaler_data = {
    "node_columns": node_columns,
    "edge_columns": edge_columns,
    "node_mean": node_scaler.mean_.tolist(),
    "node_scale": node_scaler.scale_.tolist(),
    "edge_mean": edge_scaler.mean_.tolist(),
    "edge_scale": edge_scaler.scale_.tolist()
}

with open("scaler_parameters.json", "w") as file:
    json.dump(scaler_data, file, indent=4)

print("Scaler parameters saved.")

# 6. Create graph tensors
def create_graph(scenario_id):

    scenario_nodes = nodes[
        nodes["scenario_id"] == scenario_id
    ].sort_values("bus_id")

    scenario_lines = lines[
        lines["scenario_id"] == scenario_id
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

    bus_ids = scenario_nodes["bus_id"].tolist()

    bus_index = {
        bus_id: i for i, bus_id in enumerate(bus_ids)
    }

    source = [
        bus_index[int(bus)]
        for bus in scenario_lines["from_bus"]
    ]

    destination = [
        bus_index[int(bus)]
        for bus in scenario_lines["to_bus"]
    ]

    edge_index = torch.tensor(
        [source, destination],
        dtype=torch.long
    )

    adjacency = torch.zeros(
        (len(bus_ids), len(bus_ids))
    )

    for _, line in scenario_lines.iterrows():

        if int(line["switch_state"]) == 1:

            i = bus_index[int(line["from_bus"])]
            j = bus_index[int(line["to_bus"])]

            adjacency[i, j] = 1
            adjacency[j, i] = 1

    targets = torch.tensor(
        scenario_lines["target_switch_state"].values,
        dtype=torch.float32
    )

    return (
        x,
        adjacency,
        edge_index,
        edge_features,
        targets
    )


# 7. Create model
model = MicrogridGNN(
    node_features=4,
    hidden_features=32
)

criterion = nn.BCEWithLogitsLoss()

optimizer = torch.optim.Adam(
    model.parameters(),
    lr=0.005
)

# 8. Train model
EPOCHS = 100

for epoch in range(EPOCHS):

    model.train()
    total_loss = 0

    for scenario_id in train_ids:

        x, adjacency, edge_index, edge_features, targets = (
            create_graph(scenario_id)
        )

        optimizer.zero_grad()

        predictions = model(
            x,
            adjacency,
            edge_index,
            edge_features
        )

        loss = criterion(predictions, targets)

        loss.backward()
        optimizer.step()

        total_loss += loss.item()

    if (epoch + 1) % 10 == 0:

        average_loss = total_loss / len(train_ids)

        print(
            f"Epoch {epoch + 1}/{EPOCHS}, "
            f"Loss: {average_loss:.4f}"
        )


# 9. Evaluate model
model.eval()

correct = 0
total = 0

with torch.no_grad():

    for scenario_id in test_ids:

        x, adjacency, edge_index, edge_features, targets = (
            create_graph(scenario_id)
        )

        predictions = model(
            x,
            adjacency,
            edge_index,
            edge_features
        )

        predicted_states = (
            predictions >= 0
        ).float()

        correct += (
            predicted_states == targets
        ).sum().item()

        total += targets.numel()

accuracy = 100 * correct / total

print("\n===== GNN TRAINING COMPLETE =====")
print(f"Training scenarios: {len(train_ids)}")
print(f"Testing scenarios: {len(test_ids)}")
print(f"Test edge accuracy: {accuracy:.2f}%")


# 10. Save trained model
torch.save(
    model.state_dict(),
    "gnn_model.pth"
)

print("Model saved as gnn_model.pth")
print("Scaler saved as scaler_parameters.json")
