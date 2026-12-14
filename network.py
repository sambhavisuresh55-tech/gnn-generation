from dataclasses import dataclass
from typing import Optional
import math


@dataclass
class Bus:
    bus_id: int
    voltage_kv: float
    load_kw: float = 0.0
    generation_kw: float = 0.0
    voltage_pu: Optional[float] = None

    def __post_init__(self):
        if self.bus_id < 0:
            raise ValueError("Bus ID cannot be negative.")
        if self.voltage_kv <= 0:
            raise ValueError("Voltage must be positive.")
        if self.load_kw < 0 or self.generation_kw < 0:
            raise ValueError("Load and generation cannot be negative.")


@dataclass
class Line:
    line_id: int
    from_bus: int
    to_bus: int
    resistance_ohm: float
    reactance_ohm: float
    capacity_kw: float
    in_service: bool = True

    def __post_init__(self):
        if self.from_bus == self.to_bus:
            raise ValueError("A line cannot connect a bus to itself.")
        if self.resistance_ohm < 0:
            raise ValueError("Resistance cannot be negative.")
        if self.capacity_kw <= 0:
            raise ValueError("Line capacity must be positive.")


class MicrogridNetwork:

    def __init__(self):
        self.buses = {}
        self.lines = {}

    def add_bus(self, bus):
        if bus.bus_id in self.buses:
            raise ValueError(f"Bus {bus.bus_id} already exists.")
        self.buses[bus.bus_id] = bus

    def add_line(self, line):
        if line.line_id in self.lines:
            raise ValueError(f"Line {line.line_id} already exists.")

        if line.from_bus not in self.buses:
            raise ValueError("Source bus does not exist.")

        if line.to_bus not in self.buses:
            raise ValueError("Destination bus does not exist.")

        self.lines[line.line_id] = line

    def get_adjacency_list(self):
        adjacency = {bus_id: [] for bus_id in self.buses}

        for line in self.lines.values():
            if line.in_service:
                adjacency[line.from_bus].append(line.to_bus)
                adjacency[line.to_bus].append(line.from_bus)

        return adjacency

    def get_node_features(self):
        return [
            [
                bus.voltage_kv,
                bus.load_kw,
                bus.generation_kw,
                bus.voltage_pu if bus.voltage_pu is not None else 0.0
            ]
            for bus in self.buses.values()
        ]

    def get_edge_features(self):
        return [
            [
                line.resistance_ohm,
                line.reactance_ohm,
                line.capacity_kw,
                int(line.in_service)
            ]
            for line in self.lines.values()
        ]

    def summary(self):
        print("Microgrid Network Summary")
        print("-------------------------")
        print("Number of buses:", len(self.buses))
        print("Number of lines:", len(self.lines))
        print("Active lines:", sum(
            line.in_service for line in self.lines.values()
        ))
        print("Adjacency:", self.get_adjacency_list())
