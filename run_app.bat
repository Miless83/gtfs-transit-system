@echo off
title Real-Time GTFS Transit Intelligence System
color 0A
echo.
echo  =========================================================
echo   Real-Time GTFS Transit Intelligence System
echo   Spatial-Temporal Bus Delay Forecasting
echo  =========================================================
echo.
echo  Starting Streamlit dashboard...
echo  Open your browser at: http://localhost:8501
echo.
set PYTHONPATH=D:\gtfs_transit_system
cd /d D:\gtfs_transit_system
python -m streamlit run app.py --server.port 8501
pause
