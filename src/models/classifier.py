"""Category classification models."""

import logging
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

logger = logging.getLogger(__name__)


class CategoryClassifier:
    """Classification model for predicting video categories."""

    def __init__(self, model_type: str = "random_forest"):
        """
        Initialize classifier.

        Args:
            model_type: 'random_forest' or 'logistic_regression'
        """
        self.model_type = model_type
        self.model = self._create_model()
        self.label_encoder = LabelEncoder()
        self.feature_columns: list[str] = []

    def _create_model(self):
        """Create the underlying ML model."""
        if self.model_type == "random_forest":
            return RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1,
            )
        elif self.model_type == "logistic_regression":
            return LogisticRegression(
                max_iter=1000,
                random_state=42,
                n_jobs=-1,
            )
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")

    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare features for classification.

        Args:
            df: Input DataFrame

        Returns:
            DataFrame with prepared features
        """
        df = df.copy()

        # Numeric features
        numeric_features = [
            "view_count",
            "like_count",
            "comment_count",
            "duration_seconds",
            "like_rate",
            "comment_rate",
            "engagement_score",
        ]

        # Text-derived features
        text_features = [
            "title_length",
            "title_word_count",
            "title_has_question",
            "title_has_exclamation",
            "title_has_number",
        ]

        # Use available features
        self.feature_columns = [
            f for f in numeric_features + text_features if f in df.columns
        ]

        # Fill missing values
        df[self.feature_columns] = df[self.feature_columns].fillna(0)

        return df

    def train(
        self,
        df: pd.DataFrame,
        target_col: str = "category_id",
        test_size: float = 0.2,
    ) -> dict[str, float]:
        """
        Train the classification model.

        Args:
            df: Training DataFrame
            target_col: Target column name
            test_size: Test set proportion

        Returns:
            Dictionary with evaluation metrics
        """
        # Prepare features
        df = self.prepare_features(df)

        # Encode target
        y = self.label_encoder.fit_transform(df[target_col])
        X = df[self.feature_columns]

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )

        # Train model
        self.model.fit(X_train, y_train)

        # Evaluate
        y_pred = self.model.predict(X_test)

        # Calculate metrics
        accuracy = self.model.score(X_test, y_test)

        logger.info(f"Training complete. Accuracy: {accuracy:.4f}")

        return {
            "accuracy": accuracy,
            "train_size": len(X_train),
            "test_size": len(X_test),
        }

    def predict(self, df: pd.DataFrame) -> list[str]:
        """
        Predict categories for new data.

        Args:
            df: DataFrame with features

        Returns:
            List of predicted category labels
        """
        df = self.prepare_features(df)
        X = df[self.feature_columns]

        predictions = self.model.predict(X)
        return self.label_encoder.inverse_transform(predictions).tolist()

    def predict_proba(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Get prediction probabilities.

        Args:
            df: DataFrame with features

        Returns:
            DataFrame with class probabilities
        """
        df = self.prepare_features(df)
        X = df[self.feature_columns]

        probas = self.model.predict_proba(X)

        return pd.DataFrame(
            probas,
            columns=[f"prob_{c}" for c in self.label_encoder.classes_],
        )

    def get_feature_importance(self) -> pd.DataFrame:
        """
        Get feature importance scores.

        Returns:
            DataFrame with feature importances
        """
        if hasattr(self.model, "feature_importances_"):
            importance = self.model.feature_importances_
        else:
            # For logistic regression, use coefficient magnitudes
            importance = abs(self.model.coef_).mean(axis=0)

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
                    "label_encoder": self.label_encoder,
                    "feature_columns": self.feature_columns,
                    "model_type": self.model_type,
                },
                f,
            )

        logger.info(f"Model saved to {path}")

    @classmethod
    def load(cls, path: Path | str) -> "CategoryClassifier":
        """Load model from disk."""
        import pickle

        with open(path, "rb") as f:
            data = pickle.load(f)

        instance = cls(model_type=data["model_type"])
        instance.model = data["model"]
        instance.label_encoder = data["label_encoder"]
        instance.feature_columns = data["feature_columns"]

        logger.info(f"Model loaded from {path}")
        return instance
