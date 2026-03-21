# YouTube Trending Videos Analysis

A comprehensive machine learning pipeline for analyzing YouTube trending videos. Fetch, process, analyze, and visualize trending video data using modern Python data science tools.

Python: 3.14+
Package Manager: uv
License: GNU GPL v3

---

## Table of Contents

- Features
- Project Structure
- Quick Start
- Installation
- Configuration
- Usage
- Analysis Pipeline
- Docker Support
- Development
- API Reference
- Contributing
- License

---

## Features

### Data Collection
- YouTube Data API v3 Integration - Fetch trending videos by region and category
- Rate Limiting and Retry Logic - Exponential backoff for API resilience
- Multiple Export Formats - JSON, CSV, and Parquet support
- Pydantic Validation - Type-safe data models

### Data Processing
- Automated Cleaning - Handle missing values, duplicates, and outliers
- Feature Engineering - Engagement metrics, duration parsing, text features
- NLP Processing - Tokenization, keyword extraction, hashtag analysis
- Outlier Detection - IQR and Z-score methods

### Analysis and Modeling
- Exploratory Data Analysis (EDA) - Statistical summaries, correlations
- Statistical Tests - T-test, ANOVA, Chi-square, Pearson/Spearman correlation
- Category Classification - Random Forest, Logistic Regression
- Trend Prediction - Time-series forecasting with Gradient Boosting

### Visualization
- Interactive Dashboards - Plotly-based HTML dashboards
- Correlation Heatmaps - Identify metric relationships
- Engagement Analysis - Views vs likes scatter plots
- Time-Series Charts - Trend visualization over time

---

## Project Structure

ml_pj/
  src/
    data_ingestion/
      youtube_api.py       # YouTube API client with retry logic
      data_loader.py       # Data I/O (JSON, CSV, Parquet)
    preprocessing/
      cleaner.py           # Data cleaning and normalization
      nlp_processor.py     # Text processing and feature extraction
    analysis/
      eda.py               # Exploratory data analysis
      statistics.py        # Statistical tests
    models/
      classifier.py        # Category classification
      predictor.py         # Trend forecasting
    visualization/
      dashboard.py         # Interactive Plotly dashboards
  data/
    raw/                   # Raw fetched data
    processed/             # Cleaned datasets
    output/                # Analysis outputs and dashboards
  tests/
    test_youtube_api.py
    test_cleaner.py
    test_nlp_processor.py
    test_eda.py
  notebooks/               # Jupyter notebooks (optional)
  .env.example             # Environment template
  docker-compose.yml       # Docker orchestration
  Dockerfile               # Container definition
  pyproject.toml           # Project dependencies
  main.py                  # Entry point

---

## Quick Start

### Local Setup (5 minutes)

1. Clone repository
   git clone <your-repo-url>
   cd ml_pj

2. Install dependencies (requires uv)
   uv sync

3. Configure API key
   cp .env.example .env
   Edit .env and add YOUTUBE_API_KEY

4. Run analysis
   uv run python main.py

### Docker Setup (2 commands)

docker compose up --build
open data/output/dashboard.html

---

## Installation

### Prerequisites

- Python >= 3.14
- uv (package manager)
- Docker 20+ (optional, for containerization)

### Step 1: Install uv

macOS/Linux:
  curl -LsSf https://astral.sh/uv/install.sh | sh

Windows PowerShell:
  powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

Or via pip:
  pip install uv

### Step 2: Setup Project

cd ml_pj
uv sync

Activate virtual environment (optional):
  source .venv/bin/activate    # Linux/Mac
  .venv\Scripts\activate       # Windows

### Step 3: Install Optional Dependencies

Jupyter for interactive analysis:
  uv add --dev jupyter

Additional visualization:
  uv add streamlit

---

## Configuration

### YouTube API Key

1. Visit https://console.cloud.google.com/apis/credentials
2. Create a new project or select existing
3. Enable YouTube Data API v3
4. Create credentials -> API Key
5. Copy to .env:

cp .env.example .env

Edit .env:
  YOUTUBE_API_KEY=AIzaSy...your_key_here
  DEFAULT_REGION=US
  DEFAULT_CATEGORY_ID=0

### Environment Variables

Variable            Default    Description
YOUTUBE_API_KEY     -          API key (required for real data)
DEFAULT_REGION      US         ISO 3166-2 country code
DEFAULT_CATEGORY_ID 0          YouTube category (0 = all)
RATE_LIMIT          1.0        API requests per second

---

## Usage

### Run Full Pipeline

uv run python main.py

Output:
  ============================================================
  ANALYSIS COMPLETE
  ============================================================
  Total videos analyzed: 50
  Total views: 15,234,567
  Total likes: 892,345
  Avg engagement score: 0.0584

  Outputs saved to: ./data/output
  ============================================================

### Demo Mode (No API Key)

If no API key is configured, runs with synthetic data:

uv run python main.py

### Run Tests

All tests:
  uv run pytest

With coverage:
  uv run pytest --cov=src --cov-report=html

Specific test file:
  uv run pytest tests/test_youtube_api.py -v

### Interactive Analysis (Jupyter)

uv run jupyter lab

---

## Analysis Pipeline

### 1. Data Ingestion

from src.data_ingestion.youtube_api import YouTubeAPIClient

client = YouTubeAPIClient(api_key="your_key")
videos = client.get_trending_videos(region_code="US", max_results=50)

### 2. Data Processing

from src.preprocessing.cleaner import DataCleaner
from src.preprocessing.nlp_processor import NLPProcessor

cleaner = DataCleaner()
df_clean = cleaner.clean_dataframe(df_raw)

nlp = NLPProcessor()
df_clean = nlp.create_text_features(df_clean, "title")

### 3. Exploratory Analysis

from src.analysis.eda import EDA

eda = EDA(df_clean, output_dir="./data/output")
eda.plot_correlation_heatmap(save=True)
eda.plot_engagement_scatter(save=True)

### 4. Machine Learning

from src.models.classifier import CategoryClassifier

clf = CategoryClassifier(model_type="random_forest")
metrics = clf.train(df_clean, target_col="category_id")
print(f"Accuracy: {metrics['accuracy']:.4f}")

### 5. Visualization

from src.visualization.dashboard import Dashboard

dashboard = Dashboard(df_clean, title="Trending Analysis")
dashboard.create_full_dashboard(save_path="dashboard.html")

---

## Docker Support

### Quick Commands

Build image:
  docker compose build

Run analysis:
  docker compose up --build

Run with environment file:
  docker compose --env-file .env up --build

Development mode (JupyterLab):
  docker compose --profile dev up -d
  Access: http://localhost:8888/?token=ml-pj-token

Serve dashboard via HTTP:
  docker compose --profile serve up -d
  Access: http://localhost:8080

### Services

1. youtube-analysis  - Main analysis service (default)
2. jupyter           - JupyterLab dev mode (--profile dev)
3. dashboard-server  - HTTP server for outputs (--profile serve)

See DOCKER.md for complete Docker documentation.

---

## Development

### Add New Dependencies

Production dependency:
  uv add package-name

Development dependency:
  uv add --dev package-name

Remove dependency:
  uv remove package-name

### Code Style

Run linter (ruff):
  uv run ruff check src/

Format code:
  uv run ruff format src/

---

## API Reference

### YouTubeAPIClient

class YouTubeAPIClient:
    def __init__(self, api_key: str, rate_limit: float = 1.0)
    def get_trending_videos(region_code: str, category_id: str, max_results: int) -> list[VideoMetadata]
    def get_video_details(video_ids: list[str]) -> list[VideoMetadata]

### DataCleaner

class DataCleaner:
    def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame
    def remove_outliers(df: pd.DataFrame, method: str = "iqr") -> pd.DataFrame

### EDA

class EDA:
    def summary_statistics() -> pd.DataFrame
    def correlation_matrix() -> pd.DataFrame
    def plot_correlation_heatmap() -> go.Figure
    def plot_engagement_scatter() -> go.Figure

### CategoryClassifier

class CategoryClassifier:
    def __init__(self, model_type: str = "random_forest")
    def train(df: pd.DataFrame, target_col: str) -> dict[str, float]
    def predict(df: pd.DataFrame) -> list[str]
    def get_feature_importance() -> pd.DataFrame

---

## Sample Output

### Dashboard Preview

The generated dashboard includes:
- Summary Statistics Card - Total videos, views, engagement metrics
- Views vs Likes Scatter - Log-scale correlation plot
- Category Distribution - Top categories bar chart
- Engagement Score Histogram - Distribution analysis
- Top Channels - By total views

### Generated Files

data/output/
  dashboard.html           # Interactive dashboard
  correlation_heatmap.html # Correlation visualization
  engagement_scatter.html  # Engagement analysis
  top_categories.html      # Category breakdown

---

## Contributing

Contributions are welcome. Please follow these steps:

1. Fork the repository
2. Create a feature branch (git checkout -b feature/amazing-feature)
3. Commit your changes (git commit -m 'Add amazing feature')
4. Push to the branch (git push origin feature/amazing-feature)
5. Open a Pull Request

### Development Guidelines

- Write tests for new features
- Follow existing code style (PEP 8, type hints)
- Update documentation
- Ensure all tests pass: uv run pytest

---

## License

This project is licensed under the GNU General Public License v3 (GPL-3.0).

See LICENSE file for full text.

---

## Acknowledgments

- YouTube Data API - https://developers.google.com/youtube/v3
- Plotly - https://plotly.com/python/
- Pandas - https://pandas.pydata.org/
- Scikit-learn - https://scikit-learn.org/
- uv - https://github.com/astral-sh/uv

---

## Contact

Issues: https://github.com/your-username/ml_pj/issues
Discussions: https://github.com/your-username/ml_pj/discussions
