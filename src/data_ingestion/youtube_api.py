"""YouTube Data API v3 integration with rate limiting and error handling."""

import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

load_dotenv()


class VideoMetadata(BaseModel):
    """Pydantic model for validated video metadata."""

    video_id: str
    title: str
    description: str
    channel_id: str
    channel_title: str
    published_at: datetime
    view_count: int = Field(ge=0)
    like_count: int = Field(ge=0)
    comment_count: int = Field(ge=0)
    duration: str
    tags: list[str] = Field(default_factory=list)
    category_id: str
    thumbnail_url: str


class YouTubeAPIClient:
    """
    YouTube Data API v3 client with rate limiting and retry logic.

    Implements exponential backoff for handling rate limits (HTTP 429)
    and transient errors.
    """

    BASE_URL = "https://www.googleapis.com/youtube/v3"

    def __init__(
        self,
        api_key: str,
        rate_limit: float = 1.0,
        max_retries: int = 3,
        base_delay: float = 1.0,
    ):
        """
        Initialize YouTube API client.

        Args:
            api_key: YouTube Data API key
            rate_limit: Maximum requests per second
            max_retries: Maximum retry attempts for failed requests
            base_delay: Base delay for exponential backoff (seconds)
        """
        self.api_key = api_key
        self.rate_limit = rate_limit
        self.max_retries = max_retries
        self.base_delay = base_delay
        self._last_request_time = 0.0

        self.youtube = build("youtube", "v3", developerKey=api_key)

    def _rate_limit_wait(self) -> None:
        """Enforce rate limiting between requests."""
        elapsed = time.time() - self._last_request_time
        min_interval = 1.0 / self.rate_limit
        if elapsed < min_interval:
            sleep_time = min_interval - elapsed
            time.sleep(sleep_time)
        self._last_request_time = time.time()

    def _execute_with_retry(self, request: Any, **kwargs: Any) -> dict[str, Any]:
        """
        Execute API request with exponential backoff retry logic.

        Args:
            request: YouTube API request object
            **kwargs: Additional arguments for execute()

        Returns:
            API response as dictionary

        Raises:
            HttpError: If all retry attempts fail
        """
        last_exception = None

        for attempt in range(self.max_retries):
            try:
                self._rate_limit_wait()
                response = request.execute(**kwargs)
                return response

            except HttpError as e:
                last_exception = e

                if e.resp.status == 429:
                    # Rate limit exceeded - use exponential backoff
                    delay = self.base_delay * (2**attempt)
                    logger.warning(
                        f"Rate limit hit (attempt {attempt + 1}/{self.max_retries}). "
                        f"Waiting {delay:.1f}s"
                    )
                    time.sleep(delay)
                elif e.resp.status >= 500:
                    # Server error - retry with backoff
                    delay = self.base_delay * (2**attempt)
                    logger.warning(
                        f"Server error {e.resp.status} (attempt {attempt + 1}/{self.max_retries}). "
                        f"Waiting {delay:.1f}s"
                    )
                    time.sleep(delay)
                else:
                    # Client error - don't retry
                    logger.error(f"Client error {e.resp.status}: {e}")
                    raise

        logger.error(f"All {self.max_retries} retry attempts failed")
        raise last_exception  # type: ignore[misc]

    def get_trending_videos(
        self,
        region_code: str = "US",
        category_id: str = "0",
        max_results: int = 50,
    ) -> list[VideoMetadata]:
        """
        Fetch trending videos for a region/category.

        Args:
            region_code: ISO 3166-2 country code (e.g., 'US', 'GB')
            category_id: YouTube category ID ('0' for all)
            max_results: Maximum videos to fetch (1-50 per API quota)

        Returns:
            List of validated VideoMetadata objects
        """
        videos = []

        try:
            request_params: dict[str, Any] = {
                "part": "snippet,statistics,contentDetails",
                "chart": "mostPopular",
                "regionCode": region_code,
                "maxResults": min(max_results, 50),
            }

            # YouTube Data API expects "videoCategoryId" (not "categoryId").
            # category_id="0" is treated as "all categories", so omit the filter.
            if category_id and str(category_id) != "0":
                request_params["videoCategoryId"] = str(category_id)

            request = self.youtube.videos().list(
                **request_params
            )

            response = self._execute_with_retry(request)

            for item in response.get("items", []):
                try:
                    video = self._parse_video_item(item)
                    if video:
                        videos.append(video)
                except Exception as e:
                    logger.warning(f"Failed to parse video {item.get('id')}: {e}")

        except HttpError as e:
            logger.error(f"API error fetching trending videos: {e}")
            raise

        return videos

    def _parse_video_item(self, item: dict[str, Any]) -> VideoMetadata | None:
        """
        Parse a video item from API response into VideoMetadata.

        Args:
            item: Raw video item from API response

        Returns:
            Validated VideoMetadata or None if parsing fails
        """
        snippet = item.get("snippet", {})
        statistics = item.get("statistics", {})
        content_details = item.get("contentDetails", {})

        return VideoMetadata(
            video_id=item.get("id", ""),
            title=snippet.get("title", ""),
            description=snippet.get("description", ""),
            channel_id=snippet.get("channelId", ""),
            channel_title=snippet.get("channelTitle", ""),
            published_at=datetime.fromisoformat(
                snippet.get("publishedAt", "").replace("Z", "+00:00")
            ),
            view_count=int(statistics.get("viewCount", 0)),
            like_count=int(statistics.get("likeCount", 0)),
            comment_count=int(statistics.get("commentCount", 0)),
            duration=content_details.get("duration", ""),
            tags=snippet.get("tags", []),
            category_id=snippet.get("categoryId", ""),
            thumbnail_url=snippet.get("thumbnails", {}).get("high", {}).get("url", ""),
        )

    def get_video_details(self, video_ids: list[str]) -> list[VideoMetadata]:
        """
        Fetch details for specific video IDs.

        Args:
            video_ids: List of YouTube video IDs

        Returns:
            List of VideoMetadata objects
        """
        videos = []

        # API allows up to 50 IDs per request
        for i in range(0, len(video_ids), 50):
            batch = video_ids[i : i + 50]

            try:
                request = self.youtube.videos().list(
                    part="snippet,statistics,contentDetails", id=",".join(batch)
                )
                response = self._execute_with_retry(request)

                for item in response.get("items", []):
                    video = self._parse_video_item(item)
                    if video:
                        videos.append(video)

            except HttpError as e:
                logger.error(f"API error fetching video details: {e}")
                continue

        return videos
