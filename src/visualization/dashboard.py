"""Interactive dashboard for YouTube video analysis."""

import logging
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

logger = logging.getLogger(__name__)


class Dashboard:
    """Interactive dashboard for YouTube trending analysis."""

    def __init__(self, df: pd.DataFrame, title: str = "YouTube Trending Analysis"):
        """
        Initialize dashboard.

        Args:
            df: DataFrame with video data
            title: Dashboard title
        """
        self.df = df
        self.title = title

    def create_summary_cards(self) -> go.Figure:
        """
        Create summary statistics cards.

        Returns:
            Plotly Figure with summary metrics
        """
        df = self.df

        metrics = {
            "Total Videos": len(df),
            "Total Views": df["view_count"].sum() if "view_count" in df.columns else 0,
            "Total Likes": df["like_count"].sum() if "like_count" in df.columns else 0,
            "Avg Views": df["view_count"].mean() if "view_count" in df.columns else 0,
            "Avg Likes": df["like_count"].mean() if "like_count" in df.columns else 0,
            "Avg Engagement": df["engagement_score"].mean() if "engagement_score" in df.columns else 0,
        }

        fig = go.Figure()

        fig.add_trace(
            go.Table(
                header=dict(
                    values=["Metric", "Value"],
                    fill_color="paleturquoise",
                    align="left",
                    font=dict(size=14, color="white"),
                ),
                cells=dict(
                    values=[
                        list(metrics.keys()),
                        [f"{v:,.0f}" if isinstance(v, (int, float)) else str(v) for v in metrics.values()],
                    ],
                    fill_color="lavender",
                    align="left",
                ),
            )
        )

        fig.update_layout(
            title="Summary Statistics",
            height=400,
        )

        return fig

    def create_views_likes_scatter(self) -> go.Figure:
        """
        Create views vs likes scatter plot.

        Returns:
            Plotly Figure
        """
        if "view_count" not in self.df.columns or "like_count" not in self.df.columns:
            return go.Figure().add_annotation(text="Missing view_count or like_count columns")

        fig = px.scatter(
            self.df,
            x="view_count",
            y="like_count",
            hover_data=["title", "channel_title"],
            title="Views vs Likes",
            log_x=True,
            log_y=True,
            color="engagement_score" if "engagement_score" in self.df.columns else None,
        )

        fig.update_layout(height=500)

        return fig

    def create_category_distribution(self) -> go.Figure:
        """
        Create category distribution bar chart.

        Returns:
            Plotly Figure
        """
        if "category_id" not in self.df.columns:
            return go.Figure().add_annotation(text="Missing category_id column")

        category_counts = self.df["category_id"].value_counts().head(15)

        fig = px.bar(
            x=category_counts.index.astype(str),
            y=category_counts.values,
            title="Top 15 Categories by Video Count",
            labels={"x": "Category ID", "y": "Count"},
        )

        fig.update_layout(height=500)

        return fig

    def create_engagement_distribution(self) -> go.Figure:
        """
        Create engagement score distribution.

        Returns:
            Plotly Figure
        """
        if "engagement_score" not in self.df.columns:
            return go.Figure().add_annotation(text="Missing engagement_score column")

        fig = px.histogram(
            self.df,
            x="engagement_score",
            nbins=50,
            title="Engagement Score Distribution",
            marginal="box",
        )

        fig.update_layout(height=500)

        return fig

    def create_top_channels(self, top_n: int = 10) -> go.Figure:
        """
        Create top channels by total views.

        Args:
            top_n: Number of top channels to show

        Returns:
            Plotly Figure
        """
        if "channel_title" not in self.df.columns or "view_count" not in self.df.columns:
            return go.Figure().add_annotation(text="Missing channel_title or view_count columns")

        channel_views = (
            self.df.groupby("channel_title")["view_count"]
            .sum()
            .sort_values(ascending=False)
            .head(top_n)
        )

        fig = px.bar(
            x=channel_views.values,
            y=channel_views.index,
            orientation="h",
            title=f"Top {top_n} Channels by Total Views",
            labels={"x": "Total Views", "y": "Channel"},
        )

        fig.update_layout(height=500)

        return fig

    def create_full_dashboard(self, save_path: Path | str | None = None) -> go.Figure:
        """
        Create complete dashboard with all visualizations.

        Args:
            save_path: Optional path to save HTML file

        Returns:
            Plotly Figure with subplots
        """
        # Create individual plots
        fig = make_subplots(
            rows=2,
            cols=2,
            subplot_titles=[
                "Views vs Likes",
                "Category Distribution",
                "Engagement Distribution",
                "Top Channels",
            ],
            specs=[
                [{"type": "scatter"}, {"type": "bar"}],
                [{"type": "histogram"}, {"type": "bar"}],
            ],
            vertical_spacing=0.15,
        )

        # Views vs Likes
        if "view_count" in self.df.columns and "like_count" in self.df.columns:
            fig.add_trace(
                go.Scatter(
                    x=self.df["view_count"],
                    y=self.df["like_count"],
                    mode="markers",
                    name="Videos",
                    marker=dict(size=8, opacity=0.6),
                ),
                row=1,
                col=1,
            )

        # Category Distribution
        if "category_id" in self.df.columns:
            category_counts = self.df["category_id"].value_counts().head(10)
            fig.add_trace(
                go.Bar(
                    x=category_counts.index.astype(str),
                    y=category_counts.values,
                    name="Categories",
                ),
                row=1,
                col=2,
            )

        # Engagement Distribution
        if "engagement_score" in self.df.columns:
            fig.add_trace(
                go.Histogram(
                    x=self.df["engagement_score"],
                    name="Engagement",
                    nbinsx=50,
                ),
                row=2,
                col=1,
            )

        # Top Channels
        if "channel_title" in self.df.columns and "view_count" in self.df.columns:
            channel_views = (
                self.df.groupby("channel_title")["view_count"]
                .sum()
                .sort_values(ascending=False)
                .head(10)
            )
            fig.add_trace(
                go.Bar(
                    x=channel_views.values,
                    y=channel_views.index,
                    orientation="h",
                    name="Channels",
                ),
                row=2,
                col=2,
            )

        fig.update_layout(
            title=self.title,
            height=900,
            showlegend=False,
        )

        if save_path:
            save_path = Path(save_path)
            save_path.parent.mkdir(parents=True, exist_ok=True)
            fig.write_html(save_path)
            logger.info(f"Dashboard saved to {save_path}")

        return fig

    def create_time_series_dashboard(
        self,
        date_col: str = "published_at",
        metric: str = "view_count",
        save_path: Path | str | None = None,
    ) -> go.Figure:
        """
        Create time-series dashboard.

        Args:
            date_col: Date column name
            metric: Metric to plot
            save_path: Optional path to save HTML

        Returns:
            Plotly Figure
        """
        if date_col not in self.df.columns or metric not in self.df.columns:
            return go.Figure().add_annotation(text=f"Missing {date_col} or {metric} column")

        df = self.df.copy()
        df[date_col] = pd.to_datetime(df[date_col])
        daily = df.groupby(df[date_col].dt.date)[metric].sum().reset_index()

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=daily[date_col],
                y=daily[metric],
                mode="lines+markers",
                name=metric,
            )
        )

        fig.update_layout(
            title=f"{metric} over Time",
            xaxis_title="Date",
            yaxis_title=metric,
            height=500,
        )

        if save_path:
            save_path = Path(save_path)
            save_path.parent.mkdir(parents=True, exist_ok=True)
            fig.write_html(save_path)
            logger.info(f"Time series dashboard saved to {save_path}")

        return fig
