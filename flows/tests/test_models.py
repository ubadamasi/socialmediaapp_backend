"""Tests for flow models."""

from django.test import TestCase
from django.utils import timezone

from flows.models import FlowExecution
from listening.models import ListeningSession
from users.models import AdminUser
from core.enums import FlowType, FlowStatus


class FlowExecutionModelTests(TestCase):
    """Tests for FlowExecution model."""

    def setUp(self):
        """Set up test data."""
        self.user = AdminUser.objects.create_user(
            email="test@example.com",
            password="testpass123",
        )
        self.session = ListeningSession.objects.create(
            name="Test Session",
            flow_type=FlowType.DIRECTED.value,
            status=FlowStatus.PENDING.value,
            created_by=self.user,
        )

    def test_create_flow_execution(self):
        """Test creating a flow execution."""
        flow = FlowExecution.objects.create(
            flow_type=FlowType.DIRECTED.value,
            listening_session=self.session,
            initiated_by=self.user,
            total_steps=4,
        )

        self.assertIsNotNone(flow.id)
        self.assertEqual(flow.status, FlowStatus.PENDING.value)
        self.assertEqual(flow.total_steps, 4)
        self.assertEqual(flow.progress_percentage, 0.0)

    def test_flow_execution_start(self):
        """Test starting a flow execution."""
        flow = FlowExecution.objects.create(
            flow_type=FlowType.DIRECTED.value,
            listening_session=self.session,
            initiated_by=self.user,
            total_steps=4,
        )

        flow.start()

        self.assertEqual(flow.status, FlowStatus.RUNNING.value)
        self.assertIsNotNone(flow.started_at)
        self.session.refresh_from_db()
        self.assertEqual(self.session.status, FlowStatus.RUNNING.value)

    def test_flow_execution_complete_step(self):
        """Test completing a step."""
        flow = FlowExecution.objects.create(
            flow_type=FlowType.DIRECTED.value,
            listening_session=self.session,
            initiated_by=self.user,
            total_steps=4,
        )

        flow.start()
        flow.complete_step("step_1")

        self.assertEqual(len(flow.completed_steps), 1)
        self.assertEqual(flow.completed_steps[0]["step"], "step_1")
        self.assertEqual(flow.progress_percentage, 25.0)

    def test_flow_execution_complete(self):
        """Test completing a flow execution."""
        flow = FlowExecution.objects.create(
            flow_type=FlowType.DIRECTED.value,
            listening_session=self.session,
            initiated_by=self.user,
            total_steps=2,
        )

        flow.start()
        flow.complete_step("step_1")
        flow.complete_step("step_2")
        flow.complete()

        self.assertEqual(flow.status, FlowStatus.COMPLETED.value)
        self.assertEqual(flow.progress_percentage, 100.0)
        self.assertIsNotNone(flow.completed_at)
        self.assertTrue(flow.is_terminal)
        self.assertFalse(flow.is_running)

    def test_flow_execution_fail(self):
        """Test failing a flow execution."""
        flow = FlowExecution.objects.create(
            flow_type=FlowType.DIRECTED.value,
            listening_session=self.session,
            initiated_by=self.user,
            total_steps=4,
        )

        flow.start()
        flow.fail("Something went wrong", "step_2")

        self.assertEqual(flow.status, FlowStatus.FAILED.value)
        self.assertEqual(flow.error_message, "Something went wrong")
        self.assertEqual(flow.error_step, "step_2")
        self.assertTrue(flow.is_terminal)

    def test_flow_execution_cancel(self):
        """Test cancelling a flow execution."""
        flow = FlowExecution.objects.create(
            flow_type=FlowType.DIRECTED.value,
            listening_session=self.session,
            initiated_by=self.user,
            total_steps=4,
        )

        flow.start()
        flow.cancel()

        self.assertEqual(flow.status, FlowStatus.CANCELLED.value)
        self.assertIsNotNone(flow.completed_at)
        self.assertTrue(flow.is_terminal)

    def test_flow_execution_duration(self):
        """Test duration calculation."""
        flow = FlowExecution.objects.create(
            flow_type=FlowType.DIRECTED.value,
            listening_session=self.session,
            initiated_by=self.user,
            total_steps=2,
        )

        # No duration before start
        self.assertIsNone(flow.duration_seconds)

        flow.start()
        flow.complete()

        # Duration after completion
        self.assertIsNotNone(flow.duration_seconds)
        self.assertGreaterEqual(flow.duration_seconds, 0)
