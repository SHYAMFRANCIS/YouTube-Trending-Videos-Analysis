"""Tests for data cleaner."""

import pandas as pd
import pytest

from src.preprocessing.cleaner import DataCleaner


@pytest.fixture
def sample_df():
    """Create sample DataFrame for testing."""
    return pd.DataFrame(
        {
            "video_id": ["v1", "v2", "v3", "v1"],  # Duplicate v1
            "title": ["Test 1", "Test 2", "Test 3", "Test 1"],
            "view_count": [1000, 2000, 3000, 1000],
            "like_count": [100, 200, 300, 100],
            "comment_count": [10, 20, 30, 10],
            "duration": ["PT1M", "PT2M", "PT3M", "PT1M"],
            "published_at": [
                "2024-01-01T00:00:00Z",
                "2024-01-02T00:00:00Z",
                "2024-01-03T00:00:00Z",
                "2024-01-01T00:00:00Z",
            ],
        }
    )


class TestDataCleaner:
    """Tests for DataCleaner."""

    def test_remove_duplicates(self, sample_df):
        """Test duplicate removal."""
        cleaner = DataCleaner()
        cleaned = cleaner.clean_dataframe(sample_df)

        assert len(cleaned) == 3  # One duplicate removed

    def test_parse_duration(self, sample_df):
        """Test duration parsing."""
        cleaner = DataCleaner()
        cleaned = cleaner.clean_dataframe(sample_df)

        assert "duration_seconds" in cleaned.columns
        assert cleaned.loc[0, "duration_seconds"] == 60  # PT1M = 60 seconds
        assert cleaned.loc[1, "duration_seconds"] == 120  # PT2M = 120 seconds

    def test_add_engagement_metrics(self, sample_df):
        """Test engagement metric calculation."""
        cleaner = DataCleaner()
        cleaned = cleaner.clean_dataframe(sample_df)

        assert "like_rate" in cleaned.columns
        assert "comment_rate" in cleaned.columns
        assert "engagement_score" in cleaned.columns

        # like_rate = likes / views
        assert cleaned.loc[0, "like_rate"] == 0.1  # 100/1000

    def test_handle_missing_values(self):
        """Test handling of missing values."""
        df = pd.DataFrame(
            {
                "video_id": ["v1", "v2"],
                "title": ["Test", None],
                "view_count": [1000, None],
                "like_count": [None, 200],
                "comment_count": [10, 20],
                "duration": ["PT1M", "PT2M"],
                "published_at": ["2024-01-01", "2024-01-02"],
            }
        )

        cleaner = DataCleaner()
        cleaned = cleaner.clean_dataframe(df)

        assert cleaned["view_count"].isnull().sum() == 0
        assert cleaned["like_count"].isnull().sum() == 0

    def test_parse_complex_duration(self):
        """Test parsing complex ISO 8601 duration."""
        cleaner = DataCleaner()

        # PT1H2M30S = 1 hour, 2 minutes, 30 seconds = 3750 seconds
        assert cleaner._parse_duration("PT1H2M30S") == 3750

        # PT0S = 0 seconds
        assert cleaner._parse_duration("PT0S") == 0

        # Invalid duration
        assert cleaner._parse_duration("invalid") == 0

        # None duration
        assert cleaner._parse_duration(None) == 0

    def test_remove_outliers_iqr(self):
        """Test outlier removal using IQR method."""
        df = pd.DataFrame(
            {
                "video_id": [f"v{i}" for i in range(10)],
                "view_count": [100, 200, 300, 400, 500, 600, 700, 800, 900, 10000],  # 10000 is outlier
            }
        )

        cleaner = DataCleaner()
        cleaned = cleaner.remove_outliers(df, columns=["view_count"], method="iqr")

        # Outlier should be removed
        assert len(cleaned) < len(df)
        assert 10000 not in cleaned["view_count"].values
