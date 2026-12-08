"""
One-time OSMnx Road Network Graph Builder for Uttara Kannada District.
Downloads OpenStreetMap road topology in a single Overpass XML query,
builds the graph with osmnx.graph_from_xml(), and caches it as GraphML.
"""
import os
import tempfile
import requests
import osmnx as ox

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_PATH = os.path.join(BASE_DIR, "data", "uttara_kannada_osm.graphml")


def build_and_save():
    # Bounding box: south, west, north, east (Kumta, Gokarna, Ankola, Karwar, Honnavar, Bhatkal, Siddapura)
    query = """
    [out:xml][timeout:45];
    (
      way["highway"~"^(trunk|trunk_link|primary|primary_link|secondary|secondary_link)$"](13.97,74.12,14.83,74.90);
    );
    (._;>;);
    out body;
    """
    endpoints = [
        "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
        "https://overpass.private.coffee/api/interpreter",
    ]
    xml_bytes = None
    for ep in endpoints:
        try:
            print(f"Fetching Uttara Kannada OSM XML from {ep}...")
            r = requests.post(
                ep,
                data={"data": query},
                headers={"User-Agent": "GTFS-Transit-Project/1.0"},
                timeout=45,
            )
            if r.status_code == 200 and b"<osm" in r.content[:500]:
                xml_bytes = r.content
                print(f"Downloaded {len(xml_bytes) // 1024} KB of OSM XML!")
                break
            else:
                print(f"{ep} returned status {r.status_code}")
        except Exception as e:
            print(f"{ep} error: {e}")

    if not xml_bytes:
        raise RuntimeError("Could not download OSM XML from Overpass endpoints.")

    with tempfile.NamedTemporaryFile(suffix=".osm", delete=False) as tmp:
        tmp.write(xml_bytes)
        tmp_path = tmp.name

    try:
        G = ox.graph_from_xml(tmp_path, simplify=True, retain_all=False)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    ox.save_graphml(G, OUT_PATH)
    size_kb = os.path.getsize(OUT_PATH) // 1024
    print(f"Saved OSMnx GraphML -> {OUT_PATH} ({len(G.nodes)} nodes, {len(G.edges)} edges, {size_kb} KB)")


if __name__ == "__main__":
    build_and_save()
