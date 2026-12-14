
import torch
from src.gnn.model import MicrogridGNN

nodes = torch.tensor([
    [11.0, 0.0, 0.0, 1.0],
    [11.0, 100.0, 0.0, 1.0],
    [11.0, 50.0, 0.0, 1.0]
], dtype=torch.float32)

adjacency = torch.tensor([
    [0., 1., 0.],
    [1., 0., 1.],
    [0., 1., 0.]
], dtype=torch.float32)

# Lines: 1-2 and 2-3
edge_index = torch.tensor([
    [0, 1],
    [1, 2]
], dtype=torch.long)

# Resistance, reactance, capacity, switch status
# Illustrative test values, not real network specifications
edge_features = torch.tensor([
    [0.2, 0.15, 200.0, 1.0],
    [0.2, 0.15, 200.0, 1.0]
], dtype=torch.float32)

model = MicrogridGNN()

scores = model(nodes, adjacency, edge_index, edge_features)

print("Number of lines:", len(scores))
print("Line scores:", scores.detach().tolist())
