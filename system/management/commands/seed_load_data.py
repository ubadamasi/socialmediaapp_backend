"""
Synthetic data at production-like volume, for performance and load tests (checklist C-05, D-03) on a test stack:
listening sessions with their flow executions, social posts, news articles, signals, analysis results and alerts.
Every record is marked synthetic (names, ids and handles start with "loadtest") and none is about a real person.

    python manage.py seed_load_data --yes [--sessions 100] [--posts-per-session 2000] [--owner analyst@example.org]
    python manage.py seed_load_data --delete --yes

Never run it against production: it adds data that dashboards and reports would count.
"""
import random
from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from alerts.models import Alert
from analysis.models import AnalysisResult
from flows.models import FlowExecution
from listening.models import ListeningSession, NewsArticle, SocialPost
from signals.models import Signal
from users.models import AdminUser

PREFIX = "loadtest"
TOPICS = ["fuel price", "naira exchange rate", "ASUU strike", "flooding", "electricity tariff", "insecurity",
          "food prices", "youth unemployment", "census", "broadband rollout", "health insurance", "elections"]
PHRASES = ["people are talking about {t} again today", "what do you think about {t}?", "{t} is affecting everyone",
           "news update on {t} this morning", "government statement on {t}", "my experience with {t} this week"]
SENTIMENTS = ["positive", "neutral", "negative"]
EMOTIONS = ["anger", "joy", "sadness", "surprise"]


class Command(BaseCommand):
    help = "Create (or --delete) synthetic data for load tests. Test stacks only."

    def add_arguments(self, parser):
        parser.add_argument("--sessions", type=int, default=100)
        parser.add_argument("--posts-per-session", type=int, default=2000)
        parser.add_argument("--articles-per-session", type=int, default=50)
        parser.add_argument("--owner", default="", help="Email of the user the sessions belong to")
        parser.add_argument("--delete", action="store_true", help="Remove the synthetic data instead")
        parser.add_argument("--yes", action="store_true", help="Confirm this is a test stack")

    def handle(self, *args, **opts):
        if not opts["yes"]:
            raise CommandError("test stacks only: add --yes to confirm")
        if opts["delete"]:
            return self.delete()
        owner = AdminUser.objects.filter(email=opts["owner"]).first() if opts["owner"] else None
        if opts["owner"] and owner is None:
            raise CommandError(f"no user {opts['owner']}")
        rng = random.Random(20261122)
        now = timezone.now()
        opts["run"] = now.strftime("%Y%m%d%H%M%S")   # in every id, so a second run adds to the first without clashes
        totals = {"sessions": 0, "posts": 0, "articles": 0, "signals": 0, "alerts": 0}
        for n in range(opts["sessions"]):
            with transaction.atomic():
                self.session(n, rng, now, owner, opts, totals)
            if (n + 1) % 10 == 0:
                self.stdout.write(f"  {n + 1} sessions, {totals['posts']} posts")
        self.stdout.write(self.style.SUCCESS("Created " + ", ".join(f"{v} {k}" for k, v in totals.items())))

    def session(self, n, rng, now, owner, opts, totals):
        started = now - timedelta(days=rng.uniform(0, 90))
        session = ListeningSession.objects.create(
            name=f"{PREFIX} session {n + 1}", flow_type=rng.choice(["autonomous", "directed"]), status="completed",
            started_at=started, completed_at=started + timedelta(minutes=rng.uniform(3, 20)), created_by=owner,
            config={"synthetic": True})
        FlowExecution.objects.create(
            flow_type=session.flow_type, listening_session=session, initiated_by=owner, status="completed",
            completed_steps=["news_ingestion", "signal_discovery", "social_listening", "sentiment_analysis",
                             "narrative_analysis"], total_steps=5, progress_percentage=100.0,
            started_at=session.started_at, completed_at=session.completed_at)
        topics = rng.sample(TOPICS, 3)
        signals = []
        for t in topics:
            label = rng.choice(SENTIMENTS)
            signals.append(Signal.objects.create(
                keyword=t, hashtag="#" + t.title().replace(" ", ""), source="ai_discovered", status="processed",
                relevance_score=rng.uniform(0.5, 1), sentiment=label, sentiment_confidence=rng.uniform(0.6, 0.95),
                sentiment_breakdown={s: rng.randint(0, 100) for s in SENTIMENTS},
                dominant_emotion=rng.choice(EMOTIONS), emotion_confidence=rng.uniform(0.3, 0.8),
                emotion_breakdown={e: round(rng.random(), 2) for e in EMOTIONS},
                post_count=opts["posts_per_session"] // 3, created_by=owner, listening_session=session,
                metadata={"synthetic": True}))
        posts = []
        for p in range(opts["posts_per_session"]):
            signal = signals[p % len(signals)]
            platform = "twitter" if rng.random() < 0.7 else "instagram"
            handle = f"{PREFIX}_user_{rng.randint(1, 20000)}"
            post_id = f"{PREFIX}-{opts['run']}-{n + 1}-{p + 1}"
            posts.append(SocialPost(
                post_id=post_id, platform=platform,
                content=rng.choice(PHRASES).format(t=signal.keyword) + f" {signal.hashtag}",
                author_id=handle, author_username=handle, author_display_name=f"Load Test {handle[-5:]}",
                published_at=session.started_at - timedelta(hours=rng.uniform(0, 72)),
                post_url=f"https://example.org/{PREFIX}/{post_id}",
                engagement={"likes": rng.randint(0, 5000), "retweets": rng.randint(0, 800),
                            "replies": rng.randint(0, 300), "comments": rng.randint(0, 300),
                            "shares": rng.randint(0, 200)},
                hashtags=[signal.hashtag], mentions=[], listening_session=session, signal=signal,
                raw_data={"synthetic": True}))
        SocialPost.objects.bulk_create(posts, batch_size=2000)
        NewsArticle.objects.bulk_create([
            NewsArticle(article_id=f"{PREFIX}-{opts['run']}-{n + 1}-{a + 1}", title=f"Synthetic report on {rng.choice(topics)}",
                        source_name="Load Test News", source_url=f"https://example.org/{PREFIX}/news/{n + 1}/{a + 1}",
                        published_at=session.started_at - timedelta(hours=rng.uniform(0, 48)),
                        listening_session=session)
            for a in range(opts["articles_per_session"])], batch_size=1000)
        breakdown = {s: rng.randint(0, opts["posts_per_session"]) for s in SENTIMENTS}
        AnalysisResult.objects.create(
            analysis_type="sentiment", overall_sentiment=max(breakdown, key=breakdown.get),
            sentiment_confidence=rng.uniform(0.6, 0.9), sentiment_breakdown=breakdown,
            dominant_emotion=rng.choice(EMOTIONS), emotion_confidence=rng.uniform(0.3, 0.8),
            emotion_breakdown={e: round(rng.random(), 2) for e in EMOTIONS}, listening_session=session,
            summary="Synthetic sentiment result for load testing.")
        AnalysisResult.objects.create(
            analysis_type="narrative", dominant_narratives=[f"Public concern about {t}" for t in topics],
            themes=[{"name": t, "prevalence": round(rng.random(), 2)} for t in topics],
            entities=[], listening_session=session, summary="Synthetic narrative result for load testing.")
        # One alert per signal, flag type and day at most (the alerts table's unique key)
        alerts = [Alert(signal=signal, listening_session=session, flag_type=flag_type, severity=rng.randint(10, 95),
                        bucket_date=session.started_at.date(), flag_count=rng.randint(1, 9),
                        status=rng.choice(["new", "acknowledged", "resolved"]))
                  for signal in signals
                  for flag_type in rng.sample(["hate_speech", "harassment", "incitement", "keyword_match"],
                                              rng.randint(0, 2))]
        Alert.objects.bulk_create(alerts)
        totals["sessions"] += 1
        totals["posts"] += len(posts)
        totals["articles"] += opts["articles_per_session"]
        totals["signals"] += len(signals)
        totals["alerts"] += len(alerts)

    def delete(self):
        sessions = ListeningSession.objects.filter(name__startswith=f"{PREFIX} session ")
        counts = {}
        for queryset in (Alert.objects.filter(listening_session__in=sessions),
                         Signal.objects.filter(listening_session__in=sessions), sessions):
            for model, count in queryset.delete()[1].items():
                counts[model] = counts.get(model, 0) + count
        self.stdout.write(self.style.SUCCESS("Deleted " + ", ".join(f"{v} {k}" for k, v in counts.items() if v)))
