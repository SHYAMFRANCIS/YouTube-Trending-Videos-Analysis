"""Tests for YouTube API client."""

import os
from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest

from src.data_ingestion.youtube_api import VideoMetadata, YouTubeAPIClient


class TestVideoMetadata:
    """Tests for VideoMetadata Pydantic model."""

    def test_valid_video_metadata(self):
        """Test creating valid VideoMetadata."""
        video = VideoMetadata(
            video_id="test123",
            title="Test Video",
            description="Test description",
            channel_id="channel123",
            channel_title="Test Channel",
            published_at=datetime(2024, 1, 1, 12, 0, 0),
            view_count=1000,
            like_count=100,
            comment_count=50,
            duration="PT5M30S",
            tags=["tag1", "tag2"],
            category_id="10",
            thumbnail_url="https://example.com/thumb.jpg",
        )

        assert video.video_id == "test123"
        assert video.view_count == 1000
        assert len(video.tags) == 2

    def test_video_metadata_zero_counts(self):
        """Test VideoMetadata with zero counts."""
        video = VideoMetadata(
            video_id="test123",
            title="Test Video",
            description="",
            channel_id="channel123",
            channel_title="Test Channel",
            published_at=datetime(2024, 1, 1),
            view_count=0,
            like_count=0,
            comment_count=0,
            duration="PT0S",
            category_id="10",
            thumbnail_url="",
        )

        assert video.view_count == 0
        assert video.like_count == 0

    def test_video_metadata_negative_count_fails(self):
        """Test that negative counts fail validation."""
        with pytest.raises(ValueError):
            VideoMetadata(
                video_id="test123",
                title="Test",
                description="",
                channel_id="ch1",
                channel_title="Ch",
                published_at=datetime(2024, 1, 1),
                view_count=-1,
                like_count=0,
                comment_count=0,
                duration="PT0S",
                category_id="10",
                thumbnail_url="",
            )


class TestYouTubeAPIClient:
    """Tests for YouTubeAPIClient."""

    def test_client_initialization(self):
        """Test client initializes correctly."""
        with patch("src.data_ingestion.youtube_api.build"):
            client = YouTubeAPIClient(api_key="test_key")

            assert client.api_key == "test_key"
            assert client.rate_limit == 1.0
            assert client.max_retries == 3

    def test_client_custom_parameters(self):
        """Test client with custom parameters."""
        with patch("src.data_ingestion.youtube_api.build"):
            client = YouTubeAPIClient(
                api_key="test_key",
                rate_limit=2.0,
                max_retries=5,
                base_delay=2.0,
            )

            assert client.rate_limit == 2.0
            assert client.max_retries == 5
            assert client.base_delay == 2.0

    def test_get_trending_videos_uses_video_category_id_for_specific_category(self):
        """Test that API call uses videoCategoryId when category filter is provided."""
        with patch("src.data_ingestion.youtube_api.build") as build_mock:
            client = YouTubeAPIClient(api_key="test_key")
            client._execute_with_retry = lambda request: {"items": []}  # type: ignore[method-assign]

            list_mock = build_mock.return_value.videos.return_value.list
            client.get_trending_videos(region_code="US", category_id="10", max_results=5)

            kwargs = list_mock.call_args.kwargs
            assert kwargs["videoCategoryId"] == "10"
            assert "categoryId" not in kwargs

    def test_get_trending_videos_omits_category_filter_for_all_categories(self):
        """Test that category filter is omitted when category_id is '0' (all)."""
        with patch("src.data_ingestion.youtube_api.build") as build_mock:
            client = YouTubeAPIClient(api_key="test_key")
            client._execute_with_retry = lambda request: {"items": []}  # type: ignore[method-assign]

            list_mock = build_mock.return_value.videos.return_value.list
            client.get_trending_videos(region_code="US", category_id="0", max_results=5)

            kwargs = list_mock.call_args.kwargs
            assert "videoCategoryId" not in kwargs
            assert "categoryId" not in kwargs

    @pytest.mark.skipif(
        not (os.getenv("YOUTUBE_API_KEY") and os.getenv("RUN_YOUTUBE_INTEGRATION_TESTS") == "1"),
        reason="Requires YOUTUBE_API_KEY and RUN_YOUTUBE_INTEGRATION_TESTS=1",
    )
    def test_get_trending_videos_integration(self):
        """Integration test for fetching trending videos."""
        api_key = os.getenv("YOUTUBE_API_KEY")
        client = YouTubeAPIClient(api_key=api_key)

        videos = client.get_trending_videos(max_results=5)

        assert len(videos) <= 5
        assert all(isinstance(v, VideoMetadata) for v in videos)


class TestParseVideoItem:
    """Tests for video item parsing."""

    def test_parse_complete_video_item(self):
        """Test parsing a complete video item."""
        with patch("src.data_ingestion.youtube_api.build"):
            client = YouTubeAPIClient(api_key="test_key")

            item = {
                "id": "test123",
                "snippet": {
                    "title": "Test Video",
                    "description": "Test description",
                    "channelId": "channel123",
                    "channelTitle": "Test Channel",
                    "publishedAt": "2024-01-01T12:00:00Z",
                    "tags": ["tag1", "tag2"],
                    "categoryId": "10",
                    "thumbnails": {
                        "high": {"url": "https://example.com/thumb.jpg"}
                    },
                },
                "statistics": {
                    "viewCount": "1000",
                    "likeCount": "100",
                    "commentCount": "50",
                },
                "contentDetails": {
                    "duration": "PT5M30S",
                },
            }

            video = client._parse_video_item(item)

            assert video.video_id == "test123"
            assert video.title == "Test Video"
            assert video.view_count == 1000
            assert len(video.tags) == 2

    def test_parse_video_item_missing_fields(self):
        """Test parsing with missing optional fields."""
        with patch("src.data_ingestion.youtube_api.build"):
            client = YouTubeAPIClient(api_key="test_key")

            item = {
                "id": "test123",
                "snippet": {
                    "title": "Test Video",
                    "description": "",
                    "channelId": "channel123",
                    "channelTitle": "Test Channel",
                    "publishedAt": "2024-01-01T12:00:00Z",
                    "categoryId": "10",
                    "thumbnails": {},
                },
                "statistics": {
                    "viewCount": "1000",
                },
                "contentDetails": {
                    "duration": "PT0S",
                },
            }

            video = client._parse_video_item(item)

            assert video.video_id == "test123"
            assert video.like_count == 0
            assert video.tags == []
