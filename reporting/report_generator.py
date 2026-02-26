"""
Report generation service.

Provides logic for generating various report types with comprehensive
data aggregation from all available models.
"""
import logging
from collections import Counter, defaultdict
from datetime import timedelta
from typing import Any

from django.db.models import Count, Q
from django.db.models.functions import TruncDate, TruncHour
from django.utils import timezone

from listening.models import ListeningSession, SocialPost, NewsArticle
from signals.models import Signal
from reporting.aggregators import DashboardAggregator
from reporting.models import Report, ReportTemplate

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _engagement_breakdown(post) -> dict:
    """Extract granular engagement from a SocialPost."""
    eng = post.engagement or {}
    return {
        "likes": eng.get("likes", 0) or 0,
        "shares": eng.get("shares", 0) or eng.get("retweets", 0) or 0,
        "comments": eng.get("comments", 0) or eng.get("replies", 0) or 0,
        "total": post.total_engagement,
    }


def _post_dict(post, content_len: int = 300) -> dict:
    """Serialise a SocialPost to a rich dictionary."""
    eng = _engagement_breakdown(post)
    return {
        "id": str(post.id),
        "platform": post.platform,
        "author": post.author_username,
        "author_display_name": post.author_display_name or post.author_username,
        "content": (post.content[:content_len] + "...") if post.content and len(post.content) > content_len else (post.content or ""),
        "post_url": post.post_url,
        "published_at": post.published_at.isoformat() if post.published_at else None,
        "hashtags": post.hashtags or [],
        "mentions": post.mentions or [],
        "engagement": eng,
    }


def _aggregate_engagement(posts_qs) -> dict:
    """Aggregate engagement across a queryset (iterated in Python because
    engagement is a JSONField)."""
    totals = {"likes": 0, "shares": 0, "comments": 0, "total": 0, "post_count": 0}
    for p in posts_qs.iterator():
        eng = p.engagement or {}
        totals["likes"] += eng.get("likes", 0) or 0
        totals["shares"] += eng.get("shares", 0) or eng.get("retweets", 0) or 0
        totals["comments"] += eng.get("comments", 0) or eng.get("replies", 0) or 0
        totals["total"] += p.total_engagement
        totals["post_count"] += 1
    if totals["post_count"]:
        totals["avg_per_post"] = round(totals["total"] / totals["post_count"], 2)
    else:
        totals["avg_per_post"] = 0
    return totals


def _top_hashtags(posts_qs, limit: int = 15) -> list[dict]:
    """Extract the most frequent hashtags from a posts queryset."""
    counter: Counter = Counter()
    for p in posts_qs.iterator():
        for tag in (p.hashtags or []):
            counter[tag.lower().strip("#")] += 1
    return [{"hashtag": f"#{t}", "count": c} for t, c in counter.most_common(limit)]


def _top_mentions(posts_qs, limit: int = 10) -> list[dict]:
    counter: Counter = Counter()
    for p in posts_qs.iterator():
        for m in (p.mentions or []):
            counter[m.lower().strip("@")] += 1
    return [{"mention": f"@{m}", "count": c} for m, c in counter.most_common(limit)]


def _hourly_distribution(posts_qs) -> list[dict]:
    """Posts grouped by hour-of-day (0-23)."""
    buckets = defaultdict(int)
    for p in posts_qs.iterator():
        if p.published_at:
            buckets[p.published_at.hour] += 1
    return [{"hour": h, "posts": buckets.get(h, 0)} for h in range(24)]


def _daily_volume(posts_qs) -> list[dict]:
    """Posts per calendar day (sorted)."""
    data = (
        posts_qs
        .annotate(date=TruncDate("published_at"))
        .values("date")
        .annotate(count=Count("id"))
        .order_by("date")
    )
    return [{"date": d["date"].isoformat(), "posts": d["count"]} for d in data if d["date"]]


def _platform_engagement(posts_qs) -> list[dict]:
    """Per-platform engagement totals."""
    buckets: dict[str, dict] = defaultdict(lambda: {"posts": 0, "likes": 0, "shares": 0, "comments": 0, "total": 0})
    for p in posts_qs.iterator():
        eng = p.engagement or {}
        b = buckets[p.platform]
        b["posts"] += 1
        b["likes"] += eng.get("likes", 0) or 0
        b["shares"] += eng.get("shares", 0) or eng.get("retweets", 0) or 0
        b["comments"] += eng.get("comments", 0) or eng.get("replies", 0) or 0
        b["total"] += p.total_engagement
    return [{"platform": k, **v} for k, v in sorted(buckets.items())]


def _top_authors(posts_qs, limit: int = 10) -> list[dict]:
    """Top authors by total engagement from a queryset."""
    author_data: dict = defaultdict(lambda: {"display_name": "", "platform": "", "posts": 0, "engagement": 0})
    for p in posts_qs.iterator():
        key = (p.author_username, p.platform)
        ad = author_data[key]
        ad["display_name"] = p.author_display_name or p.author_username
        ad["platform"] = p.platform
        ad["posts"] += 1
        ad["engagement"] += p.total_engagement
    result = []
    for (username, platform), stats in author_data.items():
        result.append({
            "username": username,
            "display_name": stats["display_name"],
            "platform": stats["platform"],
            "post_count": stats["posts"],
            "total_engagement": stats["engagement"],
            "avg_engagement": round(stats["engagement"] / stats["posts"], 1) if stats["posts"] else 0,
        })
    result.sort(key=lambda x: x["total_engagement"], reverse=True)
    return result[:limit]


def _article_summary(articles_qs, limit: int = 10) -> list[dict]:
    """Summarise top news articles."""
    articles = articles_qs.order_by("-published_at")[:limit]
    return [
        {
            "title": a.title,
            "source": a.source_name,
            "category": a.category,
            "published_at": a.published_at.isoformat() if a.published_at else None,
            "url": a.source_url,
            "keywords": (a.keywords or [])[:8],
        }
        for a in articles
    ]


def _news_source_breakdown(articles_qs) -> list[dict]:
    data = (
        articles_qs
        .values("source_name")
        .annotate(count=Count("id"))
        .order_by("-count")[:15]
    )
    return [{"source": d["source_name"], "articles": d["count"]} for d in data]


def _news_category_breakdown(articles_qs) -> list[dict]:
    data = (
        articles_qs
        .exclude(category="")
        .values("category")
        .annotate(count=Count("id"))
        .order_by("-count")[:10]
    )
    return [{"category": d["category"], "articles": d["count"]} for d in data]


def _enrichment_summary(session) -> dict:
    """Summarise enrichment results for a session."""
    from enrichment.models import EnrichmentResult
    enrichments = EnrichmentResult.objects.filter(listening_session=session)
    profiles = enrichments.filter(enrichment_type="profile")
    threads = enrichments.filter(enrichment_type="thread")

    verified_count = profiles.filter(is_verified=True).count()

    top_influencers = []
    for e in profiles.order_by("-influence_score")[:5]:
        top_influencers.append({
            "username": e.target_identifier,
            "platform": e.platform,
            "followers": e.follower_count,
            "following": e.following_count,
            "verified": e.is_verified,
            "influence_score": e.influence_score,
        })

    return {
        "total_profiles": profiles.count(),
        "total_threads": threads.count(),
        "verified_profiles": verified_count,
        "top_influencers": top_influencers,
        "thread_stats": {
            "total_replies": sum(t.reply_count or 0 for t in threads),
            "total_participants": sum(t.participant_count or 0 for t in threads),
        },
    }


def _flow_execution_info(session) -> dict | None:
    """Get flow execution details if available."""
    if not hasattr(session, "flow_execution"):
        return None
    try:
        flow = session.flow_execution
    except Exception:
        return None
    return {
        "flow_type": flow.flow_type,
        "status": flow.status,
        "progress": flow.progress_percentage,
        "current_step": flow.current_step,
        "total_steps": flow.total_steps,
        "completed_steps": flow.completed_steps or [],
        "duration_seconds": flow.duration_seconds,
        "started_at": flow.started_at.isoformat() if flow.started_at else None,
        "completed_at": flow.completed_at.isoformat() if flow.completed_at else None,
        "error_message": flow.error_message or None,
        "error_step": flow.error_step or None,
    }


# ---------------------------------------------------------------------------
# Main generator
# ---------------------------------------------------------------------------

class ReportGenerator:
    """Service for generating reports."""

    @classmethod
    def generate_report(cls, report: Report) -> None:
        """Generate a report based on its template and configuration."""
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

    # ------------------------------------------------------------------
    # SESSION SUMMARY
    # ------------------------------------------------------------------

    @classmethod
    def _generate_session_summary(cls, config: dict) -> dict[str, Any]:
        session_id = config.get("session_id")
        if not session_id:
            raise ValueError("session_id is required for session_summary template")

        try:
            session = ListeningSession.objects.get(id=session_id)
        except ListeningSession.DoesNotExist:
            raise ValueError(f"Session {session_id} not found")

        posts_qs = SocialPost.objects.filter(listening_session=session)
        articles_qs = NewsArticle.objects.filter(listening_session=session)
        signals_qs = Signal.objects.filter(listening_session=session)

        # Aggregator-based summary
        agg_summary = DashboardAggregator.get_session_summary(session)

        # Engagement breakdown
        engagement = _aggregate_engagement(posts_qs)

        # Platform engagement
        plat_eng = _platform_engagement(posts_qs)

        # Daily post volume
        daily_vol = _daily_volume(posts_qs)

        # Hour-of-day distribution
        hourly = _hourly_distribution(posts_qs)

        # Top hashtags & mentions
        hashtags = _top_hashtags(posts_qs)
        mentions = _top_mentions(posts_qs)

        # Top authors / influencers
        authors = _top_authors(posts_qs)

        # Top posts by engagement
        top_posts = sorted(
            [_post_dict(p) for p in posts_qs.order_by("-published_at")[:200]],
            key=lambda x: x["engagement"]["total"],
            reverse=True,
        )[:20]

        # News articles
        news_articles = _article_summary(articles_qs)
        news_sources = _news_source_breakdown(articles_qs)
        news_categories = _news_category_breakdown(articles_qs)

        # Enrichment
        enrichment = _enrichment_summary(session)

        # Flow execution
        flow = _flow_execution_info(session)

        # Signals overview
        signal_list = []
        for s in signals_qs.annotate(related_post_count=Count("social_posts")).order_by("-related_post_count")[:20]:
            signal_list.append({
                "keyword": s.keyword,
                "hashtag": s.display_hashtag,
                "source": s.source,
                "status": s.status,
                "relevance_score": s.relevance_score,
                "sentiment": s.sentiment,
                "sentiment_confidence": s.sentiment_confidence,
                "post_count": s.related_post_count,
            })

        return {
            "title": f"Session Summary: {session.name}",
            "session": {
                **agg_summary.get("session", {}),
                "description": session.description,
            },
            "metrics": {
                "article_count": articles_qs.count(),
                "post_count": posts_qs.count(),
                "signal_count": signals_qs.count(),
                "enrichment_count": session.enrichment_results.count(),
            },
            "engagement": engagement,
            "platform_breakdown": agg_summary.get("platform_breakdown", {}),
            "platform_engagement": plat_eng,
            "daily_volume": daily_vol,
            "hourly_distribution": hourly,
            "top_hashtags": hashtags,
            "top_mentions": mentions,
            "top_authors": authors,
            "top_posts": top_posts,
            "signals": signal_list,
            "sentiment": agg_summary.get("sentiment"),
            "narratives": agg_summary.get("narratives"),
            "news_articles": news_articles,
            "news_sources": news_sources,
            "news_categories": news_categories,
            "enrichment": enrichment,
            "flow": flow,
        }

    # ------------------------------------------------------------------
    # SIGNAL ANALYSIS
    # ------------------------------------------------------------------

    @classmethod
    def _generate_signal_analysis(cls, config: dict) -> dict[str, Any]:
        signal_id = config.get("signal_id")
        if not signal_id:
            raise ValueError("signal_id is required for signal_analysis template")

        try:
            signal = Signal.objects.select_related(
                "listening_session", "created_by"
            ).get(id=signal_id)
        except Signal.DoesNotExist:
            raise ValueError(f"Signal {signal_id} not found")

        posts_qs = signal.social_posts.all()
        engagement = _aggregate_engagement(posts_qs)
        plat_eng = _platform_engagement(posts_qs)
        daily_vol = _daily_volume(posts_qs)
        hourly = _hourly_distribution(posts_qs)
        hashtags = _top_hashtags(posts_qs)
        mentions = _top_mentions(posts_qs)
        authors = _top_authors(posts_qs)

        # Serialize top posts
        top_posts = sorted(
            [_post_dict(p) for p in posts_qs.order_by("-published_at")[:200]],
            key=lambda x: x["engagement"]["total"],
            reverse=True,
        )[:20]

        # Signal-level sentiment
        sentiment_data = {
            "sentiment": signal.sentiment,
            "confidence": signal.sentiment_confidence,
            "breakdown": signal.sentiment_breakdown or {},
        }

        # Enrichment for this signal's posts
        enrichment = {"top_influencers": [], "total_profiles": 0}
        if signal.listening_session:
            from enrichment.models import EnrichmentResult
            profiles = EnrichmentResult.objects.filter(
                listening_session=signal.listening_session,
                enrichment_type="profile",
                social_post__signal=signal,
            ).order_by("-influence_score")[:5]
            enrichment["total_profiles"] = profiles.count()
            enrichment["top_influencers"] = [
                {
                    "username": e.target_identifier,
                    "platform": e.platform,
                    "followers": e.follower_count,
                    "verified": e.is_verified,
                    "influence_score": e.influence_score,
                }
                for e in profiles
            ]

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
                "metadata": signal.metadata or {},
            },
            "session": {
                "id": str(signal.listening_session.id) if signal.listening_session else None,
                "name": signal.listening_session.name if signal.listening_session else None,
            },
            "statistics": {
                "post_count": posts_qs.count(),
                "total_engagement": engagement["total"],
                "average_engagement": engagement["avg_per_post"],
            },
            "engagement": engagement,
            "sentiment": sentiment_data,
            "platform_engagement": plat_eng,
            "daily_volume": daily_vol,
            "hourly_distribution": hourly,
            "top_hashtags": hashtags,
            "top_mentions": mentions,
            "top_authors": authors,
            "top_posts": top_posts,
            "enrichment": enrichment,
        }

    # ------------------------------------------------------------------
    # SENTIMENT REPORT
    # ------------------------------------------------------------------

    @classmethod
    def _generate_sentiment_report(cls, config: dict) -> dict[str, Any]:
        from analysis.models import AnalysisResult
        from core.enums import AnalysisType

        session_id = config.get("session_id")
        if not session_id:
            raise ValueError("session_id is required for sentiment_report template")

        try:
            session = ListeningSession.objects.get(id=session_id)
        except ListeningSession.DoesNotExist:
            raise ValueError(f"Session {session_id} not found")

        signals_qs = Signal.objects.filter(
            listening_session=session,
        ).exclude(sentiment__isnull=True).exclude(sentiment="")
        posts_qs = SocialPost.objects.filter(listening_session=session)

        # Counts and percentages
        sentiment_counts = {
            "positive": signals_qs.filter(sentiment="positive").count(),
            "neutral": signals_qs.filter(sentiment="neutral").count(),
            "negative": signals_qs.filter(sentiment="negative").count(),
        }
        total = sum(sentiment_counts.values())
        percentages = {k: round((v / total * 100) if total > 0 else 0, 1) for k, v in sentiment_counts.items()}
        dominant = max(sentiment_counts, key=sentiment_counts.get) if total > 0 else None

        # AI analysis result (detailed)
        ai_result = session.analysis_results.filter(
            analysis_type=AnalysisType.SENTIMENT.value,
        ).first()
        ai_summary = ai_result.summary if ai_result else ""
        ai_confidence = ai_result.sentiment_confidence if ai_result else None
        ai_breakdown = ai_result.sentiment_breakdown if ai_result else {}

        # Per-signal sentiment detail
        signal_sentiments = []
        for sig in signals_qs.order_by("-relevance_score")[:20]:
            signal_sentiments.append({
                "keyword": sig.keyword,
                "sentiment": sig.sentiment,
                "confidence": sig.sentiment_confidence,
                "breakdown": sig.sentiment_breakdown or {},
                "relevance_score": sig.relevance_score,
                "post_count": sig.post_count,
            })

        # Engagement by sentiment
        engagement_by_sentiment: dict = {}
        for sentiment_val in ["positive", "negative", "neutral"]:
            sig_ids = signals_qs.filter(sentiment=sentiment_val).values_list("id", flat=True)
            sent_posts = posts_qs.filter(signal_id__in=sig_ids)
            eng = _aggregate_engagement(sent_posts)
            engagement_by_sentiment[sentiment_val] = eng

        # Sample posts per sentiment
        sample_posts = {}
        for sentiment_val in ["positive", "negative", "neutral"]:
            sent_signals = signals_qs.filter(sentiment=sentiment_val)
            samples = []
            for sig in sent_signals[:3]:
                sig_posts = list(sig.social_posts.all()[:10])
                sig_posts.sort(key=lambda p: p.total_engagement, reverse=True)
                for p in sig_posts[:3]:
                    samples.append({
                        "content": (p.content[:200] + "...") if p.content and len(p.content) > 200 else (p.content or ""),
                        "author": p.author_username,
                        "platform": p.platform,
                        "engagement": p.total_engagement,
                        "signal": sig.keyword,
                        "url": p.post_url,
                    })
            sample_posts[sentiment_val] = samples[:5]

        # Daily sentiment trend (from analysis results)
        daily_trend = []
        daily_results = (
            session.analysis_results
            .filter(analysis_type=AnalysisType.SENTIMENT.value)
            .annotate(date=TruncDate("created_at"))
            .values("date", "overall_sentiment")
            .annotate(count=Count("id"))
            .order_by("date")
        )
        trend_map: dict = {}
        for item in daily_results:
            if item["date"]:
                ds = item["date"].isoformat()
                if ds not in trend_map:
                    trend_map[ds] = {"date": ds, "positive": 0, "neutral": 0, "negative": 0}
                s = item["overall_sentiment"]
                if s in trend_map[ds]:
                    trend_map[ds][s] = item["count"]
        daily_trend = list(trend_map.values())

        return {
            "title": f"Sentiment Report: {session.name}",
            "session": {"id": str(session.id), "name": session.name},
            "summary": {
                "total_analyzed": total,
                "counts": sentiment_counts,
                "percentages": percentages,
                "ai_summary": ai_summary,
                "ai_confidence": ai_confidence,
                "ai_breakdown": ai_breakdown,
            },
            "dominant_sentiment": dominant,
            "signal_sentiments": signal_sentiments,
            "engagement_by_sentiment": engagement_by_sentiment,
            "daily_sentiment_trend": daily_trend,
            "sample_posts": sample_posts,
        }

    # ------------------------------------------------------------------
    # TREND REPORT
    # ------------------------------------------------------------------

    @classmethod
    def _generate_trend_report(cls, config: dict) -> dict[str, Any]:
        days = config.get("days", 7)
        limit = config.get("limit", 20)
        cutoff = timezone.now() - timedelta(days=days)

        # Trending signals
        trending = DashboardAggregator.get_trending_signals(days=days, limit=limit)

        # Sentiment trends
        sentiment_trends = DashboardAggregator.get_sentiment_trends(days=days)

        # Posts in period
        posts_qs = SocialPost.objects.filter(created_at__gte=cutoff)
        articles_qs = NewsArticle.objects.filter(created_at__gte=cutoff)

        # Engagement
        engagement = _aggregate_engagement(posts_qs)
        plat_eng = _platform_engagement(posts_qs)
        daily_vol = _daily_volume(posts_qs)
        hourly = _hourly_distribution(posts_qs)
        hashtags = _top_hashtags(posts_qs, limit=20)
        authors = _top_authors(posts_qs, limit=10)

        # News
        news_sources = _news_source_breakdown(articles_qs)
        news_categories = _news_category_breakdown(articles_qs)

        # Keyword trend (up/down/stable/new)
        kf = DashboardAggregator.get_keyword_frequency(days=days, limit=limit)

        return {
            "title": f"Trend Report — Last {days} Days",
            "period": {
                "days": days,
                "start_date": cutoff.date().isoformat(),
                "end_date": timezone.now().date().isoformat(),
            },
            "summary": {
                "total_signals": len(trending),
                "total_posts": posts_qs.count(),
                "total_articles": articles_qs.count(),
                "top_signal": trending[0] if trending else None,
            },
            "engagement": engagement,
            "trending_signals": trending,
            "keyword_trends": kf.get("keywords", []),
            "sentiment_trends": sentiment_trends,
            "platform_engagement": plat_eng,
            "daily_volume": daily_vol,
            "hourly_distribution": hourly,
            "top_hashtags": hashtags,
            "top_authors": authors,
            "news_sources": news_sources,
            "news_categories": news_categories,
        }

    # ------------------------------------------------------------------
    # Utility
    # ------------------------------------------------------------------

    @classmethod
    def get_available_templates(cls) -> list[dict[str, Any]]:
        templates = []
        for template_id, template_name in ReportTemplate.CHOICES:
            templates.append({
                "id": template_id,
                "name": template_name,
                "description": ReportTemplate.DESCRIPTIONS.get(template_id, ""),
                "required_params": ReportTemplate.REQUIRED_PARAMS.get(template_id, []),
            })
        return templates
