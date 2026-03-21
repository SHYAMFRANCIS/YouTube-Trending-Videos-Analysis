"""Data cleaning and normalization for video metadata."""

import logging
import re
from datetime import datetime

import pandas as pd
import polars as pl

logger = logging.getLogger(__name__)


class DataCleaner:
    """Clean and normalize YouTube video metadata."""

    # ISO 8601 duration regex pattern
    DURATION_PATTERN = re.compile(
        r"P(?:(?P<years>\d+)Y)?(?:(?P<months>\d+)M)?(?:(?P<weeks>\d+)W)?"
        r"(?:(?P<days>\d+)D)?"
        r"(?:T(?:(?P<hours>\d+)H)?(?:(?P<minutes>\d+)M)?(?:(?P<seconds>\d+)S)?)?"
    )

    def __init__(self):
        """Initialize the data cleaner."""
        pass

    def clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and normalize a Pandas DataFrame.

        Args:
            df: Raw DataFrame

        Returns:
            Cleaned DataFrame
        """
        df = df.copy()

        # Remove duplicates by video_id
        df = df.drop_duplicates(subset=["video_id"], keep="first")

        # Clean text fields
        for col in ["title", "description", "channel_title"]:
            if col in df.columns:
                df[col] = df[col].fillna("").astype(str)

        # Handle missing numeric values
        numeric_cols = ["view_count", "like_count", "comment_count"]
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

        # Parse duration to seconds
        if "duration" in df.columns:
            df["duration_seconds"] = df["duration"].apply(self._parse_duration)

        # Parse published_at to datetime
        if "published_at" in df.columns:
            df["published_at"] = pd.to_datetime(df["published_at"], errors="coerce")

        # Calculate engagement metrics
        df = self._add_engagement_metrics(df)

        logger.info(f"Cleaned DataFrame: {len(df)} rows, {len(df.columns)} columns")
        return df

    def clean_dataframe_polars(self, df: pl.DataFrame) -> pl.DataFrame:
        """
        Clean and normalize a Polars DataFrame.

        Args:
            df: Raw DataFrame

        Returns:
            Cleaned DataFrame
        """
        # Remove duplicates
        df = df.unique(subset=["video_id"], keep="first")

        # Handle nulls in text columns
        for col in ["title", "description", "channel_title"]:
            if col in df.columns:
                df = df.with_columns(pl.col(col).fill_null("").cast(pl.Utf8))

        # Handle nulls in numeric columns
        numeric_cols = ["view_count", "like_count", "comment_count"]
        for col in numeric_cols:
            if col in df.columns:
                df = df.with_columns(
                    pl.col(col).cast(pl.Float64).fill_null(0).cast(pl.Int64)
                )

        # Parse duration
        if "duration" in df.columns:
            df = df.with_columns(
                pl.col("duration").map_elements(self._parse_duration, return_dtype=pl.Int64).alias("duration_seconds")
            )

        # Add engagement metrics
        df = self._add_engagement_metrics_polars(df)

        logger.info(f"Cleaned Polars DataFrame: {len(df)} rows")
        return df

    def _parse_duration(self, duration_str: str) -> int:
        """
        Parse ISO 8601 duration string to seconds.

        Args:
            duration_str: Duration string (e.g., 'PT1H2M30S')

        Returns:
            Duration in seconds
        """
        if not duration_str or not isinstance(duration_str, str):
            return 0

        match = self.DURATION_PATTERN.match(duration_str)
        if not match:
            return 0

        groups = match.groupdict()

        years = int(groups.get("years", 0) or 0)
        months = int(groups.get("months", 0) or 0)
        weeks = int(groups.get("weeks", 0) or 0)
        days = int(groups.get("days", 0) or 0)
        hours = int(groups.get("hours", 0) or 0)
        minutes = int(groups.get("minutes", 0) or 0)
        seconds = int(groups.get("seconds", 0) or 0)

        # Convert to seconds (approximate for years/months)
        total_seconds = (
            years * 365 * 24 * 3600
            + months * 30 * 24 * 3600
            + weeks * 7 * 24 * 3600
            + days * 24 * 3600
            + hours * 3600
            + minutes * 60
            + seconds
        )

        return total_seconds

    def _add_engagement_metrics(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add derived engagement metrics.

        Args:
            df: DataFrame with view/like/comment counts

        Returns:
            DataFrame with added engagement columns
        """
        # Like rate (likes per view)
        df["like_rate"] = df.apply(
            lambda x: x["like_count"] / x["view_count"] if x["view_count"] > 0 else 0,
            axis=1,
        )

        # Comment rate (comments per view)
        df["comment_rate"] = df.apply(
            lambda x: x["comment_count"] / x["view_count"] if x["view_count"] > 0 else 0,
            axis=1,
        )

        # Engagement score (likes + comments) / views
        df["engagement_score"] = df.apply(
            lambda x: (x["like_count"] + x["comment_count"]) / x["view_count"]
            if x["view_count"] > 0
            else 0,
            axis=1,
        )

        return df

    def _add_engagement_metrics_polars(self, df: pl.DataFrame) -> pl.DataFrame:
        """
        Add derived engagement metrics using Polars.

        Args:
            df: DataFrame with view/like/comment counts

        Returns:
            DataFrame with added engagement columns
        """
        df = df.with_columns(
            (
                pl.when(pl.col("view_count") > 0)
                .then(pl.col("like_count") / pl.col("view_count"))
                .otherwise(0)
            ).alias("like_rate"),
            (
                pl.when(pl.col("view_count") > 0)
                .then(pl.col("comment_count") / pl.col("view_count"))
                .otherwise(0)
            ).alias("comment_rate"),
            (
                pl.when(pl.col("view_count") > 0)
                .then((pl.col("like_count") + pl.col("comment_count")) / pl.col("view_count"))
                .otherwise(0)
            ).alias("engagement_score"),
        )

        return df

    def remove_outliers(
        self,
        df: pd.DataFrame,
        columns: list[str] | None = None,
        method: str = "iqr",
        threshold: float = 1.5,
    ) -> pd.DataFrame:
        """
        Remove outliers from specified columns.

        Args:
            df: Input DataFrame
            columns: Columns to check for outliers
            method: 'iqr' or 'zscore'
            threshold: Threshold for outlier detection

        Returns:
            DataFrame with outliers removed
        """
        df = df.copy()

        if columns is None:
            columns = ["view_count", "like_count", "comment_count"]

        for col in columns:
            if col not in df.columns:
                continue

            if method == "iqr":
                q1 = df[col].quantile(0.25)
                q3 = df[col].quantile(0.75)
                iqr = q3 - q1
                lower = q1 - threshold * iqr
                upper = q3 + threshold * iqr
                df = df[(df[col] >= lower) & (df[col] <= upper)]

            elif method == "zscore":
                from scipy import stats

                z_scores = stats.zscore(df[col])
                df = df[abs(z_scores) < threshold]

        logger.info(f"Removed outliers. Remaining rows: {len(df)}")
        return df
