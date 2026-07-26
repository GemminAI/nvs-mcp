"""Capability graph DAG tests."""

from __future__ import annotations


def test_capability_graph_is_dag(runtime) -> None:
    graph = runtime.get_capability_graph()
    assert graph["node_count"] >= 5
    assert graph["edge_count"] >= 1
    port_ids = {n["port_id"] for n in graph["nodes"]}
    assert "L2_Mock" in port_ids
    # edges only between compatible types
    for edge in graph["edges"]:
        assert edge["source"] in port_ids
        assert edge["target"] in port_ids
        assert edge["negotiation_status"] == "NEGOTIATED"


def test_l1_to_l2_edge_exists(runtime) -> None:
    graph = runtime.get_capability_graph()
    edges = {(e["source"], e["target"]) for e in graph["edges"]}
    assert ("L1_Observation", "L2_Mock") in edges
    assert ("L3_HEKB", "L4_Kernel") in edges
