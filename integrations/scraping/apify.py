"""
Apify provider implementation.

Provides deep scraping capabilities using Apify actors.
"""
import logging
from datetime import datetime
from typing import List

from django.conf import settings

from integrations.base.provider import ProviderConfig
from integrations.base.scraping import (
    ScrapingProviderInterface,
    ScrapedProfileData,
    ScrapedThreadData,
    ThreadReply,
)
from integrations.exceptions import IntegrationError, ProviderConfigurationError
from common.utils import parse_datetime

logger = logging.getLogger("sentinel.integrations.apify")


class ApifyProvider(ScrapingProviderInterface):
    """
    Apify implementation of ScrapingProviderInterface.

    Uses apify-client SDK for running Apify actors.
    """

    provider_name = "apify"

    # Actor IDs for different scraping tasks
    TWITTER_PROFILE_ACTOR = "apidojo/twitter-user-scraper"
    TWITTER_THREAD_ACTOR = "apidojo/twitter-scraper"
    INSTAGRAM_PROFILE_ACTOR = "apify/instagram-profile-scraper"
    INSTAGRAM_THREAD_ACTOR = "apify/instagram-post-scraper"

    def __init__(self, config: ProviderConfig):
        """Initialize with configuration."""
        super().__init__(config)
        self._client = None

    def _validate_config(self) -> None:
        """Validate that API key is provided."""
        if not self.config.api_key:
            raise ProviderConfigurationError(
                "Apify API key is required",
                provider=self.provider_name,
            )

    def _get_client(self):
        """Lazy initialization of the Apify client."""
        if self._client is None:
            try:
                from apify_client import ApifyClient
                self._client = ApifyClient(self.config.api_key)
            except ImportError:
                raise IntegrationError(
                    "apify-client package is not installed",
                    provider=self.provider_name,
                )
        return self._client

    def health_check(self) -> bool:
        """Check API connectivity."""
        try:
            client = self._get_client()
            # Check user info to verify API key
            user = client.user().get()
            return user is not None
        except Exception as e:
            logger.warning(f"Health check failed: {e}")
            return False

    @classmethod
    def from_settings(cls) -> "ApifyProvider":
        """Create provider from Django settings."""
        api_key = getattr(settings, "APIFY_API_KEY", "")
        if not api_key:
            raise ProviderConfigurationError(
                "APIFY_API_KEY not configured in settings",
                provider="apify",
            )
        config = ProviderConfig(api_key=api_key)
        return cls(config)

    def scrape_profile(
        self,
        platform: str,
        username: str,
    ) -> ScrapedProfileData:
        """Scrape detailed profile information."""
        try:
            client = self._get_client()

            if platform == "twitter":
                return self._scrape_twitter_profile(client, username)
            elif platform == "instagram":
                return self._scrape_instagram_profile(client, username)
            else:
                raise IntegrationError(
                    f"Unsupported platform: {platform}",
                    provider=self.provider_name,
                )

        except IntegrationError:
            raise
        except Exception as e:
            logger.error(f"Profile scraping failed: {e}")
            raise IntegrationError(
                f"Failed to scrape profile: {str(e)}",
                provider=self.provider_name,
                original_error=e,
            )

    def scrape_thread(
        self,
        platform: str,
        post_url: str,
        max_replies: int = 100,
    ) -> ScrapedThreadData:
        """Scrape a conversation thread with replies."""
        try:
            client = self._get_client()

            if platform == "twitter":
                return self._scrape_twitter_thread(client, post_url, max_replies)
            elif platform == "instagram":
                return self._scrape_instagram_thread(client, post_url, max_replies)
            else:
                raise IntegrationError(
                    f"Unsupported platform: {platform}",
                    provider=self.provider_name,
                )

        except IntegrationError:
            raise
        except Exception as e:
            logger.error(f"Thread scraping failed: {e}")
            raise IntegrationError(
                f"Failed to scrape thread: {str(e)}",
                provider=self.provider_name,
                original_error=e,
            )

    def _scrape_twitter_profile(self, client, username: str) -> ScrapedProfileData:
        """Scrape Twitter profile using Apify actor."""
        logger.info(f"Scraping Twitter profile: @{username}")

        run_input = {
            "twitterHandles": [username],
            "maxItems": 1,
        }

        run = client.actor(self.TWITTER_PROFILE_ACTOR).call(run_input=run_input)
        items = list(client.dataset(run["defaultDatasetId"]).iterate_items())

        if not items:
            raise IntegrationError(
                f"No profile found for @{username}",
                provider=self.provider_name,
            )

        item = items[0]

        return ScrapedProfileData(
            platform="twitter",
            user_id=item.get("id", ""),
            username=item.get("username", username),
            display_name=item.get("name", ""),
            bio=item.get("description"),
            profile_url=f"https://twitter.com/{username}",
            avatar_url=item.get("profileImageUrl"),
            follower_count=item.get("followersCount", 0),
            following_count=item.get("friendsCount", 0),
            post_count=item.get("statusesCount", 0),
            is_verified=item.get("verified", False),
            is_private=item.get("protected", False),
            joined_date=parse_datetime(item.get("createdAt")),
            location=item.get("location"),
            website=item.get("url"),
            raw_data=item,
        )

    def _scrape_instagram_profile(self, client, username: str) -> ScrapedProfileData:
        """Scrape Instagram profile using Apify actor."""
        logger.info(f"Scraping Instagram profile: @{username}")

        run_input = {
            "usernames": [username],
        }

        run = client.actor(self.INSTAGRAM_PROFILE_ACTOR).call(run_input=run_input)
        items = list(client.dataset(run["defaultDatasetId"]).iterate_items())

        if not items:
            raise IntegrationError(
                f"No profile found for @{username}",
                provider=self.provider_name,
            )

        item = items[0]

        return ScrapedProfileData(
            platform="instagram",
            user_id=item.get("id", ""),
            username=item.get("username", username),
            display_name=item.get("fullName", ""),
            bio=item.get("biography"),
            profile_url=f"https://instagram.com/{username}",
            avatar_url=item.get("profilePicUrl"),
            follower_count=item.get("followersCount", 0),
            following_count=item.get("followsCount", 0),
            post_count=item.get("postsCount", 0),
            is_verified=item.get("verified", False),
            is_private=item.get("private", False),
            website=item.get("externalUrl"),
            raw_data=item,
        )

    def _scrape_twitter_thread(
        self,
        client,
        post_url: str,
        max_replies: int,
    ) -> ScrapedThreadData:
        """Scrape Twitter thread using Apify actor."""
        logger.info(f"Scraping Twitter thread: {post_url}")

        run_input = {
            "urls": [post_url],
            "maxReplies": max_replies,
            "includeReplies": True,
        }

        run = client.actor(self.TWITTER_THREAD_ACTOR).call(run_input=run_input)
        items = list(client.dataset(run["defaultDatasetId"]).iterate_items())

        if not items:
            raise IntegrationError(
                f"No thread found at {post_url}",
                provider=self.provider_name,
            )

        root_item = items[0]
        replies = []
        participants = set()

        # Process replies
        for item in items[1:max_replies + 1]:
            author = item.get("author", {})
            author_username = author.get("userName", "")
            participants.add(author_username)

            replies.append(ThreadReply(
                reply_id=item.get("id", ""),
                author_username=author_username,
                content=item.get("text", ""),
                published_at=parse_datetime(item.get("createdAt")) or datetime.now(),
                likes=item.get("likeCount", 0),
                replies_count=item.get("replyCount", 0),
            ))

        root_author = root_item.get("author", {})
        participants.add(root_author.get("userName", ""))

        return ScrapedThreadData(
            thread_id=root_item.get("id", ""),
            platform="twitter",
            root_post={
                "id": root_item.get("id", ""),
                "content": root_item.get("text", ""),
                "author": root_author.get("userName", ""),
                "likes": root_item.get("likeCount", 0),
                "retweets": root_item.get("retweetCount", 0),
            },
            replies=replies,
            total_replies=len(replies),
            participants=list(participants),
            raw_data={"root": root_item, "replies_count": len(items) - 1},
        )

    def _scrape_instagram_thread(
        self,
        client,
        post_url: str,
        max_replies: int,
    ) -> ScrapedThreadData:
        """Scrape Instagram post with comments using Apify actor."""
        logger.info(f"Scraping Instagram thread: {post_url}")

        run_input = {
            "directUrls": [post_url],
            "resultsLimit": 1,
            "maxComments": max_replies,
        }

        run = client.actor(self.INSTAGRAM_THREAD_ACTOR).call(run_input=run_input)
        items = list(client.dataset(run["defaultDatasetId"]).iterate_items())

        if not items:
            raise IntegrationError(
                f"No post found at {post_url}",
                provider=self.provider_name,
            )

        post = items[0]
        comments = post.get("latestComments", []) or []
        replies = []
        participants = set()

        for comment in comments[:max_replies]:
            author = comment.get("ownerUsername", "")
            participants.add(author)

            replies.append(ThreadReply(
                reply_id=comment.get("id", ""),
                author_username=author,
                content=comment.get("text", ""),
                published_at=parse_datetime(comment.get("timestamp")) or datetime.now(),
                likes=comment.get("likesCount", 0),
                replies_count=0,
            ))

        owner = post.get("ownerUsername", "")
        participants.add(owner)

        return ScrapedThreadData(
            thread_id=post.get("id", ""),
            platform="instagram",
            root_post={
                "id": post.get("id", ""),
                "content": post.get("caption", ""),
                "author": owner,
                "likes": post.get("likesCount", 0),
                "comments": post.get("commentsCount", 0),
            },
            replies=replies,
            total_replies=len(replies),
            participants=list(participants),
            raw_data=post,
        )
