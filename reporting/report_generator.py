"""
Report generation service.

Provides logic for generating various report types.
"""
import logging
from datetime import datetime
from typing import Any

from django.utils import timezone

from listening.models import ListeningSession
from signals.models import Signal
from reporting.aggregators import DashboardAggregator
from reporting.models import Report, ReportTemplate

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Service for generating reports."""

    @classmethod
    def generate_report(cls, report: Report) -> None:
        """
        Generate a report based on its template and configuration.

        Args:
            report: The Report model instance to generate.
        """
        report.mark_generating()

        try:
            template = report.template
            config = report.config

            if template == ReportTemplate.SESSION_SUMMARY:
                content = cls._generate_session_summary(config)
            elif template == ReportTemplate.SIGNAL_ANALYSIS:
                content = cls._generate_signal_analysis(config)
            elif template == ReportTemplate.SENTIMENT_REPORT:
                content = cls._generate_sentiment_report(config)
            elif template == ReportTemplate.TREND_REPORT:
                content = cls._generate_trend_report(config)
            else:
                raise ValueError(f"Unknown template: {template}")

            # Add metadata to content
            content["_metadata"] = {
                "report_id": str(report.id),
                "template": template,
                "generated_at": timezone.now().isoformat(),
                "generated_by": report.created_by.email if report.created_by else None,
            }

            report.mark_completed(content=content)
            logger.info(f"Report {report.id} generated successfully")

        except Exception as e:
            logger.error(f"Failed to generate report {report.id}: {e}")
            report.mark_failed(str(e))
            raise

    @classmethod
    def _generate_session_summary(cls, config: dict) -> dict[str, Any]:
        """Generate a session summary report."""
        session_id = config.get("session_id")
        if not session_id:
            raise ValueError("session_id is required for session_summary template")

        try:
            session = ListeningSession.objects.get(id=session_id)
        except ListeningSession.DoesNotExist:
            raise ValueError(f"Session {session_id} not found")

        # Get session summary from aggregator
        summary = DashboardAggregator.get_session_summary(session)

        # Enhance with additional details
        include_posts = config.get("include_posts", True)
        include_charts = config.get("include_charts", True)

        report_data = {
            "title": f"Session Summary: {session.name}",
            "session": summary.get("session", {}),
            "metrics": summary.get("metrics", {}),
            "platform_breakdown": summary.get("platform_breakdown", {}),
            "sentiment": summary.get("sentiment"),
            "narratives": summary.get("narratives"),
        }

        if include_posts:
            report_data["top_posts"] = summary.get("top_posts", [])

        if include_charts:
            # Add chart-friendly data structures
            report_data["charts"] = {
                "platform_distribution": summary.get("platform_breakdown", {}),
                "sentiment_distribution": summary.get("sentiment", {}),
            }

        return report_data

    @classmethod
    def _generate_signal_analysis(cls, config: dict) -> dict[str, Any]:
        """Generate a signal analysis report."""
        signal_id = config.get("signal_id")
        if not signal_id:
            raise ValueError("signal_id is required for signal_analysis template")

        try:
            signal = Signal.objects.select_related(
                "listening_session", "created_by"
            ).get(id=signal_id)
        except Signal.DoesNotExist:
            raise ValueError(f"Signal {signal_id} not found")

        # Get related posts
        posts = signal.social_posts.all()[:50]
        post_data = []
        for post in posts:
            post_data.append({
                "id": str(post.id),
                "platform": post.platform,
                "author": post.author_username,
                "content": post.content[:500] if post.content else "",
                "engagement": post.total_engagement,
                "sentiment": getattr(post, "sentiment", None),
                "posted_at": post.published_at.isoformat() if post.published_at else None,
            })

        # Sort by engagement
        post_data.sort(key=lambda x: x["engagement"], reverse=True)

        # Calculate statistics
        total_engagement = sum(p["engagement"] for p in post_data)
        sentiments = [p["sentiment"] for p in post_data if p["sentiment"]]
        sentiment_counts = {
            "positive": sentiments.count("positive"),
            "neutral": sentiments.count("neutral"),
            "negative": sentiments.count("negative"),
        }

        return {
            "title": f"Signal Analysis: {signal.keyword}",
            "signal": {
                "id": str(signal.id),
                "keyword": signal.keyword,
                "hashtag": signal.hashtag,
                "display_hashtag": signal.display_hashtag,
                "source": signal.source,
                "status": signal.status,
                "relevance_score": signal.relevance_score,
                "created_at": signal.created_at.isoformat(),
            },
            "session": {
                "id": str(signal.listening_session.id) if signal.listening_session else None,
                "name": signal.listening_session.name if signal.listening_session else None,
            },
            "statistics": {
                "post_count": len(post_data),
                "total_engagement": total_engagement,
                "average_engagement": total_engagement / len(post_data) if post_data else 0,
                "sentiment_distribution": sentiment_counts,
            },
            "top_posts": post_data[:20],
        }

    @classmethod
    def _generate_sentiment_report(cls, config: dict) -> dict[str, Any]:
        """Generate a sentiment analysis report based on Signal sentiment data."""
        from signals.models import Signal

        session_id = config.get("session_id")
        if not session_id:
            raise ValueError("session_id is required for sentiment_report template")

        try:
            session = ListeningSession.objects.get(id=session_id)
        except ListeningSession.DoesNotExist:
            raise ValueError(f"Session {session_id} not found")

        # Get signals with sentiment analysis for this session
        signals = Signal.objects.filter(
            listening_session=session
        ).exclude(
            sentiment__isnull=True
        ).exclude(
            sentiment=""
        )

        # Count sentiments from signals
        sentiment_counts = {
            "positive": signals.filter(sentiment="positive").count(),
            "neutral": signals.filter(sentiment="neutral").count(),
            "negative": signals.filter(sentiment="negative").count(),
        }
        total = sum(sentiment_counts.values())

        # Calculate percentages
        sentiment_percentages = {}
        for key, count in sentiment_counts.items():
            sentiment_percentages[key] = round((count / total * 100) if total > 0 else 0, 1)

        # Get sample posts for each sentiment (from signals with that sentiment)
        sample_posts = {}
        for sentiment in ["positive", "negative", "neutral"]:
            sentiment_signals = signals.filter(sentiment=sentiment)
            samples = []
            for sig in sentiment_signals[:3]:  # Get posts from up to 3 signals
                posts = list(sig.social_posts.all()[:10])
                posts.sort(key=lambda p: p.total_engagement, reverse=True)
                for p in posts[:2]:  # Take top 2 posts per signal
                    samples.append({
                        "content": p.content[:200] if p.content else "",
                        "author": p.author_username,
                        "engagement": p.total_engagement,
                        "signal": sig.keyword,
                    })
            sample_posts[sentiment] = samples[:5]

        return {
            "title": f"Sentiment Report: {session.name}",
            "session": {
                "id": str(session.id),
                "name": session.name,
            },
            "summary": {
                "total_analyzed": total,
                "counts": sentiment_counts,
                "percentages": sentiment_percentages,
            },
            "dominant_sentiment": max(sentiment_counts, key=sentiment_counts.get) if total > 0 else None,
            "sample_posts": sample_posts,
        }

    @classmethod
    def _generate_trend_report(cls, config: dict) -> dict[str, Any]:
        """Generate a trending topics report."""
        days = config.get("days", 7)
        limit = config.get("limit", 20)

        # Get trending signals
        trending = DashboardAggregator.get_trending_signals(days=days, limit=limit)

        # Get sentiment trends
        sentiment_trends = DashboardAggregator.get_sentiment_trends(days=days)

        return {
            "title": f"Trend Report - Last {days} Days",
            "period": {
                "days": days,
                "start_date": (timezone.now() - timezone.timedelta(days=days)).date().isoformat(),
                "end_date": timezone.now().date().isoformat(),
            },
            "trending_signals": trending,
            "sentiment_trends": sentiment_trends,
            "summary": {
                "total_signals": len(trending),
                "top_signal": trending[0] if trending else None,
            },
        }

    @classmethod
    def get_available_templates(cls) -> list[dict[str, Any]]:
        """Get list of available report templates."""
        templates = []
        for template_id, template_name in ReportTemplate.CHOICES:
            templates.append({
                "id": template_id,
                "name": template_name,
                "description": ReportTemplate.DESCRIPTIONS.get(template_id, ""),
                "required_params": ReportTemplate.REQUIRED_PARAMS.get(template_id, []),
            })
        return templates
