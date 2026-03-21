"""Exploratory Data Analysis for YouTube trending videos."""

import logging
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

logger = logging.getLogger(__name__)


class EDA:
    """Exploratory Data Analysis for YouTube video data."""

    def __init__(self, df: pd.DataFrame, output_dir: Path | str | None = None):
        """
        Initialize EDA.

        Args:
            df: DataFrame with video data
            output_dir: Directory to save plots (optional)
        """
        self.df = df
        self.output_dir = Path(output_dir) if output_dir else None

        if self.output_dir:
            self.output_dir.mkdir(parents=True, exist_ok=True)

    def summary_statistics(self) -> pd.DataFrame:
        """
        Generate summary statistics for numeric columns.

        Returns:
            DataFrame with summary statistics
        """
        numeric_cols = self.df.select_dtypes(include=["number"]).columns

        stats = self.df[numeric_cols].describe()

        # Add additional metrics
        skewness = self.df[numeric_cols].skew()
        kurtosis = self.df[numeric_cols].kurtosis()

        stats.loc["skewness"] = skewness
        stats.loc["kurtosis"] = kurtosis

        logger.info("Generated summary statistics")
        return stats

    def correlation_matrix(self) -> pd.DataFrame:
        """
        Calculate correlation matrix for numeric columns.

        Returns:
            Correlation matrix DataFrame
        """
        numeric_cols = ["view_count", "like_count", "comment_count", "duration_seconds"]
        available_cols = [c for c in numeric_cols if c in self.df.columns]

        corr_matrix = self.df[available_cols].corr()

        logger.info("Calculated correlation matrix")
        return corr_matrix

    def plot_correlation_heatmap(self, save: bool = False) -> go.Figure:
        """
        Create correlation heatmap.

        Args:
            save: Whether to save the plot

        Returns:
            Plotly Figure
        """
        corr = self.correlation_matrix()

        fig = px.imshow(
            corr,
            text_auto=".2f",
            aspect="auto",
            color_continuous_scale="RdBu_r",
            title="Correlation Matrix",
        )

        if save and self.output_dir:
            fig.write_html(self.output_dir / "correlation_heatmap.html")
            logger.info("Saved correlation heatmap")

        return fig

    def plot_distribution(
        self, column: str, save: bool = False
    ) -> go.Figure:
        """
        Plot distribution of a numeric column.

        Args:
            column: Column name
            save: Whether to save the plot

        Returns:
            Plotly Figure
        """
        if column not in self.df.columns:
            raise ValueError(f"Column '{column}' not found")

        fig = px.histogram(
            self.df,
            x=column,
            nbins=50,
            title=f"Distribution of {column}",
            marginal="box",
        )

        fig.update_layout(showlegend=False)

        if save and self.output_dir:
            fig.write_html(self.output_dir / f"{column}_distribution.html")

        return fig

    def plot_top_categories(self, top_n: int = 10, save: bool = False) -> go.Figure:
        """
        Plot top video categories by count.

        Args:
            top_n: Number of top categories to show
            save: Whether to save the plot

        Returns:
            Plotly Figure
        """
        if "category_id" not in self.df.columns:
            raise ValueError("Column 'category_id' not found")

        category_counts = self.df["category_id"].value_counts().head(top_n)

        fig = px.bar(
            x=category_counts.values,
            y=category_counts.index.astype(str),
            orientation="h",
            title=f"Top {top_n} Video Categories",
            labels={"x": "Count", "y": "Category ID"},
        )

        if save and self.output_dir:
            fig.write_html(self.output_dir / "top_categories.html")

        return fig

    def plot_engagement_scatter(self, save: bool = False) -> go.Figure:
        """
        Create scatter plot of views vs likes.

        Args:
            save: Whether to save the plot

        Returns:
            Plotly Figure
        """
        required_cols = ["view_count", "like_count"]
        for col in required_cols:
            if col not in self.df.columns:
                raise ValueError(f"Column '{col}' not found")

        fig = px.scatter(
            self.df,
            x="view_count",
            y="like_count",
            hover_data=["title", "channel_title"],
            title="Views vs Likes",
            log_x=True,
            log_y=True,
        )

        if save and self.output_dir:
            fig.write_html(self.output_dir / "engagement_scatter.html")

        return fig

    def plot_time_series(
        self,
        date_col: str = "published_at",
        metric: str = "view_count",
        freq: str = "D",
        save: bool = False,
    ) -> go.Figure:
        """
        Create time series plot of a metric.

        Args:
            date_col: Date column name
            metric: Metric to aggregate
            freq: Resampling frequency ('D'=day, 'W'=week, 'M'=month)
            save: Whether to save the plot

        Returns:
            Plotly Figure
        """
        if date_col not in self.df.columns:
            raise ValueError(f"Column '{date_col}' not found")

        df = self.df.copy()
        df[date_col] = pd.to_datetime(df[date_col])
        df = df.set_index(date_col)

        resampled = df.resample(freq)[metric].sum()

        fig = px.line(
            x=resampled.index,
            y=resampled.values,
            title=f"{metric} over Time ({freq})",
            labels={"x": "Date", "y": metric},
        )

        if save and self.output_dir:
            fig.write_html(self.output_dir / f"{metric}_timeseries.html")

        return fig

    def generate_full_report(self) -> dict[str, Any]:
        """
        Generate comprehensive EDA report.

        Returns:
            Dictionary with all analysis results
        """
        report = {
            "summary_stats": self.summary_statistics().to_dict(),
            "correlation_matrix": self.correlation_matrix().to_dict(),
            "shape": self.df.shape,
            "columns": list(self.df.columns),
            "null_counts": self.df.isnull().sum().to_dict(),
        }

        logger.info("Generated full EDA report")
        return report
