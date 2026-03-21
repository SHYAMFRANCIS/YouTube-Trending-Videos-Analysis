"""Statistical analysis utilities."""

import logging
from typing import Any

import pandas as pd
from scipy import stats

logger = logging.getLogger(__name__)


class StatisticsAnalyzer:
    """Statistical analysis for YouTube video data."""

    def __init__(self, df: pd.DataFrame):
        """
        Initialize statistics analyzer.

        Args:
            df: DataFrame with video data
        """
        self.df = df

    def t_test(
        self,
        col: str,
        group_col: str,
        group1: Any,
        group2: Any,
    ) -> dict[str, float]:
        """
        Perform independent t-test between two groups.

        Args:
            col: Numeric column to test
            group_col: Column containing group labels
            group1: First group value
            group2: Second group value

        Returns:
            Dictionary with t-statistic and p-value
        """
        data1 = self.df[self.df[group_col] == group1][col].dropna()
        data2 = self.df[self.df[group_col] == group2][col].dropna()

        t_stat, p_value = stats.ttest_ind(data1, data2, equal_var=False)

        return {"t_statistic": t_stat, "p_value": p_value}

    def anova(self, col: str, group_col: str) -> dict[str, float]:
        """
        Perform one-way ANOVA test.

        Args:
            col: Numeric column to test
            group_col: Column containing group labels

        Returns:
            Dictionary with F-statistic and p-value
        """
        groups = [
            group[col].dropna()
            for _, group in self.df.groupby(group_col)
        ]

        f_stat, p_value = stats.f_oneway(*groups)

        return {"f_statistic": f_stat, "p_value": p_value}

    def chi_square(
        self, col1: str, col2: str
    ) -> dict[str, float]:
        """
        Perform chi-square test of independence.

        Args:
            col1: First categorical column
            col2: Second categorical column

        Returns:
            Dictionary with chi-square statistic and p-value
        """
        contingency = pd.crosstab(self.df[col1], self.df[col2])
        chi2, p_value, dof, expected = stats.chi2_contingency(contingency)

        return {
            "chi2_statistic": chi2,
            "p_value": p_value,
            "degrees_of_freedom": dof,
        }

    def pearson_correlation(
        self, col1: str, col2: str
    ) -> dict[str, float]:
        """
        Calculate Pearson correlation coefficient.

        Args:
            col1: First numeric column
            col2: Second numeric column

        Returns:
            Dictionary with correlation coefficient and p-value
        """
        corr, p_value = stats.pearsonr(
            self.df[col1].dropna(), self.df[col2].dropna()
        )

        return {"correlation": corr, "p_value": p_value}

    def spearman_correlation(
        self, col1: str, col2: str
    ) -> dict[str, float]:
        """
        Calculate Spearman rank correlation.

        Args:
            col1: First numeric column
            col2: Second numeric column

        Returns:
            Dictionary with correlation coefficient and p-value
        """
        corr, p_value = stats.spearmanr(
            self.df[col1].dropna(), self.df[col2].dropna()
        )

        return {"correlation": corr, "p_value": p_value}

    def normality_test(self, col: str) -> dict[str, float]:
        """
        Perform Shapiro-Wilk normality test.

        Args:
            col: Column to test

        Returns:
            Dictionary with test statistic and p-value
        """
        data = self.df[col].dropna()

        # Sample if too large (Shapiro-Wilk limit: 5000 samples)
        if len(data) > 5000:
            data = data.sample(5000, random_state=42)

        stat, p_value = stats.shapiro(data)

        return {"statistic": stat, "p_value": p_value}

    def describe_by_group(
        self, col: str, group_col: str
    ) -> pd.DataFrame:
        """
        Generate descriptive statistics by group.

        Args:
            col: Numeric column to analyze
            group_col: Grouping column

        Returns:
            DataFrame with descriptive stats per group
        """
        return self.df.groupby(group_col)[col].describe()
