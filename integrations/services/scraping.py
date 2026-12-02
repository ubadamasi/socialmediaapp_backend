"""
Profile and thread scraping through the BeeSoft Social API: POST /v1/scraping/profile and /v1/scraping/thread.

The service keeps scraping switched off unless it is enabled for this deployment; a call then raises
CapabilityDisabledError. Sentinel's own ENRICHMENT_ENABLED switch is checked by the callers before any call.
"""
from typing import Any

from integrations.base.scraping import ScrapedProfileData, ScrapedThreadData, ScrapingProviderInterface, ThreadReply
from integrations.client import ApiResult

from .common import (
    count, items, not_sent, obj, optional_text, optional_timestamp, parse_timestamp, raw_data, string_list, text,
    url,
)

PLATFORMS = ("twitter", "instagram")
MIN_REPLIES, MAX_REPLIES = 1, 200


def clamp_replies(value: Any) -> int:
    try:
        replies = int(value)
    except (TypeError, ValueError):
        replies = 100
    return max(MIN_REPLIES, min(MAX_REPLIES, replies))


class ScrapingService(ScrapingProviderInterface):
    """ScrapingProviderInterface over the BeeSoft Social API."""

    capability = "scraping"

    def scrape_profile(self, platform: str, username: str) -> ScrapedProfileData:
        platform = self._platform(platform)
        username = str(username or "").strip()
        if not username:
            raise not_sent(self.capability, "the username is empty")
        result = self.client.post("/v1/scraping/profile", {"platform": platform, "username": username},
                                  capability=self.capability)
        profile = obj(result.data, "profile", result.request_id, self.capability)
        return ScrapedProfileData(
            platform=profile.get("platform") if profile.get("platform") in PLATFORMS else platform,
            user_id=text(profile.get("user_id")),
            username=text(profile.get("username")) or username.lstrip("@"),
            display_name=text(profile.get("display_name")),
            bio=optional_text(profile.get("bio")),
            profile_url=url(profile.get("profile_url")),
            avatar_url=url(profile.get("avatar_url")) or None,
            follower_count=count(profile.get("follower_count")),
            following_count=count(profile.get("following_count")),
            post_count=count(profile.get("post_count")),
            is_verified=profile.get("is_verified") is True,
            is_private=profile.get("is_private") is True,
            joined_date=optional_timestamp(profile.get("joined_date")),
            location=optional_text(profile.get("location")),
            website=optional_text(profile.get("website")),
            raw_data=raw_data(result.request_id),
        )

    def scrape_thread(self, platform: str, post_url: str, max_replies: int = 100) -> ScrapedThreadData:
        platform = self._platform(platform)
        post_url = str(post_url or "").strip()
        if not post_url:
            raise not_sent(self.capability, "the post URL is empty")
        body = {"platform": platform, "post_url": post_url, "max_replies": clamp_replies(max_replies)}
        return self._thread(self.client.post("/v1/scraping/thread", body, capability=self.capability), platform)

    def _thread(self, result: ApiResult, platform: str) -> ScrapedThreadData:
        thread = obj(result.data, "thread", result.request_id, self.capability)
        retrieved_at = parse_timestamp(result.data.get("retrieved_at"))
        root = thread.get("root_post") if isinstance(thread.get("root_post"), dict) else {}
        replies = [
            ThreadReply(
                reply_id=text(reply.get("reply_id")),
                author_username=text(reply.get("author_username")),
                content=text(reply.get("content")),
                published_at=parse_timestamp(reply.get("published_at"), retrieved_at),
                likes=count(reply.get("likes")),
                replies_count=count(reply.get("replies_count")),
            )
            for reply in items(thread, "replies", result.request_id, self.capability)
        ]
        return ScrapedThreadData(
            thread_id=text(thread.get("thread_id")),
            platform=thread.get("platform") if thread.get("platform") in PLATFORMS else platform,
            root_post={key: value for key, value in root.items() if value is not None},
            replies=replies,
            total_replies=count(thread.get("total_replies")),
            participants=string_list(thread.get("participants")),
            raw_data=raw_data(result.request_id),
        )

    def _platform(self, value: Any) -> str:
        platform = str(value or "").strip().lower()
        if platform not in PLATFORMS:
            raise not_sent(self.capability, "the platform must be twitter or instagram")
        return platform
