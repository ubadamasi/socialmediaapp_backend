"""
Data exporters for reporting.

Provides export functionality for session data in various formats.
"""
import csv
import io
import json
import logging
from typing import TYPE_CHECKING
from common.csvsafe import safe_csv_writer

if TYPE_CHECKING:
    from listening.models import ListeningSession

logger = logging.getLogger(__name__)


class CSVExporter:
    """
    Exports session data to CSV format.
    """

    @staticmethod
    def export_session_posts(session: "ListeningSession") -> str:
        """
        Export social posts from a session to CSV.

        Args:
            session: The listening session to export

        Returns:
            CSV string content
        """
        output = io.StringIO()
        writer = safe_csv_writer(output)

        # Header
        writer.writerow([
            "post_id",
            "platform",
            "author_username",
            "author_display_name",
            "content",
            "published_at",
            "post_url",
            "likes",
            "retweets",
            "replies",
            "hashtags",
            "mentions",
            "signal_keyword",
        ])

        # Data rows
        for post in session.social_posts.select_related("signal").all():
            engagement = post.engagement or {}
            writer.writerow([
                post.post_id,
                post.platform,
                post.author_username,
                post.author_display_name,
                post.content.replace("\n", " "),  # Flatten for CSV
                post.published_at.isoformat(),
                post.post_url,
                engagement.get("likes", 0),
                engagement.get("retweets", engagement.get("shares", 0)),
                engagement.get("replies", engagement.get("comments", 0)),
                ",".join(post.hashtags) if post.hashtags else "",
                ",".join(post.mentions) if post.mentions else "",
                post.signal.keyword if post.signal else "",
            ])

        return output.getvalue()

    @staticmethod
    def export_session_articles(session: "ListeningSession") -> str:
        """
        Export news articles from a session to CSV.

        Args:
            session: The listening session to export

        Returns:
            CSV string content
        """
        output = io.StringIO()
        writer = safe_csv_writer(output)

        # Header
        writer.writerow([
            "article_id",
            "title",
            "description",
            "source_name",
            "source_url",
            "published_at",
            "category",
            "keywords",
        ])

        # Data rows
        for article in session.news_articles.all():
            writer.writerow([
                article.article_id,
                article.title,
                article.description.replace("\n", " "),
                article.source_name,
                article.source_url,
                article.published_at.isoformat(),
                article.category,
                ",".join(article.keywords) if article.keywords else "",
            ])

        return output.getvalue()

    @staticmethod
    def export_session_signals(session: "ListeningSession") -> str:
        """
        Export signals from a session to CSV.

        Args:
            session: The listening session to export

        Returns:
            CSV string content
        """
        output = io.StringIO()
        writer = safe_csv_writer(output)

        # Header
        writer.writerow([
            "id",
            "keyword",
            "hashtag",
            "source",
            "status",
            "relevance_score",
            "post_count",
            "created_at",
        ])

        # Data rows
        # Note: Signal model has a post_count field, so use a different annotation name
        for signal in session.signals.annotate(
            related_post_count=Count("social_posts")
        ).all():
            writer.writerow([
                str(signal.id),
                signal.keyword,
                signal.hashtag,
                signal.source,
                signal.status,
                signal.relevance_score,
                signal.related_post_count,
                signal.created_at.isoformat(),
            ])

        return output.getvalue()


class JSONExporter:
    """
    Exports session data to JSON format.
    """

    @staticmethod
    def export_session_full(session: "ListeningSession") -> str:
        """
        Export full session data to JSON.

        Args:
            session: The listening session to export

        Returns:
            JSON string content
        """
        from reporting.aggregators import DashboardAggregator

        # Get summary
        summary = DashboardAggregator.get_session_summary(session)

        # Add detailed data
        data = {
            "summary": summary,
            "signals": [
                {
                    "id": str(s.id),
                    "keyword": s.keyword,
                    "hashtag": s.hashtag,
                    "source": s.source,
                    "status": s.status,
                    "relevance_score": s.relevance_score,
                }
                for s in session.signals.all()
            ],
            "articles": [
                {
                    "id": str(a.id),
                    "article_id": a.article_id,
                    "title": a.title,
                    "description": a.description,
                    "source_name": a.source_name,
                    "source_url": a.source_url,
                    "published_at": a.published_at.isoformat(),
                    "category": a.category,
                    "keywords": a.keywords,
                }
                for a in session.news_articles.all()[:100]
            ],
            "posts": [
                {
                    "id": str(p.id),
                    "post_id": p.post_id,
                    "platform": p.platform,
                    "author_username": p.author_username,
                    "content": p.content,
                    "published_at": p.published_at.isoformat(),
                    "post_url": p.post_url,
                    "engagement": p.engagement,
                    "hashtags": p.hashtags,
                    "mentions": p.mentions,
                }
                for p in session.social_posts.all()[:500]
            ],
            "analysis": [
                {
                    "id": str(a.id),
                    "type": a.analysis_type,
                    "sentiment": a.overall_sentiment,
                    "narratives": a.dominant_narratives,
                    "themes": a.themes,
                    "summary": a.summary,
                }
                for a in session.analysis_results.all()
            ],
            "enrichments": [
                {
                    "id": str(e.id),
                    "type": e.enrichment_type,
                    "platform": e.platform,
                    "target": e.target_identifier,
                    "follower_count": e.follower_count,
                    "is_verified": e.is_verified,
                    "influence_score": e.influence_score,
                }
                for e in session.enrichment_results.all()
            ],
        }

        return json.dumps(data, indent=2, default=str)


# Import Count for signal export
from django.db.models import Count
