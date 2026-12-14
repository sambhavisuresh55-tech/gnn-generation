import torch
from src.gnn.model import MicrogridGNN

# Three buses, each with four features
node_features = torch.tensor([
    [11.0, 0.0, 0.0, 1.0],
    [11.0, 100.0, 0.0, 1.0],
    [11.0, 50.0, 0.0, 1.0]
], dtype=torch.float32)

# Connections between buses
adjacency_matrix = torch.tensor([
    [0.0, 1.0, 1.0],
    [1.0, 0.0, 0.0],
    [1.0, 0.0, 0.0]
], dtype=torch.float32)

# Line connections: source bus and destination bus
edge_index = torch.tensor([
    [0, 0],
    [1, 2]
], dtype=torch.long)

# Two lines, each with four features
edge_features = torch.tensor([
    [0.2, 0.1, 200.0, 1.0],
    [0.3, 0.2, 200.0, 0.0]
], dtype=torch.float32)

# Create GNN model
model = MicrogridGNN()

# Run model
predictions = model(
    node_features,
    adjacency_matrix,
    edge_index,
    edge_features
)

print("Output shape:", predictions.shape)
print("Predictions:", predictions.detach().tolist())