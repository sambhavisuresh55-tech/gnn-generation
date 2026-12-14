from src.power_system.network import Bus, Line, MicrogridNetwork
from src.optimization.baseline import optimize_reconfiguration

graph = MicrogridNetwork()

# Three buses
graph.add_bus(Bus(1, 11))
graph.add_bus(Bus(2, 11, load_kw=100))
graph.add_bus(Bus(3, 11, load_kw=50))

# Two normal lines and one alternative tie-line
graph.add_line(Line(1, 1, 2, 0.2, 0.15, 200))
graph.add_line(Line(2, 2, 3, 0.2, 0.15, 200))
graph.add_line(Line(3, 1, 3, 0.3, 0.2, 200, False))

result = optimize_reconfiguration(
    graph,
    switchable_line_ids=[1, 2, 3],
    slack_bus_id=1
)

print("\nRECONFIGURATION RESULTS")
print("-----------------------")
print("Configurations tested:", result["tested_configurations"])
print("Safe configurations:", result["safe_configurations"])
print("Best configuration:")
print(result["best_configuration"])
print("\nORIGINAL LINE STATES")
for line_id, line in graph.lines.items():
    print(f"Line {line_id}: {line.in_service}")