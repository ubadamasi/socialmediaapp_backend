"""
Scraping interface for deep content extraction.

Defines the contract for scraping user profiles and conversation threads (served by the BeeSoft Social API, where
it is switched off unless enabled for this deployment).
"""
from abc import abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional

from .provider import BaseProvider


@dataclass
class ScrapedProfileData:
    """
    Scraped user profile data.

    Contains detailed information about a social media user profile.
    """
    platform: str
    user_id: str
    username: str
    display_name: str
    bio: Optional[str] = None
    profile_url: str = ""
    avatar_url: Optional[str] = None
    follower_count: int = 0
    following_count: int = 0
    post_count: int = 0
    is_verified: bool = False
    is_private: bool = False
    joined_date: Optional[datetime] = None
    location: Optional[str] = None
    website: Optional[str] = None
    raw_data: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "platform": self.platform,
            "user_id": self.user_id,
            "username": self.username,
            "display_name": self.display_name,
            "bio": self.bio,
            "profile_url": self.profile_url,
            "avatar_url": self.avatar_url,
            "follower_count": self.follower_count,
            "following_count": self.following_count,
            "post_count": self.post_count,
            "is_verified": self.is_verified,
            "is_private": self.is_private,
            "joined_date": self.joined_date.isoformat() if self.joined_date else None,
            "location": self.location,
            "website": self.website,
        }

    @property
    def influence_score(self) -> float:
        """Calculate a basic influence score."""
        if self.follower_count == 0:
            return 0.0
        ratio = self.follower_count / max(self.following_count, 1)
        verified_bonus = 1.5 if self.is_verified else 1.0
        return min(ratio * verified_bonus, 100.0)


@dataclass
class ThreadReply:
    """A reply in a conversation thread."""
    reply_id: str
    author_username: str
    content: str
    published_at: datetime
    likes: int = 0
    replies_count: int = 0

    def to_dict(self) -> dict:
        return {
            "reply_id": self.reply_id,
            "author_username": self.author_username,
            "content": self.content,
            "published_at": self.published_at.isoformat() if self.published_at else None,
            "likes": self.likes,
            "replies_count": self.replies_count,
        }


@dataclass
class ScrapedThreadData:
    """
    Scraped conversation thread data.

    Contains the root post and all replies in a conversation.
    """
    thread_id: str
    platform: str
    root_post: dict
    replies: List[ThreadReply] = field(default_factory=list)
    total_replies: int = 0
    participants: List[str] = field(default_factory=list)
    raw_data: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "thread_id": self.thread_id,
            "platform": self.platform,
            "root_post": self.root_post,
            "replies": [r.to_dict() for r in self.replies],
            "total_replies": self.total_replies,
            "participants": self.participants,
        }

    @property
    def total_engagement(self) -> Dict[str, int]:
        """Calculate total engagement across thread."""
        total_likes = sum(r.likes for r in self.replies)
        return {
            "replies": len(self.replies),
            "likes": total_likes,
            "participants": len(self.participants),
        }


class ScrapingProviderInterface(BaseProvider):
    """
    Abstract interface for deep scraping.

    Implementations must inherit from this class and implement the
    abstract methods.
    """

    @abstractmethod
    def scrape_profile(
        self,
        platform: str,
        username: str,
    ) -> ScrapedProfileData:
        """
        Scrape detailed profile information for a user.

        Args:
            platform: Social media platform (twitter, instagram).
            username: Username to scrape.

        Returns:
            ScrapedProfileData with profile details.

        Raises:
            IntegrationError: If scraping fails.
        """
        pass

    @abstractmethod
    def scrape_thread(
        self,
        platform: str,
        post_url: str,
        max_replies: int = 100,
    ) -> ScrapedThreadData:
        """
        Scrape a conversation thread with replies.

        Args:
            platform: Social media platform.
            post_url: URL of the root post.
            max_replies: Maximum number of replies to fetch.

        Returns:
            ScrapedThreadData with thread content.

        Raises:
            IntegrationError: If scraping fails.
        """
        pass

    def scrape_profiles_batch(
        self,
        platform: str,
        usernames: List[str],
    ) -> List[ScrapedProfileData]:
        """
        Scrape multiple profiles in batch.

        Args:
            platform: Social media platform.
            usernames: List of usernames to scrape.

        Returns:
            List of ScrapedProfileData for each user.
        """
        results = []
        for username in usernames:
            try:
                profile = self.scrape_profile(platform, username)
                results.append(profile)
            except Exception:
                # Skip failed profiles, log handled elsewhere
                pass
        return results
