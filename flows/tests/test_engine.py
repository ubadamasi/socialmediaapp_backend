"""Tests for flow engine."""

from django.test import TestCase

from flows.engine.base import FlowContext, FlowStep, BaseFlow
from flows.engine import AutonomousSentinelFlow, DirectedSentinelFlow
from core.enums import FlowType


class FlowContextTests(TestCase):
    """Tests for FlowContext."""

    def test_context_creation(self):
        """Test creating a flow context."""
        context = FlowContext(
            flow_execution_id="test-id",
            listening_session_id="session-id",
            user_id="user-id",
        )

        self.assertEqual(context.flow_execution_id, "test-id")
        self.assertEqual(context.listening_session_id, "session-id")
        self.assertEqual(len(context.news_articles), 0)
        self.assertEqual(len(context.errors), 0)

    def test_context_add_error(self):
        """Test adding errors to context."""
        context = FlowContext(
            flow_execution_id="test-id",
            listening_session_id="session-id",
        )

        context.add_error("test_step", "An error occurred", {"detail": "info"})

        self.assertEqual(len(context.errors), 1)
        self.assertEqual(context.errors[0]["step"], "test_step")
        self.assertEqual(context.errors[0]["message"], "An error occurred")

    def test_context_to_dict(self):
        """Test converting context to dictionary."""
        context = FlowContext(
            flow_execution_id="test-id",
            listening_session_id="session-id",
            user_id="user-id",
        )
        context.news_articles = [{"title": "Article 1"}]
        context.social_posts = [{"content": "Post 1"}, {"content": "Post 2"}]

        result = context.to_dict()

        self.assertEqual(result["flow_execution_id"], "test-id")
        self.assertEqual(result["news_articles_count"], 1)
        self.assertEqual(result["social_posts_count"], 2)


class FlowStepTests(TestCase):
    """Tests for FlowStep."""

    def test_step_creation(self):
        """Test creating a flow step."""
        def dummy_execute(ctx):
            return ctx

        step = FlowStep(
            name="test_step",
            description="A test step",
            execute=dummy_execute,
        )

        self.assertEqual(step.name, "test_step")
        self.assertEqual(step.description, "A test step")
        self.assertFalse(step.optional)
        self.assertEqual(len(step.depends_on), 0)

    def test_step_with_dependencies(self):
        """Test step with dependencies."""
        def dummy_execute(ctx):
            return ctx

        step = FlowStep(
            name="dependent_step",
            execute=dummy_execute,
            depends_on=["step_1", "step_2"],
        )

        self.assertEqual(len(step.depends_on), 2)
        self.assertIn("step_1", step.depends_on)


class AutonomousFlowTests(TestCase):
    """Tests for AutonomousSentinelFlow."""

    def test_flow_setup(self):
        """Test autonomous flow step setup."""
        flow = AutonomousSentinelFlow()

        self.assertEqual(flow.flow_name, "autonomous")
        self.assertEqual(flow.flow_type, FlowType.AUTONOMOUS)
        self.assertEqual(flow.step_count, 6)

    def test_flow_step_names(self):
        """Test step names in order."""
        flow = AutonomousSentinelFlow()

        expected_steps = [
            "news_ingestion",
            "signal_discovery",
            "social_listening",
            "sentiment_analysis",
            "narrative_analysis",
            "enrichment",
        ]

        self.assertEqual(flow.step_names, expected_steps)

    def test_flow_validate_context_missing_config(self):
        """Test validation with missing configuration."""
        flow = AutonomousSentinelFlow()

        context = FlowContext(
            flow_execution_id="test-id",
            listening_session_id="session-id",
            config={},  # Missing required config
        )

        errors = flow.validate_context(context)

        self.assertTrue(len(errors) > 0)
        self.assertIn("news_categories", str(errors))

    def test_flow_validate_context_valid(self):
        """Test validation with valid configuration."""
        flow = AutonomousSentinelFlow()

        context = FlowContext(
            flow_execution_id="test-id",
            listening_session_id="session-id",
            config={"news_categories": ["politics", "business"]},
        )

        errors = flow.validate_context(context)

        self.assertEqual(len(errors), 0)


class DirectedFlowTests(TestCase):
    """Tests for DirectedSentinelFlow."""

    def test_flow_setup(self):
        """Test directed flow step setup."""
        flow = DirectedSentinelFlow()

        self.assertEqual(flow.flow_name, "directed")
        self.assertEqual(flow.flow_type, FlowType.DIRECTED)
        self.assertEqual(flow.step_count, 4)

    def test_flow_step_names(self):
        """Test step names in order."""
        flow = DirectedSentinelFlow()

        expected_steps = [
            "social_listening",
            "sentiment_analysis",
            "narrative_analysis",
            "enrichment",
        ]

        self.assertEqual(flow.step_names, expected_steps)

    def test_flow_validate_context_missing_keywords(self):
        """Test validation with missing keywords."""
        flow = DirectedSentinelFlow()

        context = FlowContext(
            flow_execution_id="test-id",
            listening_session_id="session-id",
            config={},  # Missing required keywords
        )

        errors = flow.validate_context(context)

        self.assertTrue(len(errors) > 0)
        self.assertIn("keywords", str(errors))

    def test_flow_validate_context_with_hashtags(self):
        """Test validation with hashtags instead of keywords."""
        flow = DirectedSentinelFlow()

        context = FlowContext(
            flow_execution_id="test-id",
            listening_session_id="session-id",
            config={"hashtags": ["#NigeriaPolitics"]},
        )

        errors = flow.validate_context(context)

        self.assertEqual(len(errors), 0)
