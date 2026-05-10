"""
Dashboard data aggregators.

Provides aggregated metrics and statistics for dashboard displays.
"""
import logging
from datetime import timedelta
from typing import TYPE_CHECKING

from django.db.models import Count, Avg, Q
from django.utils import timezone

from core.enums import FlowStatus, SentimentType, Platform

if TYPE_CHECKING:
    from listening.models import ListeningSession

logger = logging.getLogger(__name__)


class DashboardAggregator:
    """
    Aggregates data for dashboard displays.

    Provides methods to compute various metrics across sessions.
    """

    @staticmethod
    def get_system_overview() -> dict:
        """
        Get overall system statistics.

        Returns:
            Dictionary with system-wide metrics
        """
        from listening.models import ListeningSession, NewsArticle, SocialPost
        from signals.models import Signal
        from analysis.models import AnalysisResult
        from flows.models import FlowExecution

        now = timezone.now()
        last_24h = now - timedelta(hours=24)
        last_7d = now - timedelta(days=7)

        return {
            "sessions": {
                "total": ListeningSession.objects.count(),
                "active": ListeningSession.objects.filter(
                    status__in=[FlowStatus.PENDING.value, FlowStatus.RUNNING.value]
                ).count(),
                "completed_24h": ListeningSession.objects.filter(
                    status=FlowStatus.COMPLETED.value,
                    completed_at__gte=last_24h,
                ).count(),
                "completed_7d": ListeningSession.objects.filter(
                    status=FlowStatus.COMPLETED.value,
                    completed_at__gte=last_7d,
                ).count(),
            },
            "content": {
                "total_articles": NewsArticle.objects.count(),
                "total_posts": SocialPost.objects.count(),
                "articles_24h": NewsArticle.objects.filter(created_at__gte=last_24h).count(),
                "posts_24h": SocialPost.objects.filter(created_at__gte=last_24h).count(),
            },
            "signals": {
                "total": Signal.objects.count(),
                "active": Signal.objects.filter(status="active").count(),
                "discovered_24h": Signal.objects.filter(created_at__gte=last_24h).count(),
            },
            "analysis": {
                "total_results": AnalysisResult.objects.count(),
                "by_type": dict(
                    AnalysisResult.objects.values("analysis_type").annotate(
                        count=Count("id")
                    ).values_list("analysis_type", "count")
                ),
            },
            "flows": {
                "total": FlowExecution.objects.count(),
                "by_status": dict(
                    FlowExecution.objects.values("status").annotate(
                        count=Count("id")
                    ).values_list("status", "count")
                ),
            },
        }

    @staticmethod
    def get_session_summary(session: "ListeningSession") -> dict:
        """
        Get summary metrics for a specific session.

        Args:
            session: The listening session to summarize

        Returns:
            Dictionary with session metrics
        """
        from analysis.models import AnalysisResult
        from core.enums import AnalysisType

        # Get sentiment breakdown
        sentiment_result = session.analysis_results.filter(
            analysis_type=AnalysisType.SENTIMENT.value
        ).first()

        sentiment_data = None
        emotion_data = None
        if sentiment_result:
            sentiment_data = {
                "overall": sentiment_result.overall_sentiment,
                "confidence": sentiment_result.sentiment_confidence,
                "breakdown": sentiment_result.sentiment_breakdown,
            }
            if sentiment_result.dominant_emotion:
                emotion_data = {
                    "dominant": sentiment_result.dominant_emotion,
                    "confidence": sentiment_result.emotion_confidence,
                    "breakdown": sentiment_result.emotion_breakdown,
                }

        # Get narrative summary
        narrative_result = session.analysis_results.filter(
            analysis_type=AnalysisType.NARRATIVE.value
        ).first()

        narrative_data = None
        if narrative_result:
            narrative_data = {
                "dominant_narratives": narrative_result.dominant_narratives[:5],
                "themes": narrative_result.themes[:5],
                "key_entities": narrative_result.entities[:10],
            }

        # Platform breakdown
        platform_breakdown = dict(
            session.social_posts.values("platform").annotate(
                count=Count("id")
            ).values_list("platform", "count")
        )

        # Top engaged posts
        top_posts = []
        for post in session.social_posts.order_by("-published_at")[:5]:
            engagement = post.engagement or {}
            total = sum(engagement.values()) if engagement else 0
            top_posts.append({
                "id": str(post.id),
                "platform": post.platform,
                "author": post.author_username,
                "content_preview": post.content[:100] + "..." if len(post.content) > 100 else post.content,
                "engagement": total,
            })

        # Flow execution info
        flow_info = None
        if hasattr(session, 'flow_execution'):
            flow = session.flow_execution
            flow_info = {
                "status": flow.status,
                "progress": flow.progress_percentage,
                "current_step": flow.current_step,
                "duration_seconds": flow.duration_seconds,
            }

        # Alerts summary for this session
        from alerts.models import Alert
        from core.enums import SeverityBand

        session_alerts = Alert.objects.filter(listening_session=session)
        total_alerts = session_alerts.count()
        alerts_data = None
        if total_alerts:
            band_counts = {b.value: 0 for b in SeverityBand}
            for sev in session_alerts.values_list("severity", flat=True):
                band_counts[SeverityBand.from_score(sev).value] += 1
            recent = [
                {
                    "id": str(a.id),
                    "flag_type": a.flag_type,
                    "severity": a.severity,
                    "severity_band": SeverityBand.from_score(a.severity).value,
                    "status": a.status,
                    "flag_count": a.flag_count,
                }
                for a in session_alerts.order_by("-severity", "-created_at")[:5]
            ]
            alerts_data = {
                "total": total_alerts,
                "by_status": dict(
                    session_alerts.values_list("status").annotate(count=Count("id"))
                ),
                "by_severity_band": band_counts,
                "by_flag_type": dict(
                    session_alerts.values_list("flag_type").annotate(count=Count("id"))
                ),
                "recent": recent,
            }

        return {
            "session": {
                "id": str(session.id),
                "name": session.name,
                "flow_type": session.flow_type,
                "status": session.status,
                "created_at": session.created_at.isoformat(),
                "started_at": session.started_at.isoformat() if session.started_at else None,
                "completed_at": session.completed_at.isoformat() if session.completed_at else None,
            },
            "metrics": {
                "article_count": session.article_count,
                "post_count": session.post_count,
                "signal_count": session.signals.count(),
                "enrichment_count": session.enrichment_results.count(),
            },
            "platform_breakdown": platform_breakdown,
            "sentiment": sentiment_data,
            "emotion": emotion_data,
            "narratives": narrative_data,
            "alerts": alerts_data,
            "top_posts": top_posts,
            "flow": flow_info,
        }

    @staticmethod
    def get_trending_signals(days: int = 7, limit: int = 10) -> list[dict]:
        """
        Get trending signals from recent sessions.

        Args:
            days: Number of days to look back
            limit: Maximum signals to return

        Returns:
            List of trending signals with metrics
        """
        from signals.models import Signal

        cutoff = timezone.now() - timedelta(days=days)

        # Get signals with post counts
        # Note: Signal model has a post_count field, so use a different annotation name
        signals = Signal.objects.filter(
            created_at__gte=cutoff,
        ).annotate(
            related_post_count=Count("social_posts"),
        ).order_by("-related_post_count", "-relevance_score")[:limit]

        return [
            {
                "id": str(s.id),
                "keyword": s.keyword,
                "hashtag": s.display_hashtag,
                "source": s.source,
                "post_count": s.related_post_count,
                "relevance_score": s.relevance_score,
            }
            for s in signals
        ]

    @staticmethod
    def get_sentiment_trends(days: int = 30) -> list[dict]:
        """
        Get sentiment trends over time.

        Args:
            days: Number of days to analyze

        Returns:
            List of daily sentiment aggregations
        """
        from analysis.models import AnalysisResult
        from core.enums import AnalysisType
        from django.db.models.functions import TruncDate

        cutoff = timezone.now() - timedelta(days=days)

        daily_sentiment = AnalysisResult.objects.filter(
            analysis_type=AnalysisType.SENTIMENT.value,
            created_at__gte=cutoff,
        ).annotate(
            date=TruncDate("created_at")
        ).values("date", "overall_sentiment").annotate(
            count=Count("id")
        ).order_by("date")

        # Restructure for charting
        trends = {}
        for item in daily_sentiment:
            date_str = item["date"].isoformat()
            if date_str not in trends:
                trends[date_str] = {"date": date_str, "positive": 0, "neutral": 0, "negative": 0}
            sentiment = item["overall_sentiment"]
            if sentiment in trends[date_str]:
                trends[date_str][sentiment] = item["count"]

        return list(trends.values())

    @staticmethod
    def get_keyword_frequency(days: int = 7, limit: int = 20) -> dict:
        """
        Get keyword frequency analysis.

        Args:
            days: Number of days to analyze
            limit: Maximum keywords to return

        Returns:
            Dictionary with keyword frequency data
        """
        from signals.models import Signal
        from django.db.models import Sum
        from django.db.models.functions import TruncDate

        cutoff = timezone.now() - timedelta(days=days)
        previous_cutoff = cutoff - timedelta(days=days)

        # Current period keywords
        # Note: Signal model has a post_count field, so we use a different annotation name
        current_signals = Signal.objects.filter(
            created_at__gte=cutoff
        ).annotate(
            related_post_count=Count("social_posts")
        ).order_by("-related_post_count")[:limit]

        # Previous period for trend comparison
        previous_signals = Signal.objects.filter(
            created_at__gte=previous_cutoff,
            created_at__lt=cutoff
        ).values("keyword").annotate(
            count=Count("social_posts")
        )
        previous_counts = {s["keyword"]: s["count"] for s in previous_signals}

        keywords = []
        for signal in current_signals:
            current_count = signal.related_post_count
            previous_count = previous_counts.get(signal.keyword, 0)

            if previous_count > 0:
                change = ((current_count - previous_count) / previous_count) * 100
                if change > 10:
                    trend = "up"
                elif change < -10:
                    trend = "down"
                else:
                    trend = "stable"
            else:
                trend = "new" if current_count > 0 else "stable"

            keywords.append({
                "keyword": signal.keyword,
                "hashtag": signal.display_hashtag,
                "count": current_count,
                "trend": trend,
                "relevance_score": signal.relevance_score,
            })

        from listening.models import SocialPost
        total_posts = SocialPost.objects.filter(created_at__gte=cutoff).count()

        return {
            "period": f"{days}d",
            "keywords": keywords,
            "total_posts_analyzed": total_posts,
        }

    @staticmethod
    def get_platform_distribution(days: int = 7) -> dict:
        """
        Get platform distribution analytics.

        Args:
            days: Number of days to analyze

        Returns:
            Dictionary with platform distribution data
        """
        from listening.models import SocialPost
        from django.db.models.functions import TruncDate

        cutoff = timezone.now() - timedelta(days=days)

        # Overall platform counts
        platform_counts = dict(
            SocialPost.objects.filter(
                created_at__gte=cutoff
            ).values("platform").annotate(
                count=Count("id")
            ).values_list("platform", "count")
        )

        total = sum(platform_counts.values())

        platforms = {}
        for platform, count in platform_counts.items():
            percentage = round((count / total * 100) if total > 0 else 0, 1)
            platforms[platform] = {
                "count": count,
                "percentage": percentage,
            }

        # Daily breakdown
        daily_data = SocialPost.objects.filter(
            created_at__gte=cutoff
        ).annotate(
            date=TruncDate("created_at")
        ).values("date", "platform").annotate(
            count=Count("id")
        ).order_by("date")

        by_day = {}
        for item in daily_data:
            date_str = item["date"].isoformat()
            if date_str not in by_day:
                by_day[date_str] = {"date": date_str}
            by_day[date_str][item["platform"]] = item["count"]

        return {
            "period": f"{days}d",
            "platforms": platforms,
            "by_day": list(by_day.values()),
        }

    @staticmethod
    def get_engagement_metrics(days: int = 7) -> dict:
        """
        Get engagement metrics over time.

        Args:
            days: Number of days to analyze

        Returns:
            Dictionary with engagement metrics
        """
        from listening.models import SocialPost
        from django.db.models.functions import TruncDate
        from collections import defaultdict

        cutoff = timezone.now() - timedelta(days=days)

        # Get posts with engagement data
        posts = SocialPost.objects.filter(created_at__gte=cutoff)

        # Calculate daily engagement by iterating (engagement is a JSONField)
        daily_stats = defaultdict(lambda: {"posts": 0, "likes": 0, "shares": 0, "comments": 0})
        total_likes = 0
        total_shares = 0
        total_comments = 0
        total_posts = 0

        for post in posts.iterator():
            date_key = post.created_at.date().isoformat()
            engagement = post.engagement or {}

            likes = engagement.get("likes", 0) or 0
            shares = engagement.get("shares", 0) or engagement.get("retweets", 0) or 0
            comments = engagement.get("comments", 0) or engagement.get("replies", 0) or 0

            daily_stats[date_key]["posts"] += 1
            daily_stats[date_key]["likes"] += likes
            daily_stats[date_key]["shares"] += shares
            daily_stats[date_key]["comments"] += comments

            total_likes += likes
            total_shares += shares
            total_comments += comments
            total_posts += 1

        # Sort by date and build response
        by_day = []
        for date_str in sorted(daily_stats.keys()):
            stats = daily_stats[date_str]
            by_day.append({
                "date": date_str,
                "posts": stats["posts"],
                "likes": stats["likes"],
                "shares": stats["shares"],
                "comments": stats["comments"],
                "total_engagement": stats["likes"] + stats["shares"] + stats["comments"],
            })

        total_engagement = total_likes + total_shares + total_comments
        avg_engagement = round(total_engagement / total_posts, 2) if total_posts else 0

        return {
            "period": f"{days}d",
            "summary": {
                "total_posts": total_posts,
                "total_likes": total_likes,
                "total_shares": total_shares,
                "total_comments": total_comments,
                "average_engagement_per_post": avg_engagement,
            },
            "by_day": by_day,
        }

    @staticmethod
    def get_top_authors(days: int = 7, limit: int = 20) -> dict:
        """
        Get top authors/influencers by engagement.

        Args:
            days: Number of days to analyze
            limit: Maximum authors to return

        Returns:
            Dictionary with top authors data
        """
        from listening.models import SocialPost
        from collections import defaultdict

        cutoff = timezone.now() - timedelta(days=days)

        # Aggregate by author (engagement is a JSONField, so calculate in Python)
        posts = SocialPost.objects.filter(
            created_at__gte=cutoff
        ).exclude(
            author_username__isnull=True
        ).exclude(
            author_username=""
        )

        # Build author stats
        author_data = defaultdict(lambda: {
            "name": "",
            "platform": "",
            "post_count": 0,
            "total_likes": 0,
            "total_shares": 0,
            "total_comments": 0,
        })

        for post in posts.iterator():
            key = (post.author_username, post.platform)
            engagement = post.engagement or {}

            author_data[key]["name"] = post.author_display_name or post.author_username
            author_data[key]["platform"] = post.platform
            author_data[key]["post_count"] += 1
            author_data[key]["total_likes"] += engagement.get("likes", 0) or 0
            author_data[key]["total_shares"] += engagement.get("shares", 0) or engagement.get("retweets", 0) or 0
            author_data[key]["total_comments"] += engagement.get("comments", 0) or engagement.get("replies", 0) or 0

        authors = []
        for (handle, platform), stats in author_data.items():
            total_engagement = stats["total_likes"] + stats["total_shares"] + stats["total_comments"]
            avg_engagement = round(total_engagement / stats["post_count"], 2) if stats["post_count"] else 0

            authors.append({
                "handle": handle,
                "name": stats["name"] or handle,
                "platform": stats["platform"],
                "post_count": stats["post_count"],
                "total_engagement": total_engagement,
                "avg_engagement_per_post": avg_engagement,
            })

        # Sort by total engagement
        authors.sort(key=lambda x: x["total_engagement"], reverse=True)

        return {
            "period": f"{days}d",
            "authors": authors[:limit],
        }

    @staticmethod
    def get_content_timeline(days: int = 7, interval: str = "day") -> dict:
        """
        Get content creation timeline.

        Args:
            days: Number of days to analyze
            interval: Time interval (hour, day)

        Returns:
            Dictionary with timeline data
        """
        from listening.models import SocialPost, NewsArticle
        from django.db.models.functions import TruncDate, TruncHour

        cutoff = timezone.now() - timedelta(days=days)
        trunc_func = TruncHour if interval == "hour" else TruncDate

        # Social posts timeline
        posts_timeline = SocialPost.objects.filter(
            created_at__gte=cutoff
        ).annotate(
            time_bucket=trunc_func("created_at")
        ).values("time_bucket").annotate(
            count=Count("id")
        ).order_by("time_bucket")

        # News articles timeline
        articles_timeline = NewsArticle.objects.filter(
            created_at__gte=cutoff
        ).annotate(
            time_bucket=trunc_func("created_at")
        ).values("time_bucket").annotate(
            count=Count("id")
        ).order_by("time_bucket")

        # Merge timelines
        timeline = {}
        for item in posts_timeline:
            ts = item["time_bucket"].isoformat()
            if ts not in timeline:
                timeline[ts] = {"timestamp": ts, "posts": 0, "articles": 0}
            timeline[ts]["posts"] = item["count"]

        for item in articles_timeline:
            ts = item["time_bucket"].isoformat()
            if ts not in timeline:
                timeline[ts] = {"timestamp": ts, "posts": 0, "articles": 0}
            timeline[ts]["articles"] = item["count"]

        # Sort and return
        sorted_timeline = sorted(timeline.values(), key=lambda x: x["timestamp"])

        return {
            "period": f"{days}d",
            "interval": interval,
            "timeline": sorted_timeline,
        }
