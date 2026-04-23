#!/usr/bin/env python3
"""
YouTube Trending Videos Analysis - Main Entry Point

This script demonstrates the complete pipeline:
1. Fetch trending videos from YouTube API
2. Clean and process the data
3. Perform EDA
4. Generate visualizations

Usage:
    uv run main.py
"""

import json
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
import pandas as pd

from src.data_ingestion.youtube_api import YouTubeAPIClient
from src.data_ingestion.data_loader import DataLoader
from src.preprocessing.cleaner import DataCleaner
from src.preprocessing.nlp_processor import NLPProcessor
from src.analysis.eda import EDA
from src.visualization.dashboard import Dashboard

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()


def main() -> None:
    """Main execution pipeline."""
    # Configuration
    api_key = os.getenv("YOUTUBE_API_KEY")
    region_code = os.getenv("DEFAULT_REGION", "US")
    category_id = os.getenv("DEFAULT_CATEGORY_ID", "0")

    if not api_key or api_key == "your_api_key_here":
        logger.error(
            "YouTube API key not configured. "
            "Please set YOUTUBE_API_KEY in your .env file. "
            "Get one from: https://console.cloud.google.com/apis/credentials"
        )
        logger.info("Running in demo mode with sample data...")
        run_demo_mode()
        return

    # Initialize components
    client = YouTubeAPIClient(api_key=api_key)
    data_dir = Path(__file__).parent / "data"
    loader = DataLoader(data_dir)
    cleaner = DataCleaner()
    nlp = NLPProcessor()

    # Step 1: Fetch trending videos
    logger.info(f"Fetching trending videos for region: {region_code}")
    videos = client.get_trending_videos(
        region_code=region_code,
        category_id=category_id,
        max_results=50,
    )
    logger.info(f"Fetched {len(videos)} videos")

    # Step 2: Save raw data
    loader.save_videos_parquet(videos)
    logger.info("Saved raw data to parquet")

    # Step 3: Load and clean data
    df = loader.load_videos_parquet()
    # Avoid Polars->pandas conversion path that requires optional pyarrow runtime dependency.
    df_clean = pd.DataFrame(cleaner.clean_dataframe_polars(df).to_dicts())
    logger.info(f"Cleaned data shape: {df_clean.shape}")

    # Step 4: NLP processing
    df_clean = nlp.create_text_features(df_clean, "title")
    logger.info("Added text features")

    # Step 5: EDA
    output_dir = data_dir / "output"
    eda = EDA(df_clean, output_dir=output_dir)

    # Generate correlation heatmap
    fig_corr = eda.plot_correlation_heatmap(save=True)
    logger.info("Generated correlation heatmap")

    # Generate engagement scatter
    fig_eng = eda.plot_engagement_scatter(save=True)
    logger.info("Generated engagement scatter plot")

    # Step 6: Create dashboard
    dashboard = Dashboard(df_clean, title="YouTube Trending Analysis")
    dashboard.create_full_dashboard(save_path=output_dir / "dashboard.html")
    logger.info(f"Dashboard saved to {output_dir / 'dashboard.html'}")

    # Step 7: Save summary JSON for frontend
    summary = {
        "videos": len(df_clean),
        "views": int(df_clean["view_count"].sum()),
        "likes": int(df_clean["like_count"].sum()),
        "engagement": float(df_clean["engagement_score"].mean()),
    }
    with open(output_dir / "summary.json", "w") as f:
        json.dump(summary, f, indent=4)
    logger.info(f"Summary JSON saved to {output_dir / 'summary.json'}")

    # Print summary
    print("\n" + "=" * 60)
    print("ANALYSIS COMPLETE")
    print("=" * 60)
    print(f"Total videos analyzed: {len(df_clean)}")
    print(f"Total views: {df_clean['view_count'].sum():,}")
    print(f"Total likes: {df_clean['like_count'].sum():,}")
    print(f"Avg engagement score: {df_clean['engagement_score'].mean():.4f}")
    print(f"\nOutputs saved to: {output_dir}")
    print("=" * 60)


def run_demo_mode() -> None:
    """Run in demo mode with sample data for testing."""
    from datetime import datetime, timedelta

    logger.info("Generating sample data for demo...")

    # Generate synthetic data
    n_videos = 100
    base_date = datetime.now()

    data = {
        "video_id": [f"video_{i}" for i in range(n_videos)],
        "title": [
            f"Amazing Video Title #{i} - You Won't Believe This!"
            if i % 5 == 0
            else f"Regular Video Content {i}"
            for i in range(n_videos)
        ],
        "description": [f"Description for video {i} with some #tags" for i in range(n_videos)],
        "channel_title": [f"Channel {chr(65 + i % 10)}" for i in range(n_videos)],
        "category_id": [str(i % 10) for i in range(n_videos)],
        "published_at": [
            (base_date - timedelta(days=i)).isoformat() for i in range(n_videos)
        ],
        "view_count": [10000 * (i % 20 + 1) for i in range(n_videos)],
        "like_count": [500 * (i % 15 + 1) for i in range(n_videos)],
        "comment_count": [50 * (i % 10 + 1) for i in range(n_videos)],
        "duration": ["PT5M30S"] * n_videos,
        "tags": [["tag1", "tag2", "trending"] for _ in range(n_videos)],
        "thumbnail_url": ["https://example.com/thumb.jpg"] * n_videos,
        "channel_id": [f"channel_{i % 10}" for i in range(n_videos)],
    }

    df = pd.DataFrame(data)

    # Process data
    cleaner = DataCleaner()
    df_clean = cleaner.clean_dataframe(df)

    nlp = NLPProcessor()
    df_clean = nlp.create_text_features(df_clean, "title")

    # Create output directory
    output_dir = Path(__file__).parent / "data" / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Generate EDA
    eda = EDA(df_clean, output_dir=output_dir)
    eda.plot_correlation_heatmap(save=True)
    eda.plot_engagement_scatter(save=True)

    # Generate dashboard
    dashboard = Dashboard(df_clean, title="YouTube Trending Analysis (Demo)")
    dashboard.create_full_dashboard(save_path=output_dir / "dashboard.html")

    # Save summary JSON for frontend
    summary = {
        "videos": len(df_clean),
        "views": int(df_clean["view_count"].sum()),
        "likes": int(df_clean["like_count"].sum()),
        "engagement": float(df_clean["engagement_score"].mean()),
    }
    with open(output_dir / "summary.json", "w") as f:
        json.dump(summary, f, indent=4)
    logger.info(f"Summary JSON saved to {output_dir / 'summary.json'}")

    print("\n" + "=" * 60)
    print("DEMO MODE - ANALYSIS COMPLETE")
    print("=" * 60)
    print(f"Total videos analyzed: {len(df_clean)}")
    print(f"Total views: {df_clean['view_count'].sum():,}")
    print(f"Total likes: {df_clean['like_count'].sum():,}")
    print(f"Avg engagement score: {df_clean['engagement_score'].mean():.4f}")
    print(f"\nOutputs saved to: {output_dir}")
    print("\nNote: This is demo data. Configure YOUTUBE_API_KEY in .env for real data.")
    print("=" * 60)


if __name__ == "__main__":
    main()
