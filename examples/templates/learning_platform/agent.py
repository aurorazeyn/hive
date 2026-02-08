"""Self-Teaching & Self-Explanation Learning Platform agent template."""

from pathlib import Path

from framework.graph import Constraint, EdgeCondition, EdgeSpec, Goal, SuccessCriterion
from framework.graph.edge import GraphSpec
from framework.graph.executor import GraphExecutor
from framework.llm.anthropic import AnthropicProvider
from framework.runtime.core import Runtime

from .config import RuntimeConfig, default_config
from .nodes import all_nodes


def update_progress(
    mastery_evaluation: dict,
    session_plan: dict | None = None,
    learning_plan: dict | None = None,
) -> dict:
    """Compute a lightweight progress report from mastery signals."""
    gaps = mastery_evaluation.get("gaps", [])
    confidence = mastery_evaluation.get("mastery_level", "unknown")
    key_concepts = []
    if session_plan:
        key_concepts = session_plan.get("key_concepts", [])

    completed = [] if gaps else key_concepts
    in_progress = key_concepts if gaps else []
    next_step = "Schedule remediation session" if gaps else "Advance to next session"

    return {
        "completed_concepts": completed,
        "in_progress": in_progress,
        "gaps": gaps,
        "next_step": next_step,
        "confidence": confidence,
        "current_stage": (
            learning_plan.get("stages", [{}])[0].get("stage", "") if learning_plan else ""
        ),
    }


# ---------------------------------------------------------------------------
# Goal
# ---------------------------------------------------------------------------
goal = Goal(
    id="learning-platform",
    name="Self-Teach & Self-Explain Learning Platform",
    description=(
        "Help learners define a topic, build a structured learning path, practice via "
        "self-explanation, and demonstrate mastery through retrieval and application tasks."
    ),
    success_criteria=[
        SuccessCriterion(
            id="goal-clarified",
            description="Learner goal is clarified into a specific target outcome",
            metric="output_contains",
            target="target_outcome",
        ),
        SuccessCriterion(
            id="plan-generated",
            description="A staged learning plan is generated with time estimates",
            metric="output_contains",
            target="learning_plan",
        ),
        SuccessCriterion(
            id="self-explanations-captured",
            description="Each concept includes a self-explanation prompt and response",
            metric="output_contains",
            target="self_explanations",
        ),
    ],
    constraints=[
        Constraint(
            id="no-new-topics-without-consent",
            description="Do not introduce new topics without learner consent",
            constraint_type="hard",
            category="safety",
        ),
        Constraint(
            id="self-explain-before-answer",
            description="Always ask for self-explanation before giving the final answer",
            constraint_type="hard",
            category="quality",
        ),
        Constraint(
            id="low-stakes-first",
            description="Prefer low-stakes checks before high-stakes assessments",
            constraint_type="soft",
            category="quality",
        ),
    ],
    input_schema={
        "learner_goal": {"type": "string"},
        "time_budget": {"type": "string"},
        "prior_knowledge": {"type": "string"},
        "preferred_style": {"type": "string"},
        "constraints": {"type": "array", "items": {"type": "string"}},
    },
    output_schema={
        "learning_plan": {"type": "object"},
        "session_outline": {"type": "array"},
        "self_explanations": {"type": "array"},
        "practice_tasks": {"type": "array"},
        "progress_report": {"type": "object"},
    },
)

# ---------------------------------------------------------------------------
# Edges
# ---------------------------------------------------------------------------
edges = [
    EdgeSpec(
        id="intake-to-plan",
        source="intake-and-diagnose",
        target="plan-curriculum",
        condition=EdgeCondition.ON_SUCCESS,
        description="After diagnosis, plan the curriculum",
    ),
    EdgeSpec(
        id="plan-to-prepare",
        source="plan-curriculum",
        target="prepare-session",
        condition=EdgeCondition.ON_SUCCESS,
        description="After planning, prepare the session",
    ),
    EdgeSpec(
        id="prepare-to-self-explain",
        source="prepare-session",
        target="run-self-explanation",
        condition=EdgeCondition.ON_SUCCESS,
        description="Prompt learner self-explanation",
    ),
    EdgeSpec(
        id="self-explain-to-practice",
        source="run-self-explanation",
        target="generate-practice",
        condition=EdgeCondition.ON_SUCCESS,
        description="Generate practice tasks after explanations",
    ),
    EdgeSpec(
        id="practice-to-evaluate",
        source="generate-practice",
        target="evaluate-mastery",
        condition=EdgeCondition.ON_SUCCESS,
        description="Evaluate mastery based on practice and explanations",
    ),
    EdgeSpec(
        id="evaluate-to-update",
        source="evaluate-mastery",
        target="update-progress",
        condition=EdgeCondition.ON_SUCCESS,
        description="Update progress state after evaluation",
    ),
    EdgeSpec(
        id="update-to-prepare",
        source="update-progress",
        target="prepare-session",
        condition=EdgeCondition.CONDITIONAL,
        condition_expr="needs_remediation == True",
        priority=10,
        description="Loop back for remediation when needed",
    ),
]

# ---------------------------------------------------------------------------
# Graph structure
# ---------------------------------------------------------------------------
entry_node = "intake-and-diagnose"
entry_points = {"start": "intake-and-diagnose"}
terminal_nodes = ["update-progress"]
pause_nodes = ["run-self-explanation"]
nodes = all_nodes


# ---------------------------------------------------------------------------
# Agent class
# ---------------------------------------------------------------------------
class LearningPlatformAgent:
    """Self-teaching and self-explanation learning platform agent."""

    def __init__(self, config: RuntimeConfig | None = None):
        self.config = config or default_config
        self.goal = goal
        self.nodes = nodes
        self.edges = edges
        self.entry_node = entry_node
        self.terminal_nodes = terminal_nodes
        self.executor = None

    def _build_graph(self) -> GraphSpec:
        return GraphSpec(
            id="learning-platform-graph",
            goal_id=self.goal.id,
            entry_node=self.entry_node,
            entry_points=entry_points,
            terminal_nodes=self.terminal_nodes,
            pause_nodes=pause_nodes,
            nodes=self.nodes,
            edges=self.edges,
            default_model=self.config.model,
            max_tokens=self.config.max_tokens,
            description="Self-teaching and self-explanation learning workflow",
        )

    def _create_executor(self) -> GraphExecutor:
        runtime = Runtime(storage_path=Path(self.config.storage_path).expanduser())
        llm = AnthropicProvider(model=self.config.model)
        self.executor = GraphExecutor(runtime=runtime, llm=llm)
        self.executor.register_function("update-progress", update_progress)
        return self.executor

    async def run(self, context: dict, mock_mode: bool = False) -> dict:
        graph = self._build_graph()
        executor = self._create_executor()
        result = await executor.execute(
            graph=graph,
            goal=self.goal,
            input_data=context,
        )
        return {
            "success": result.success,
            "output": result.output,
            "steps": result.steps_executed,
            "path": result.path,
        }


default_agent = LearningPlatformAgent()
