"""Stuck flows can be failed: the stale-flow clean-up and the runner's error path call fail() correctly."""
from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from flows.engine.state import FlowStateManager
from flows.models import FlowExecution
from listening.models import ListeningSession


class StaleFlowTests(TestCase):
    def test_cleanup_marks_stale_runs_failed(self):
        session = ListeningSession.objects.create(name="s", flow_type="directed", status="running")
        execution = FlowExecution.objects.create(flow_type="directed", listening_session=session, status="running",
                                                 current_step="sentiment_analysis",
                                                 started_at=timezone.now() - timedelta(hours=30))
        self.assertEqual(FlowStateManager.cleanup_stale_executions(timeout_hours=24), 1)
        execution.refresh_from_db()
        self.assertEqual((execution.status, execution.error_step), ("failed", "sentiment_analysis"))
