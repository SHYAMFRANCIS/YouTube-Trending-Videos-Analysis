"""Tests for NLP processor."""

import pandas as pd
import pytest

from src.preprocessing.nlp_processor import NLPProcessor


@pytest.fixture
def nlp_processor():
    """Create NLPProcessor instance."""
    return NLPProcessor()


@pytest.fixture
def sample_df():
    """Create sample DataFrame for testing."""
    return pd.DataFrame(
        {
            "title": [
                "Amazing Video! You Won't Believe This!",
                "Regular content here",
                "TOP 10 Things - SHOCKING!",
                "How to do something?",
            ],
            "description": [
                "Check out this #amazing video! http://example.com",
                "Simple description",
                "You won't believe #trending #viral",
                "Tutorial with #howto tag",
            ],
            "tags": [
                ["tag1", "tag2"],
                ["tag3"],
                ["trending", "viral", "amazing"],
                ["howto", "tutorial"],
            ],
        }
    )


class TestNLPProcessor:
    """Tests for NLPProcessor."""

    def test_clean_text(self, nlp_processor):
        """Test text cleaning."""
        text = "HELLO! Check out http://example.com #amazing"
        cleaned = nlp_processor.clean_text(text)

        assert "http" not in cleaned
        assert cleaned == cleaned.lower()
        assert "#" not in cleaned

    def test_clean_text_empty(self, nlp_processor):
        """Test cleaning empty text."""
        assert nlp_processor.clean_text("") == ""
        assert nlp_processor.clean_text(None) == ""

    def test_tokenize(self, nlp_processor):
        """Test tokenization."""
        text = "The quick brown fox jumps over the lazy dog"
        tokens = nlp_processor.tokenize(text)

        # Stop words should be removed
        assert "the" not in tokens
        assert "quick" in tokens
        assert "brown" in tokens

    def test_extract_keywords(self, nlp_processor, sample_df):
        """Test keyword extraction."""
        texts = sample_df["title"].tolist()
        keywords = nlp_processor.extract_keywords(texts, top_n=5)

        assert isinstance(keywords, list)
        assert all(isinstance(k, tuple) and len(k) == 2 for k in keywords)

    def test_extract_hashtags(self, nlp_processor):
        """Test hashtag extraction."""
        text = "Check out #amazing #trending video!"
        hashtags = nlp_processor.extract_hashtags(text)

        assert "amazing" in hashtags
        assert "trending" in hashtags
        assert "#" not in hashtags

    def test_analyze_titles(self, nlp_processor, sample_df):
        """Test title analysis."""
        results = nlp_processor.analyze_titles(sample_df)

        assert results["total_titles"] == 4
        assert "question_titles" in results
        assert "exclamation_titles" in results
        assert "top_keywords" in results

        # Should detect question mark
        assert results["question_titles"] >= 1

        # Should detect exclamation marks (at least 2 titles have them)
        assert results["exclamation_titles"] >= 1

    def test_analyze_descriptions(self, nlp_processor, sample_df):
        """Test description analysis."""
        results = nlp_processor.analyze_descriptions(sample_df)

        assert results["total_descriptions"] == 4
        assert "top_hashtags" in results
        assert "has_link" in results

        # Should detect links
        assert results["has_link"] >= 1

    def test_analyze_tags(self, nlp_processor, sample_df):
        """Test tag analysis."""
        results = nlp_processor.analyze_tags(sample_df)

        assert results["total_tags"] > 0
        assert results["unique_tags"] > 0
        assert "top_tags" in results

    def test_create_text_features(self, nlp_processor, sample_df):
        """Test text feature creation."""
        df_features = nlp_processor.create_text_features(sample_df, "title")

        assert "title_length" in df_features.columns
        assert "title_word_count" in df_features.columns
        assert "title_has_question" in df_features.columns
        assert "title_has_exclamation" in df_features.columns
        assert "title_has_number" in df_features.columns

        # Check specific detections
        assert df_features.loc[3, "title_has_question"] == 1  # Has "?"
        assert df_features.loc[0, "title_has_exclamation"] == 1  # Has "!"

    def test_create_text_features_uppercase_ratio(self, nlp_processor, sample_df):
        """Test uppercase ratio calculation."""
        df_features = nlp_processor.create_text_features(sample_df, "title")

        assert "title_uppercase_ratio" in df_features.columns
        assert 0 <= df_features["title_uppercase_ratio"].min() <= 1
        assert 0 <= df_features["title_uppercase_ratio"].max() <= 1
