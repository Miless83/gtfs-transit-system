"""
Full Training and Initialization Pipeline
Generates GTFS static feed, trains all ML models, evaluates benchmarks,
and prepares serialized artifacts for the Streamlit dashboard.
"""

import sys
import os

# Ensure project root is on sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
if os.path.isdir(r"D:\site_packages") and r"D:\site_packages" not in sys.path:
    sys.path.append(r"D:\site_packages")

from src.gtfs_engine import GTFSEngine
from src.feature_engineering import save_historical_dataset
from src.delay_models import DelayModelPipeline

def main():
    print("=" * 60)
    print("STEP 1: Generating Static GTFS Feed & Zip Bundle...")
    print("=" * 60)
    engine = GTFSEngine()
    engine.generate_static_gtfs()
    zip_path = engine.create_gtfs_zip()
    print(f"GTFS zip bundle saved: {zip_path}")

    print("\n" + "=" * 60)
    print("STEP 2: Synthesizing Spatial-Temporal Historical Dataset...")
    print("=" * 60)
    df = save_historical_dataset()
    print(f"Dataset generated with {len(df)} samples across 17 spatial-temporal features.")

    print("\n" + "=" * 60)
    print("STEP 3: Training & Benchmarking Machine Learning Models...")
    print("=" * 60)
    pipeline = DelayModelPipeline()
    metrics = pipeline.train_and_evaluate_all(df)

    print("\n" + "=" * 60)
    print("TRAINING PIPELINE COMPLETE! All models & GTFS assets ready.")
    print("=" * 60)

if __name__ == "__main__":
    main()
