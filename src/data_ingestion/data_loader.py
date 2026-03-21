"""Data loader for saving and loading video data in multiple formats."""

import json
import logging
from pathlib import Path
from typing import Any

import pandas as pd
import polars as pl

from .youtube_api import VideoMetadata

logger = logging.getLogger(__name__)


class DataLoader:
    """Handles saving and loading video data in JSON, CSV, and Parquet formats."""

    def __init__(self, data_dir: Path | str):
        """
        Initialize data loader.

        Args:
            data_dir: Base directory for data storage
        """
        self.data_dir = Path(data_dir)
        self.raw_dir = self.data_dir / "raw"
        self.processed_dir = self.data_dir / "processed"
        self.output_dir = self.data_dir / "output"

        # Ensure directories exist
        for dir_path in [self.raw_dir, self.processed_dir, self.output_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)

    def save_videos_json(
        self, videos: list[VideoMetadata], filename: str = "videos.json"
    ) -> Path:
        """
        Save videos to JSON file.

        Args:
            videos: List of VideoMetadata objects
            filename: Output filename

        Returns:
            Path to saved file
        """
        filepath = self.raw_dir / filename

        data = [
            {
                **video.model_dump(),
                "published_at": video.published_at.isoformat(),
            }
            for video in videos
        ]

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        logger.info(f"Saved {len(videos)} videos to {filepath}")
        return filepath

    def save_videos_csv(
        self, videos: list[VideoMetadata], filename: str = "videos.csv"
    ) -> Path:
        """
        Save videos to CSV file.

        Args:
            videos: List of VideoMetadata objects
            filename: Output filename

        Returns:
            Path to saved file
        """
        filepath = self.raw_dir / filename

        data = [
            {
                **video.model_dump(),
                "published_at": video.published_at.isoformat(),
                "tags": "|".join(video.tags),  # Flatten list for CSV
            }
            for video in videos
        ]

        df = pd.DataFrame(data)
        df.to_csv(filepath, index=False)

        logger.info(f"Saved {len(videos)} videos to {filepath}")
        return filepath

    def save_videos_parquet(
        self, videos: list[VideoMetadata], filename: str = "videos.parquet"
    ) -> Path:
        """
        Save videos to Parquet file (efficient for large datasets).

        Args:
            videos: List of VideoMetadata objects
            filename: Output filename

        Returns:
            Path to saved file
        """
        filepath = self.raw_dir / filename

        data = [
            {
                **video.model_dump(),
                "published_at": video.published_at.isoformat(),
                "tags": "|".join(video.tags),
            }
            for video in videos
        ]

        df = pd.DataFrame(data)
        df.to_parquet(filepath, index=False, engine="pyarrow")

        logger.info(f"Saved {len(videos)} videos to {filepath}")
        return filepath

    def load_videos_parquet(self, filename: str = "videos.parquet") -> pl.DataFrame:
        """
        Load videos from Parquet file using Polars.

        Args:
            filename: File to load

        Returns:
            Polars DataFrame with video data
        """
        filepath = self.raw_dir / filename
        df = pl.read_parquet(filepath)
        logger.info(f"Loaded {len(df)} videos from {filepath}")
        return df

    def load_videos_csv(self, filename: str = "videos.csv") -> pd.DataFrame:
        """
        Load videos from CSV file.

        Args:
            filename: File to load

        Returns:
            Pandas DataFrame with video data
        """
        filepath = self.raw_dir / filename
        df = pd.read_csv(filepath)
        logger.info(f"Loaded {len(df)} videos from {filepath}")
        return df

    def save_processed(
        self, df: pd.DataFrame | pl.DataFrame, filename: str
    ) -> Path:
        """
        Save processed data.

        Args:
            df: DataFrame to save (Pandas or Polars)
            filename: Output filename

        Returns:
            Path to saved file
        """
        filepath = self.processed_dir / filename

        if isinstance(df, pl.DataFrame):
            df.write_parquet(filepath)
        else:
            df.to_parquet(filepath, index=False, engine="pyarrow")

        logger.info(f"Saved processed data to {filepath}")
        return filepath

    def save_output(
        self,
        data: dict[str, Any] | pd.DataFrame | pl.DataFrame,
        filename: str,
        fmt: str = "auto",
    ) -> Path:
        """
        Save analysis output.

        Args:
            data: Data to save (dict, DataFrame)
            filename: Output filename
            fmt: Format ('json', 'csv', 'parquet', 'auto')

        Returns:
            Path to saved file
        """
        filepath = self.output_dir / filename

        if isinstance(data, dict):
            filepath = filepath.with_suffix(".json")
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        elif isinstance(data, pl.DataFrame):
            filepath = filepath.with_suffix(".parquet")
            data.write_parquet(filepath)
        elif isinstance(data, pd.DataFrame):
            filepath = filepath.with_suffix(".parquet")
            data.to_parquet(filepath, index=False, engine="pyarrow")

        logger.info(f"Saved output to {filepath}")
        return filepath
