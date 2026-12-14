
from src.power_system.network import Bus, Line, MicrogridNetwork


def create_test_network():
    network = MicrogridNetwork()

    network.add_bus(Bus(1, 11, load_kw=100))
    network.add_bus(Bus(2, 11, load_kw=50))
    network.add_bus(Bus(3, 11, generation_kw=200))

    network.add_line(Line(1, 1, 2, 0.2, 0.1, 150))
    network.add_line(Line(2, 2, 3, 0.3, 0.15, 150))

    return network


def test_network_creation():
    network = create_test_network()

    assert len(network.buses) == 3
    assert len(network.lines) == 2


def test_node_features():
    network = create_test_network()

    features = network.get_node_features()

    assert len(features) == 3
    assert all(len(row) == 4 for row in features)


def test_edge_features():
    network = create_test_network()

    features = network.get_edge_features()

    assert len(features) == 2
    assert all(len(row) == 4 for row in features)


def test_network_adjacency():
    network = create_test_network()

    adjacency = network.get_adjacency_list()

    assert 2 in adjacency[1]
    assert 1 in adjacency[2]
    assert 3 in adjacency[2]
    assert 2 in adjacency[3]
