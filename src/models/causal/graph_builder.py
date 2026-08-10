import networkx as nx

def build_manufacturing_causal_graph() -> nx.DiGraph:
    """
    Builds the domain-knowledge causal graph for manufacturing failure modes,
    as defined in the project blueprint. Edges represent known causal
    relationships: cause -> effect.
    """
    G = nx.DiGraph()

    edges = [
        ("bearing_wear", "vibration_increase"),
        ("vibration_increase", "motor_temperature_increase"),
        ("motor_temperature_increase", "motor_efficiency_drop"),
        ("motor_efficiency_drop", "production_quality_drop"),

        ("cooling_efficiency_drop", "motor_temperature_increase"),
        ("ambient_humidity", "cooling_efficiency_drop"),

        ("conveyor_speed", "production_quality_drop"),
        ("raw_material_quality", "production_quality_drop"),

        ("bearing_wear", "motor_temperature_increase"),
    ]

    G.add_edges_from(edges)
    return G

def get_upstream_factors(graph: nx.DiGraph, observed_node: str) -> list:
    """
    Returns all ancestor nodes (potential root causes) for a given observed
    symptom node, ordered by graph distance (closest/most direct causes first).
    """
    if observed_node not in graph:
        return []

    ancestors = nx.ancestors(graph, observed_node)
    distances = {}
    for node in ancestors:
        try:
            distances[node] = nx.shortest_path_length(graph, node, observed_node)
        except nx.NetworkXNoPath:
            continue

    return sorted(distances.items(), key=lambda x: x[1])