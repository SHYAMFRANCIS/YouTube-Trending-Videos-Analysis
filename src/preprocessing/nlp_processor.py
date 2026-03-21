"""NLP processing for video titles, descriptions, and comments."""

import logging
import re
from collections import Counter
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)


class NLPProcessor:
    """Natural language processing for YouTube video text data."""

    # Common English stop words
    STOP_WORDS = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
        "being", "have", "has", "had", "do", "does", "did", "will", "would",
        "could", "should", "may", "might", "must", "shall", "can", "need",
        "it", "its", "this", "that", "these", "those", "i", "you", "he",
        "she", "we", "they", "what", "which", "who", "whom", "whose",
    }

    def __init__(self):
        """Initialize NLP processor."""
        pass

    def clean_text(self, text: str) -> str:
        """
        Clean text by removing special characters and normalizing.

        Args:
            text: Raw text string

        Returns:
            Cleaned text
        """
        if not text or not isinstance(text, str):
            return ""

        # Convert to lowercase
        text = text.lower()

        # Remove URLs
        text = re.sub(r"http\S+|www\S+", "", text)

        # Remove special characters but keep spaces
        text = re.sub(r"[^a-z0-9\s]", " ", text)

        # Remove extra whitespace
        text = re.sub(r"\s+", " ", text).strip()

        return text

    def tokenize(self, text: str) -> list[str]:
        """
        Tokenize text into words.

        Args:
            text: Input text

        Returns:
            List of tokens
        """
        cleaned = self.clean_text(text)
        tokens = cleaned.split()

        # Remove stop words and short tokens
        tokens = [
            t for t in tokens
            if t not in self.STOP_WORDS and len(t) > 2
        ]

        return tokens

    def extract_keywords(
        self,
        texts: list[str],
        top_n: int = 20,
        min_freq: int = 2,
    ) -> list[tuple[str, int]]:
        """
        Extract most frequent keywords from a list of texts.

        Args:
            texts: List of text strings
            top_n: Number of top keywords to return
            min_freq: Minimum frequency for a keyword

        Returns:
            List of (keyword, frequency) tuples
        """
        all_tokens = []

        for text in texts:
            tokens = self.tokenize(text)
            all_tokens.extend(tokens)

        counter = Counter(all_tokens)
        keywords = [
            (word, freq) for word, freq in counter.most_common(top_n)
            if freq >= min_freq
        ]

        logger.info(f"Extracted {len(keywords)} keywords from {len(texts)} texts")
        return keywords

    def analyze_titles(
        self, df: pd.DataFrame, title_col: str = "title"
    ) -> dict[str, Any]:
        """
        Analyze video titles for patterns.

        Args:
            df: DataFrame with video data
            title_col: Name of title column

        Returns:
            Dictionary with title analysis results
        """
        titles = df[title_col].dropna().astype(str).tolist()

        # Title length statistics
        lengths = [len(t) for t in titles]

        # Extract keywords
        keywords = self.extract_keywords(titles)

        # Check for common patterns
        question_count = sum(1 for t in titles if t.endswith("?"))
        exclamation_count = sum(1 for t in titles if "!" in t)
        number_count = sum(1 for t in titles if re.search(r"\d+", t))

        # Clickbait indicators
        clickbait_words = {
            "shocking", "amazing", "incredible", "unbelievable",
            "you won't believe", "must watch", "viral", "trending"
        }
        clickbait_count = sum(
            1 for t in titles
            if any(word in t.lower() for word in clickbait_words)
        )

        results = {
            "total_titles": len(titles),
            "avg_length": sum(lengths) / len(lengths) if lengths else 0,
            "min_length": min(lengths) if lengths else 0,
            "max_length": max(lengths) if lengths else 0,
            "question_titles": question_count,
            "exclamation_titles": exclamation_count,
            "titles_with_numbers": number_count,
            "clickbait_titles": clickbait_count,
            "top_keywords": keywords,
        }

        logger.info(f"Analyzed {len(titles)} titles")
        return results

    def extract_hashtags(self, text: str) -> list[str]:
        """
        Extract hashtags from text.

        Args:
            text: Input text

        Returns:
            List of hashtags (without # symbol)
        """
        if not text:
            return []

        hashtags = re.findall(r"#(\w+)", text)
        return [h.lower() for h in hashtags]

    def analyze_descriptions(
        self, df: pd.DataFrame, desc_col: str = "description"
    ) -> dict[str, Any]:
        """
        Analyze video descriptions.

        Args:
            df: DataFrame with video data
            desc_col: Name of description column

        Returns:
            Dictionary with description analysis
        """
        descriptions = df[desc_col].dropna().astype(str).tolist()

        # Length stats
        lengths = [len(d) for d in descriptions]

        # Extract all hashtags
        all_hashtags = []
        for desc in descriptions:
            all_hashtags.extend(self.extract_hashtags(desc))

        hashtag_counts = Counter(all_hashtags)

        # Extract keywords
        keywords = self.extract_keywords(descriptions)

        # Check for links
        link_count = sum(
            1 for d in descriptions
            if re.search(r"http\S+|www\S+", d)
        )

        results = {
            "total_descriptions": len(descriptions),
            "avg_length": sum(lengths) / len(lengths) if lengths else 0,
            "has_link": link_count,
            "unique_hashtags": len(hashtag_counts),
            "top_hashtags": hashtag_counts.most_common(10),
            "top_keywords": keywords,
        }

        logger.info(f"Analyzed {len(descriptions)} descriptions")
        return results

    def analyze_tags(self, df: pd.DataFrame, tag_col: str = "tags") -> dict[str, Any]:
        """
        Analyze video tags.

        Args:
            df: DataFrame with video data
            tag_col: Name of tags column (should be list or pipe-separated string)

        Returns:
            Dictionary with tag analysis
        """
        all_tags = []

        for tags in df[tag_col].dropna():
            if isinstance(tags, list):
                all_tags.extend([t.lower() for t in tags])
            elif isinstance(tags, str):
                # Handle pipe-separated tags
                tag_list = tags.split("|") if "|" in tags else [tags]
                all_tags.extend([t.lower().strip() for t in tag_list])

        tag_counts = Counter(all_tags)

        results = {
            "total_tags": len(all_tags),
            "unique_tags": len(tag_counts),
            "top_tags": tag_counts.most_common(20),
            "avg_tags_per_video": len(all_tags) / len(df) if len(df) > 0 else 0,
        }

        logger.info(f"Analyzed {len(all_tags)} tags from {len(df)} videos")
        return results

    def create_text_features(
        self, df: pd.DataFrame, text_col: str = "title"
    ) -> pd.DataFrame:
        """
        Create numerical features from text data.

        Args:
            df: Input DataFrame
            text_col: Column containing text

        Returns:
            DataFrame with added text features
        """
        df = df.copy()
        texts = df[text_col].fillna("").astype(str)

        df["title_length"] = texts.str.len()
        df["title_word_count"] = texts.str.split().str.len()
        df["title_has_question"] = texts.str.contains(r"\?").astype(int)
        df["title_has_exclamation"] = texts.str.contains("!").astype(int)
        df["title_has_number"] = texts.str.contains(r"\d+").astype(int)
        df["title_uppercase_ratio"] = texts.apply(
            lambda x: sum(1 for c in x if c.isupper()) / len(x) if len(x) > 0 else 0
        )

        logger.info(f"Created text features from '{text_col}'")
        return df
