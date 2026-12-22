"""
Interactive Google Maps-style Leaflet Renderer
Renders full interactive Google Maps street and satellite layers with live buses,
student pins, incident photos, primary road curves, and alternate bypass routes.
"""

import json
from typing import List, Dict, Any, Optional
from src.spatial_road_graph import BUS_STOPS_GEO


def render_google_map_html(
    *args,
    markers: Optional[List[Dict[str, Any]]] = None,
    primary_route_polyline: Optional[List[List[float]]] = None,
    alternate_routes: Optional[List[Dict[str, Any]]] = None,
    center_lat: Optional[float] = None,
    center_lon: Optional[float] = None,
    zoom: int = 11,
    height: int = 420,
    **kwargs
) -> str:
    """
    Generate an interactive Google Maps HTML component with primary & alternate roads.
    Defensively handles any argument ordering (positional or keyword) safely.
    """
    # Handle polylines dict if passed
    if "polylines" in kwargs and isinstance(kwargs["polylines"], dict):
        poly_dict = kwargs["polylines"]
        if primary_route_polyline is None:
            primary_route_polyline = poly_dict.get("primary_road", [])
        if alternate_routes is None:
            alternate_routes = poly_dict.get("alternate_routes", [])

    # Check positional args
    if args:
        if isinstance(args[0], (int, float)):
            center_lat = float(args[0])
            if len(args) > 1 and isinstance(args[1], (int, float)):
                center_lon = float(args[1])
        elif isinstance(args[0], list):
            markers = args[0]
            if len(args) > 1 and isinstance(args[1], list):
                primary_route_polyline = args[1]
            if len(args) > 2 and isinstance(args[2], list):
                alternate_routes = args[2]

    if markers is None:
        markers = kwargs.get("markers", [])
    if center_lat is None:
        center_lat = 14.5050
    if center_lon is None:
        center_lon = 74.3850
    markers_json = json.dumps(markers)
    primary_poly_json = json.dumps(primary_route_polyline or [])
    alt_routes_json = json.dumps(alternate_routes or [])
    access_route_json = json.dumps(kwargs.get("access_route") or [])
    all_stops_json = json.dumps([
        {"id": sid, "name": info["name"], "lat": info["lat"], "lon": info["lon"], "type": info.get("type", "Stop")}
        for sid, info in BUS_STOPS_GEO.items()
    ])

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
        <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
        <style>
            html, body {{
                margin: 0;
                padding: 0;
                height: 100%;
                width: 100%;
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            }}
            #map {{
                width: 100%;
                height: {height}px;
                border-radius: 12px;
                box-shadow: 0 4px 14px rgba(0,0,0,0.15);
            }}
            .custom-popup .leaflet-popup-content-wrapper {{
                border-radius: 10px;
                padding: 4px;
                box-shadow: 0 4px 16px rgba(0,0,0,0.2);
            }}
            .custom-popup .leaflet-popup-content {{
                margin: 10px 12px;
                line-height: 1.4;
                font-size: 13px;
            }}
            .marker-pulse {{
                display: inline-block;
                width: 12px;
                height: 12px;
                border-radius: 50%;
                background: #EF4444;
                box-shadow: 0 0 0 rgba(239, 68, 68, 0.6);
                animation: pulse 1.6s infinite;
            }}
            @keyframes pulse {{
                0% {{ box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.6); }}
                70% {{ box-shadow: 0 0 0 14px rgba(239, 68, 68, 0); }}
                100% {{ box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }}
            }}
            .bus-icon {{
                background: #1E3A8A;
                color: white;
                border-radius: 20px;
                padding: 4px 10px;
                font-weight: 700;
                font-size: 11px;
                border: 2px solid white;
                box-shadow: 0 2px 8px rgba(0,0,0,0.35);
                display: flex;
                align-items: center;
                gap: 5px;
                white-space: nowrap;
            }}
            .student-icon {{
                background: #0284C7;
                color: white;
                border-radius: 20px;
                padding: 4px 10px;
                font-weight: 700;
                font-size: 11px;
                border: 2px solid white;
                box-shadow: 0 2px 8px rgba(0,0,0,0.35);
                display: flex;
                align-items: center;
                gap: 5px;
                white-space: nowrap;
            }}
            .dest-icon {{
                background: #16A34A;
                color: white;
                border-radius: 20px;
                padding: 4px 10px;
                font-weight: 700;
                font-size: 11px;
                border: 2px solid white;
                box-shadow: 0 2px 8px rgba(0,0,0,0.35);
                display: flex;
                align-items: center;
                gap: 5px;
                white-space: nowrap;
            }}
            .incident-icon {{
                background: #DC2626;
                color: white;
                border-radius: 20px;
                padding: 4px 10px;
                font-weight: 700;
                font-size: 11px;
                border: 2px solid white;
                box-shadow: 0 2px 8px rgba(0,0,0,0.35);
                display: flex;
                align-items: center;
                gap: 5px;
                white-space: nowrap;
            }}
            .map-legend {{
                position: absolute;
                bottom: 12px;
                left: 12px;
                z-index: 1000;
                background: rgba(255, 255, 255, 0.94);
                padding: 8px 14px;
                border-radius: 8px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.2);
                font-size: 11px;
                line-height: 1.6;
                color: #1E293B;
                backdrop-filter: blur(4px);
            }}
            .legend-line {{
                display: inline-block;
                width: 22px;
                height: 4px;
                vertical-align: middle;
                margin-right: 6px;
                border-radius: 2px;
            }}
            .gmaps-blue-dot {{
                width: 18px;
                height: 18px;
                border-radius: 50%;
                background: #1A73E8;
                border: 3px solid #FFFFFF;
                box-shadow: 0 0 0 0 rgba(26, 115, 232, 0.55), 0 2px 6px rgba(0,0,0,0.35);
                animation: gmaps-pulse 2s infinite;
            }}
            @keyframes gmaps-pulse {{
                0%   {{ box-shadow: 0 0 0 0 rgba(26, 115, 232, 0.55), 0 2px 6px rgba(0,0,0,0.35); }}
                70%  {{ box-shadow: 0 0 0 18px rgba(26, 115, 232, 0), 0 2px 6px rgba(0,0,0,0.35); }}
                100% {{ box-shadow: 0 0 0 0 rgba(26, 115, 232, 0), 0 2px 6px rgba(0,0,0,0.35); }}
            }}
            .gmaps-locate-btn {{
                position: absolute;
                bottom: 34px;
                right: 12px;
                z-index: 1000;
                width: 40px;
                height: 40px;
                border-radius: 50%;
                background: #FFFFFF;
                border: 1px solid #E5E7EB;
                box-shadow: 0 2px 8px rgba(0,0,0,0.25);
                cursor: pointer;
                font-size: 18px;
                display: flex;
                align-items: center;
                justify-content: center;
            }}
            .gmaps-locate-btn:hover {{ background: #F3F4F6; }}
        </style>
    </head>
    <body>
        <div id="map"></div>
        <button class="gmaps-locate-btn" title="Center on My Live Location" onclick="locateMe(true)">&#127919;</button>
        <div class="map-legend">
            <div><span class="legend-line" style="background: #2563EB;"></span> <b>Primary Road:</b> NH-66 Highway Route</div>
            <div><span class="legend-line" style="background: #10B981; border-top: 2px dashed #10B981;"></span> <b>Alternate Road:</b> Coastal / Tadadi Bypass</div>
            <div><span class="legend-line" style="background: #F59E0B; border-top: 2px dotted #F59E0B;"></span> <b>Alternate Rail:</b> Konkan Railway Line</div>
            <div><span class="legend-line" style="background: #1A73E8; border-top: 2px dashed #1A73E8;"></span> <b>To Nearest Stop:</b> Route from Your Location</div>
        </div>
        <script>
            // 1. Google Maps Roadmap Layer
            var googleRoadmap = L.tileLayer('https://mt1.google.com/vt/lyrs=m&x={{x}}&y={{y}}&z={{z}}', {{
                maxZoom: 20,
                attribution: '&copy; Google Maps &bull; NWKRTC Transit'
            }});

            var googleSatellite = L.tileLayer('https://mt1.google.com/vt/lyrs=y&x={{x}}&y={{y}}&z={{z}}', {{
                maxZoom: 20,
                attribution: '&copy; Google Satellite &bull; NWKRTC Transit'
            }});

            var osmRoadmap = L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                maxZoom: 19,
                attribution: '&copy; OpenStreetMap'
            }});

            var map = L.map('map', {{
                center: [{center_lat}, {center_lon}],
                zoom: {zoom},
                layers: [googleRoadmap]
            }});

            var baseLayers = {{
                "🗺️ Google Roadmap": googleRoadmap,
                "🛰️ Google Satellite (Hybrid)": googleSatellite,
                "🌐 OpenStreetMap": osmRoadmap
            }};
            L.control.layers(baseLayers, null, {{ position: 'topright' }}).addTo(map);

            var bounds = [];

            // 2. Add Markers
            var markersData = {markers_json};
            markersData.forEach(function(m) {{
                var lat = m.lat || m.latitude;
                var lon = m.lon || m.longitude;
                if (!lat || !lon) return;

                bounds.push([lat, lon]);

                var iconHtml = "";
                var mType = m.type || m.Category || "";

                if (mType.includes("Bus")) {{
                    iconHtml = '<div class="bus-icon">🚌 ' + (m.label || m.name || m.title || "Bus") + '</div>';
                }} else if ((m.label || "").includes("My Live GPS")) {{
                    iconHtml = '<div class="gmaps-blue-dot" title="My Live Location"></div>';
                }} else if (mType.includes("Student") || mType.includes("Origin") || mType.includes("Waiting")) {{
                    iconHtml = '<div class="student-icon">📍 ' + (m.label || m.name || m.title || "Student") + '</div>';
                }} else if (mType.includes("Incident") || mType.includes("Puncture") || mType.includes("Breakdown")) {{
                    iconHtml = '<div class="incident-icon"><span class="marker-pulse"></span> 🚨 ' + (m.label || m.name || "Incident") + '</div>';
                }} else if (mType.includes("Destination")) {{
                    iconHtml = '<div class="dest-icon">🏁 ' + (m.label || m.name || "Destination") + '</div>';
                }} else {{
                    iconHtml = '<div class="student-icon">📍 ' + (m.label || m.name || "Stop") + '</div>';
                }}

                var customIcon = L.divIcon({{
                    className: 'custom-div-icon',
                    html: iconHtml,
                    iconSize: [null, null],
                    iconAnchor: [30, 15]
                }});

                var marker = L.marker([lat, lon], {{ icon: customIcon }}).addTo(map);

                var popupContent = '<div class="custom-popup">';
                popupContent += '<strong style="font-size:14px; color:#1E3A8A;">' + (m.title || m.label || m.name || "Location") + '</strong><br>';
                if (m.desc || m.description) {{
                    popupContent += '<div style="margin-top:4px; color:#334155;">' + (m.desc || m.description) + '</div>';
                }}
                if (m.speed) {{
                    popupContent += '<div style="font-size:12px; color:#10B981; margin-top:2px;">⚡ Speed: <b>' + m.speed + '</b></div>';
                }}
                if (m.delay !== undefined) {{
                    popupContent += '<div style="font-size:12px; color:#EF4444;">⏱️ Delay: <b>' + m.delay + ' mins</b></div>';
                }}
                popupContent += '<div style="font-size:11px; color:#64748B; margin-top:4px;">GPS: ' + lat.toFixed(4) + '°N, ' + lon.toFixed(4) + '°E</div>';
                popupContent += '</div>';

                marker.bindPopup(popupContent);
            }});

            // 3. Draw Primary Highway Road (Blue Polyline following road bends)
            var primaryCoords = {primary_poly_json};
            if (primaryCoords && primaryCoords.length > 1) {{
                var primaryLine = L.polyline(primaryCoords, {{
                    color: '#2563EB',
                    weight: 6,
                    opacity: 0.90,
                    lineJoin: 'round',
                    lineCap: 'round'
                }}).addTo(map);
                primaryLine.bindPopup('<b>🔵 Primary Bus Route (NH-66 Coastal Highway)</b><br>Official scheduled bus corridor');

                primaryCoords.forEach(function(c) {{ bounds.push(c); }});
            }}

            // 4. Draw Alternate Routes / Roads
            var altRoutes = {alt_routes_json};
            if (altRoutes && altRoutes.length > 0) {{
                altRoutes.forEach(function(ar) {{
                    var aLine = L.polyline(ar.coords, {{
                        color: ar.color || '#10B981',
                        weight: ar.weight || 4,
                        opacity: 0.85,
                        dashArray: ar.dash_array || '6, 8',
                        lineJoin: 'round'
                    }}).addTo(map);
                    aLine.bindPopup('<b>' + ar.name + '</b><br>' + (ar.desc || ''));
                }});
            }}

            // 5. Fit Bounds smoothly & ensure Leaflet resizes inside tabs/iframes
            if (bounds.length > 1) {{
                map.fitBounds(bounds, {{ padding: [35, 35] }});
            }}
            setTimeout(function() {{ map.invalidateSize(); }}, 250);
            setTimeout(function() {{ map.invalidateSize(); }}, 800);
            window.addEventListener('resize', function() {{ map.invalidateSize(); }});

            // 6. Google Maps-style live blue dot + translucent accuracy halo + route to nearest bus stand
            var ALL_STOPS = {all_stops_json};
            var userDotMarker = null;
            var userHaloCircle = null;
            var nearestStopLine = null;
            var nearestStopMarker = null;

            function distKm(lat1, lon1, lat2, lon2) {{
                var R = 6371.0;
                var dLat = (lat2 - lat1) * Math.PI / 180;
                var dLon = (lon2 - lon1) * Math.PI / 180;
                var a = Math.sin(dLat/2)*Math.sin(dLat/2) +
                        Math.cos(lat1*Math.PI/180)*Math.cos(lat2*Math.PI/180)*Math.sin(dLon/2)*Math.sin(dLon/2);
                return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
            }}

            function drawRouteToNearestStop(uLat, uLon, flyToUser) {{
                if (!ALL_STOPS || ALL_STOPS.length === 0) return;
                var best = ALL_STOPS[0];
                var bestD = Infinity;
                ALL_STOPS.forEach(function(st) {{
                    var d = distKm(uLat, uLon, st.lat, st.lon);
                    if (d < bestD) {{ bestD = d; best = st; }}
                }});

                if (nearestStopLine) map.removeLayer(nearestStopLine);
                if (nearestStopMarker) map.removeLayer(nearestStopMarker);

                var distLabel = bestD < 1 ? Math.round(bestD * 1000) + ' m' : bestD.toFixed(1) + ' km';
                var nsIcon = L.divIcon({{
                    className: 'custom-div-icon',
                    html: '<div class="student-icon" style="background:#1A73E8;">&#128655; Nearest: ' + best.name + ' (' + distLabel + ')</div>',
                    iconSize: [null, null],
                    iconAnchor: [40, 14]
                }});
                nearestStopMarker = L.marker([best.lat, best.lon], {{ icon: nsIcon, zIndexOffset: 900 }}).addTo(map);
                nearestStopMarker.bindPopup(
                    '<b>&#128655; Nearest Bus Stand / Stop</b><br>' +
                    '<b>' + best.name + '</b> (' + best.type + ')<br>' +
                    'Distance from you: <b>' + distLabel + '</b>'
                );

                // Draw dashed direct fallback immediately, then upgrade to real OSRM road route if reachable
                nearestStopLine = L.polyline([[uLat, uLon], [best.lat, best.lon]], {{
                    color: '#1A73E8', weight: 4, opacity: 0.85, dashArray: '6, 8'
                }}).addTo(map);
                nearestStopLine.bindPopup('<b>Route to ' + best.name + '</b> (' + distLabel + ')');

                if (bestD < 150) {{
                    var footUrl = 'https://routing.openstreetmap.de/routed-foot/route/v1/foot/' +
                        uLon + ',' + uLat + ';' + best.lon + ',' + best.lat + '?overview=full&geometries=geojson';
                    var osrmUrl = 'https://router.project-osrm.org/route/v1/driving/' +
                        uLon + ',' + uLat + ';' + best.lon + ',' + best.lat + '?overview=full&geometries=geojson';
                    fetch(footUrl)
                        .then(function(r) {{ return r.json(); }})
                        .then(function(data) {{
                            if (data && data.routes && data.routes.length > 0) return data;
                            return fetch(osrmUrl).then(function(r2) {{ return r2.json(); }});
                        }})
                        .then(function(data) {{
                            if (data && data.routes && data.routes.length > 0) {{
                                var coords = data.routes[0].geometry.coordinates.map(function(c) {{ return [c[1], c[0]]; }});
                                if (nearestStopLine) map.removeLayer(nearestStopLine);
                                nearestStopLine = L.polyline(coords, {{
                                    color: '#1A73E8', weight: 5, opacity: 0.92, dashArray: '8, 6'
                                }}).addTo(map);
                                var roadKm = (data.routes[0].distance / 1000).toFixed(1);
                                var mins = Math.max(1, Math.round(data.routes[0].duration / 60));
                                nearestStopLine.bindPopup('<b>Route to ' + best.name + '</b><br>' + roadKm + ' km (~' + mins + ' min)');
                            }}
                        }}).catch(function() {{}});
                }}

                if (flyToUser) {{
                    map.fitBounds([[uLat, uLon], [best.lat, best.lon]], {{ padding: [55, 55], maxZoom: 15 }});
                    nearestStopMarker.openPopup();
                }}
            }}

            function showUserBlueDot(uLat, uLon, accMeters, flyToUser) {{
                if (userDotMarker) map.removeLayer(userDotMarker);
                if (userHaloCircle) map.removeLayer(userHaloCircle);

                userHaloCircle = L.circle([uLat, uLon], {{
                    radius: Math.max(120, Math.min(accMeters || 250, 1500)),
                    color: '#1A73E8',
                    weight: 1,
                    opacity: 0.35,
                    fillColor: '#1A73E8',
                    fillOpacity: 0.14
                }}).addTo(map);

                var blueDotIcon = L.divIcon({{
                    className: 'custom-div-icon',
                    html: '<div class="gmaps-blue-dot"></div>',
                    iconSize: [24, 24],
                    iconAnchor: [12, 12]
                }});
                userDotMarker = L.marker([uLat, uLon], {{ icon: blueDotIcon, zIndexOffset: 1000 }}).addTo(map);
                userDotMarker.bindPopup(
                    '<b>&#128205; Your Live Location</b><br>' +
                    uLat.toFixed(5) + '°N, ' + uLon.toFixed(5) + '°E'
                );
                drawRouteToNearestStop(uLat, uLon, flyToUser);
                if (flyToUser) {{
                    userDotMarker.openPopup();
                }}
            }}

            function locateMe(flyToUser) {{
                if (navigator.geolocation) {{
                    navigator.geolocation.getCurrentPosition(
                        function(pos) {{
                            showUserBlueDot(pos.coords.latitude, pos.coords.longitude, pos.coords.accuracy, flyToUser);
                        }},
                        function() {{
                            fetch('https://ipwho.is/')
                                .then(function(r) {{ return r.json(); }})
                                .then(function(d) {{
                                    if (d && d.success && d.latitude && d.longitude) {{
                                        showUserBlueDot(d.latitude, d.longitude, 1000, flyToUser);
                                    }}
                                }}).catch(function() {{}});
                        }},
                        {{ enableHighAccuracy: true, timeout: 6000 }}
                    );
                }}
            }}
            var precomputedAccessRoute = {access_route_json};
            if (precomputedAccessRoute && precomputedAccessRoute.length > 2) {{
                nearestStopLine = L.polyline(precomputedAccessRoute, {{
                    color: '#1A73E8', weight: 5, opacity: 0.92, dashArray: '8, 6'
                }}).addTo(map);
            }}
            locateMe(false);
        </script>
    </body>
    </html>
    """
    return html
