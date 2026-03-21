"""Tests for EDA module."""

import pandas as pd
import pytest

from src.analysis.eda import EDA


@pytest.fixture
def sample_df():
    """Create sample DataFrame for testing."""
    return pd.DataFrame(
        {
            "video_id": [f"v{i}" for i in range(10)],
            "title": [f"Video {i}" for i in range(10)],
            "channel_title": [f"Channel {i % 3}" for i in range(10)],
            "view_count": [1000, 2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000],
            "like_count": [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000],
            "comment_count": [10, 20, 30, 40, 50, 60, 70, 80, 90, 100],
            "category_id": ["10", "10", "20", "20", "10", "20", "10", "20", "10", "20"],
            "engagement_score": [0.11, 0.22, 0.33, 0.44, 0.55, 0.66, 0.77, 0.88, 0.99, 1.1],
            "published_at": pd.date_range("2024-01-01", periods=10),
        }
    )


@pytest.fixture
def eda(sample_df):
    """Create EDA instance."""
    return EDA(sample_df)


class TestEDA:
    """Tests for EDA class."""

    def test_summary_statistics(self, eda):
        """Test summary statistics generation."""
        stats = eda.summary_statistics()

        assert isinstance(stats, pd.DataFrame)
        assert "count" in stats.index
        assert "mean" in stats.index
        assert "std" in stats.index

    def test_correlation_matrix(self, eda):
        """Test correlation matrix calculation."""
        corr = eda.correlation_matrix()

        assert isinstance(corr, pd.DataFrame)
        assert corr.shape[0] == corr.shape[1]  # Square matrix
        assert all(corr.values[i][i] == 1.0 for i in range(len(corr)))  # Diagonal should be 1

    def test_plot_correlation_heatmap(self, eda):
        """Test correlation heatmap creation."""
        fig = eda.plot_correlation_heatmap()

        assert fig is not None
        assert len(fig.data) > 0

    def test_plot_distribution(self, eda):
        """Test distribution plot creation."""
        fig = eda.plot_distribution("view_count")

        assert fig is not None

    def test_plot_distribution_invalid_column(self, eda):
        """Test distribution plot with invalid column."""
        with pytest.raises(ValueError):
            eda.plot_distribution("nonexistent_column")

    def test_plot_top_categories(self, eda):
        """Test top categories plot."""
        fig = eda.plot_top_categories(top_n=5)

        assert fig is not None

    def test_plot_engagement_scatter(self, eda):
        """Test engagement scatter plot."""
        fig = eda.plot_engagement_scatter()

        assert fig is not None
        assert len(fig.data) >= 0

    def test_plot_time_series(self, eda):
        """Test time series plot."""
        fig = eda.plot_time_series(date_col="published_at", metric="view_count")

        assert fig is not None

    def test_generate_full_report(self, eda):
        """Test full report generation."""
        report = eda.generate_full_report()

        assert isinstance(report, dict)
        assert "summary_stats" in report
        assert "correlation_matrix" in report
        assert "shape" in report
        assert "columns" in report
        assert "null_counts" in report

        assert report["shape"][0] == 10  # 10 rows
