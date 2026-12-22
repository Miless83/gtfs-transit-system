"""Automated tests for src/spatial_road_graph.py."""

import os
import networkx as nx
import pytest

from src.spatial_road_graph import (
    BUS_STOPS_GEO,
    SpatialRoadNetworkGraph,
    haversine_distance_km,
)


def test_haversine_distance_identity_and_symmetry():
    gok = BUS_STOPS_GEO["STP_GOK_01"]
    kum = BUS_STOPS_GEO["STP_KUM_01"]

    assert haversine_distance_km(gok["lat"], gok["lon"], gok["lat"], gok["lon"]) == pytest.approx(
        0.0, abs=1e-9
    )

    d_forward = haversine_distance_km(gok["lat"], gok["lon"], kum["lat"], kum["lon"])
    d_reverse = haversine_distance_km(kum["lat"], kum["lon"], gok["lat"], gok["lon"])
    assert d_forward > 10.0
    assert d_forward == pytest.approx(d_reverse, rel=1e-9)


def test_all_20_stops_snapped():
    net = SpatialRoadNetworkGraph()

    assert len(BUS_STOPS_GEO) == 20
    assert set(net.stop_snapped_nodes.keys()) == set(BUS_STOPS_GEO.keys())
    for stop_id, snap in net.stop_snapped_nodes.items():
        assert snap["road_node"] in net.graph.nodes, f"{stop_id} snapped to missing node"
        assert snap["snap_offset_km"] >= 0.0


@pytest.mark.parametrize(
    "origin,dest",
    [
        ("STP_GOK_01", "STP_KUM_01"),  # coastal corridor
        ("STP_KUM_01", "STP_AGH_01"),  # estuary corridor
        ("STP_KUM_01", "STP_SID_01"),  # ghat corridor
    ],
)
def test_corridor_segment_metrics_and_spatial_features_alias(origin, dest):
    net = SpatialRoadNetworkGraph()
    metrics = net.compute_segment_metrics(origin, dest)
    alias_metrics = net.compute_spatial_features(origin, dest)

    assert metrics == alias_metrics
    assert metrics["road_distance_km"] >= metrics["euclidean_distance_km"] * 0.85
    assert metrics["tortuosity_ratio"] > 0
    assert len(metrics["path_nodes"]) >= 2
    assert metrics["estimated_free_flow_speed_kmh"] > 0


def test_osmnx_graphml_routing_and_networkx_fallback():
    net = SpatialRoadNetworkGraph()
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    graphml_path = os.path.join(repo_root, "data", "uttara_kannada_osm.graphml")

    if os.path.exists(graphml_path) and net.osm_undirected is not None:
        osm_metrics = net.compute_segment_metrics("STP_GOK_01", "STP_KUM_01")
        assert osm_metrics["graph_source"] == "OSMnx (uttara_kannada_osm.graphml)"
        assert len(osm_metrics["path_nodes"]) >= 2
    else:
        # Exercise the OSMnx routing branch deterministically with a synthetic MultiGraph
        synthetic_osm = nx.MultiGraph()
        synthetic_osm.add_edge(1, 2, length=12000.0, highway="trunk")
        synthetic_osm.add_edge(2, 3, length=11500.0, highway="secondary")
        net.osm_undirected = synthetic_osm
        net.osm_snapped_nodes = {"STP_GOK_01": 1, "STP_KUM_01": 3}
        osm_metrics = net.compute_segment_metrics("STP_GOK_01", "STP_KUM_01")
        assert osm_metrics["graph_source"] == "OSMnx (uttara_kannada_osm.graphml)"
        assert osm_metrics["path_nodes"] == [1, 2, 3]

    # Now explicitly verify deterministic NetworkX fallback
    net.osm_undirected = None
    fb_first = net.compute_segment_metrics("STP_GOK_01", "STP_KUM_01")
    fb_second = net.compute_segment_metrics("STP_GOK_01", "STP_KUM_01")

    assert "graph_source" not in fb_first
    assert fb_first == fb_second
    assert fb_first["road_distance_km"] > 0
    assert len(fb_first["path_nodes"]) >= 2


def test_same_stop_and_unknown_stop_edge_cases():
    net = SpatialRoadNetworkGraph()
    net.osm_undirected = None

    same = net.compute_segment_metrics("STP_KUM_01", "STP_KUM_01")
    assert same["euclidean_distance_km"] == 0.0
    assert same["road_distance_km"] == 0.0
    assert same["dominant_road_type"] == "urban_terminal"
    assert len(same["path_nodes"]) == 1

    unknown = net.compute_segment_metrics("STP_UNKNOWN_1", "STP_UNKNOWN_2")
    assert unknown["origin_stop"] == "STP_UNKNOWN_1"
    assert unknown["destination_stop"] == "STP_UNKNOWN_2"
    assert unknown["road_distance_km"] > 0
    assert len(unknown["path_nodes"]) >= 2
