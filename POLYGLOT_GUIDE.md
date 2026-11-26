# Real-Time GTFS Transit Intelligence System — Multi-Language Architecture

This system has been implemented across **5 core programming languages**, with each language handling a specialized layer of transit computation, simulation, and user interfaces:

---

## Language Ecosystem & Architecture

| Language | Directory / File | Core Responsibility |
| :--- | :--- | :--- |
| **Python** | [`app.py`](file:///D:/gtfs_transit_system/app.py) & [`src/`](file:///D:/gtfs_transit_system/src) | Full Streamlit Web Application, ML Spatial-Temporal Delay Forecasting, GTFS Engine, and Live Timetable Parser. |
| **HTML / JS / CSS** | [`web_html/index.html`](file:///D:/gtfs_transit_system/web_html/index.html) | Standalone, zero-dependency browser application with Google Maps (Leaflet), live ETA countdown, 1-tap student check-ins, and teacher radar. |
| **C (C99)** | [`src_c/gtfs_engine.c`](file:///D:/gtfs_transit_system/src_c/gtfs_engine.c) | High-speed spatial geodesic Haversine distance engine, corridor waypoint traversal, binary timetable departure lookups, and memory-efficient telemetry tracking. |
| **C++ (C++17)** | [`src_cpp/TransitRouter.cpp`](file:///D:/gtfs_transit_system/src_cpp/TransitRouter.cpp) | Object-oriented corridor graph routing, chronometric arrival forecasting, multi-modal transfer solver (Konkan Railway & Shared Pool), and active fleet telemetry. |
| **Java (Java SE 11+)**| [`src_java/TransitIntelligenceSystem.java`](file:///D:/gtfs_transit_system/src_java/TransitIntelligenceSystem.java) | Enterprise transit service backend, student safety check-in management, faculty command radar, and JSON microservice API. |

---

## 1. HTML / JavaScript / CSS (Zero-Dependency Web Portal)
- **Location:** [`D:\gtfs_transit_system\web_html\index.html`](file:///D:/gtfs_transit_system/web_html/index.html)
- **How to Run:**
  1. Simply navigate to `D:\gtfs_transit_system\web_html\` in Windows File Explorer.
  2. **Double-click `index.html`** to open directly in Google Chrome, Microsoft Edge, or Firefox.
- **Key Features:**
  - Interactive Google Maps Leaflet layer following NH-66 curves.
  - Live clock ticking and auto-syncing bus telemetry every 5 seconds.
  - Student Portal: 1-tap commute updates ("Waiting", "Boarded", "Reached", "Puncture").
  - Teacher Portal: Live 12-bus fleet radar, student roster, and incident alerts.

---

## 2. Python (Streamlit Live App)
- **Location:** [`D:\gtfs_transit_system\app.py`](file:///D:/gtfs_transit_system/app.py)
- **How to Run:**
  - Double-click [`run_app.bat`](file:///D:/gtfs_transit_system/run_app.bat) or press `F5` in VS Code.
  - Or run in terminal:
    ```cmd
    set PYTHONPATH=D:\gtfs_transit_system;D:\site_packages
    python -m streamlit run app.py
    ```
  - Open: **`http://localhost:8501`**

---

## 3. C (C99 High-Performance Engine)
- **Location:** [`D:\gtfs_transit_system\src_c\gtfs_engine.c`](file:///D:/gtfs_transit_system/src_c/gtfs_engine.c)
- **How to Compile & Run:**
  - Double-click [`src_c\build_c.bat`](file:///D:/gtfs_transit_system/src_c/build_c.bat)
  - Or with GCC / MinGW:
    ```bash
    cd D:\gtfs_transit_system\src_c
    gcc -std=c99 -O2 gtfs_engine.c -o gtfs_engine.exe -lm
    gtfs_engine.exe
    ```
  - Or with Microsoft Visual C++ (`cl`):
    ```cmd
    cl gtfs_engine.c
    gtfs_engine.exe
    ```

---

## 4. C++ (C++17 OOP Transit Router)
- **Location:** [`D:\gtfs_transit_system\src_cpp\TransitRouter.cpp`](file:///D:/gtfs_transit_system/src_cpp/TransitRouter.cpp)
- **How to Compile & Run:**
  - Double-click [`src_cpp\build_cpp.bat`](file:///D:/gtfs_transit_system/src_cpp/build_cpp.bat)
  - Or with G++:
    ```bash
    cd D:\gtfs_transit_system\src_cpp
    g++ -std=c++17 -O2 TransitRouter.cpp -o TransitRouter.exe
    TransitRouter.exe
    ```
  - Or with MSVC (`cl`):
    ```cmd
    cl /std:c++17 /EHsc TransitRouter.cpp
    TransitRouter.exe
    ```

---

## 5. Java (Enterprise Transit Service)
- **Location:** [`D:\gtfs_transit_system\src_java\TransitIntelligenceSystem.java`](file:///D:/gtfs_transit_system/src_java/TransitIntelligenceSystem.java)
- **How to Compile & Run:**
  - Double-click [`src_java\run_java.bat`](file:///D:/gtfs_transit_system/src_java/run_java.bat)
  - Or with JDK:
    ```cmd
    cd D:\gtfs_transit_system\src_java
    javac TransitIntelligenceSystem.java
    java TransitIntelligenceSystem
    ```
