"""Time-series prediction for trend forecasting."""

import logging
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

logger = logging.getLogger(__name__)


class TrendPredictor:
    """Time-series model for predicting video trends."""

    def __init__(self, horizon: int = 7):
        """
        Initialize trend predictor.

        Args:
            horizon: Prediction horizon in days
        """
        self.horizon = horizon
        self.model = GradientBoostingRegressor(
            n_estimators=100,
            max_depth=5,
            learning_rate=0.1,
            random_state=42,
        )
        self.feature_columns: list[str] = []
        self.target_column: str = ""

    def create_time_features(self, df: pd.DataFrame, date_col: str) -> pd.DataFrame:
        """
        Create time-based features.

        Args:
            df: Input DataFrame
            date_col: Date column name

        Returns:
            DataFrame with time features
        """
        df = df.copy()
        df[date_col] = pd.to_datetime(df[date_col])

        df["day_of_week"] = df[date_col].dt.dayofweek
        df["day_of_month"] = df[date_col].dt.day
        df["month"] = df[date_col].dt.month
        df["year"] = df[date_col].dt.year
        df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)

        return df

    def create_lag_features(
        self,
        df: pd.DataFrame,
        target_col: str,
        lags: list[int] | None = None,
    ) -> pd.DataFrame:
        """
        Create lag features for time-series.

        Args:
            df: Input DataFrame
            target_col: Column to create lags for
            lags: List of lag periods

        Returns:
            DataFrame with lag features
        """
        df = df.copy()

        if lags is None:
            lags = [1, 3, 7, 14]

        for lag in lags:
            df[f"{target_col}_lag_{lag}"] = df[target_col].shift(lag)

        # Rolling statistics
        for window in [7, 14]:
            df[f"{target_col}_rolling_mean_{window}"] = (
                df[target_col].rolling(window=window).mean()
            )
            df[f"{target_col}_rolling_std_{window}"] = (
                df[target_col].rolling(window=window).std()
            )

        return df

    def prepare_data(
        self,
        df: pd.DataFrame,
        target_col: str,
        date_col: str = "published_at",
    ) -> tuple[pd.DataFrame, pd.Series]:
        """
        Prepare data for time-series prediction.

        Args:
            df: Input DataFrame
            target_col: Target column to predict
            date_col: Date column

        Returns:
            Tuple of (features DataFrame, target Series)
        """
        df = df.copy()
        self.target_column = target_col

        # Sort by date
        df = df.sort_values(date_col)

        # Create time features
        df = self.create_time_features(df, date_col)

        # Aggregate daily data if needed
        if len(df) > 0:
            daily = df.groupby(date_col).agg(
                {
                    target_col: "sum",
                    "view_count": "sum" if target_col != "view_count" else "sum",
                    "like_count": "sum",
                }
            ).reset_index()

            # Create lag features
            daily = self.create_lag_features(daily, target_col)

            # Drop rows with NaN from lag features
            daily = daily.dropna()

            # Prepare features
            self.feature_columns = [
                c for c in daily.columns
                if c not in [target_col, date_col]
            ]

            X = daily[self.feature_columns]
            y = daily[target_col]

            return X, y

        return pd.DataFrame(), pd.Series()

    def train(
        self,
        df: pd.DataFrame,
        target_col: str = "view_count",
        date_col: str = "published_at",
        test_size: float = 0.2,
    ) -> dict[str, float]:
        """
        Train the prediction model.

        Args:
            df: Training DataFrame
            target_col: Target column
            date_col: Date column
            test_size: Test set proportion

        Returns:
            Dictionary with evaluation metrics
        """
        X, y = self.prepare_data(df, target_col, date_col)

        if len(X) == 0:
            raise ValueError("No valid data for training")

        # Time-series split (no shuffling)
        split_idx = int(len(X) * (1 - test_size))

        X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
        y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]

        # Train model
        self.model.fit(X_train, y_train)

        # Predict
        y_pred = self.model.predict(X_test)

        # Calculate metrics
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)

        logger.info(f"Training complete. MAE: {mae:.2f}, RMSE: {rmse:.2f}, R2: {r2:.4f}")

        return {
            "mae": mae,
            "rmse": rmse,
            "r2": r2,
            "train_size": len(X_train),
            "test_size": len(X_test),
        }

    def predict(self, df: pd.DataFrame) -> np.ndarray:
        """
        Make predictions.

        Args:
            df: DataFrame with features

        Returns:
            Array of predictions
        """
        X, _ = self.prepare_data(df, self.target_column)
        return self.model.predict(X)

    def forecast_next_period(
        self,
        df: pd.DataFrame,
        target_col: str = "view_count",
        date_col: str = "published_at",
    ) -> float:
        """
        Forecast the next time period.

        Args:
            df: Historical data
            target_col: Target column
            date_col: Date column

        Returns:
            Forecast value
        """
        X, _ = self.prepare_data(df, target_col, date_col)

        # Use last known features to predict next period
        last_row = X.iloc[[-1]]

        return float(self.model.predict(last_row)[0])

    def get_feature_importance(self) -> pd.DataFrame:
        """
        Get feature importance scores.

        Returns:
            DataFrame with feature importances
        """
        importance = self.model.feature_importances_

        return pd.DataFrame(
            {"feature": self.feature_columns, "importance": importance}
        ).sort_values("importance", ascending=False)

    def save(self, path: Path | str) -> None:
        """Save model to disk."""
        import pickle

        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "wb") as f:
            pickle.dump(
                {
                    "model": self.model,
                    "feature_columns": self.feature_columns,
                    "target_column": self.target_column,
                    "horizon": self.horizon,
                },
                f,
            )

        logger.info(f"Model saved to {path}")

    @classmethod
    def load(cls, path: Path | str) -> "TrendPredictor":
        """Load model from disk."""
        import pickle

        with open(path, "rb") as f:
            data = pickle.load(f)

        instance = cls(horizon=data["horizon"])
        instance.model = data["model"]
        instance.feature_columns = data["feature_columns"]
        instance.target_column = data["target_column"]

        logger.info(f"Model loaded from {path}")
        return instance
