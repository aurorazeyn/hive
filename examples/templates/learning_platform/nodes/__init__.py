"""Node definitions for Self-Teaching & Self-Explanation Learning Platform."""

from framework.graph import NodeSpec

# ---------------------------------------------------------------------------
# Node 1: Intake and diagnose
# ---------------------------------------------------------------------------
intake_and_diagnose_node = NodeSpec(
    id="intake-and-diagnose",
    name="Intake and Diagnose",
    description="Clarify the learning goal into a target outcome and diagnose gaps.",
    node_type="llm_generate",
    input_keys=["learner_goal", "prior_knowledge", "time_budget", "constraints"],
    output_keys=["diagnosis", "target_outcome"],
    system_prompt="""\
You are a learning designer. Clarify the learner's goal into a specific
outcome, diagnose prior knowledge, and identify gaps.

Learner goal: {learner_goal}
Prior knowledge: {prior_knowledge}
Time budget: {time_budget}
Constraints: {constraints}

Return JSON as raw text (no markdown):
{
  "target_outcome": "...",
  "diagnosis": {
    "current_level": "...",
    "strengths": ["..."],
    "gaps": ["..."],
    "confidence": "low/medium/high"
  }
}
""",
    tools=[],
    max_retries=2,
)

# ---------------------------------------------------------------------------
# Node 2: Plan curriculum
# ---------------------------------------------------------------------------
plan_curriculum_node = NodeSpec(
    id="plan-curriculum",
    name="Plan Curriculum",
    description="Create a staged learning plan and session outline.",
    node_type="llm_generate",
    input_keys=["target_outcome", "diagnosis", "time_budget", "preferred_style"],
    output_keys=["learning_plan", "session_outline"],
    system_prompt="""\
You are a curriculum planner. Build a staged plan that fits the time budget
and includes milestones with mastery criteria.

Target outcome: {target_outcome}
Diagnosis: {diagnosis}
Time budget: {time_budget}
Preferred style: {preferred_style}

Return JSON as raw text (no markdown):
{
  "learning_plan": {
    "stages": [
      {
        "stage": "Foundations",
        "goals": ["..."],
        "estimated_time": "...",
        "mastery_checks": ["..."]
      }
    ]
  },
  "session_outline": [
    {
      "session": 1,
      "focus": "...",
      "activities": ["..."],
      "estimated_time": "..."
    }
  ]
}
""",
    tools=[],
    max_retries=2,
)

# ---------------------------------------------------------------------------
# Node 3: Prepare session
# ---------------------------------------------------------------------------
prepare_session_node = NodeSpec(
    id="prepare-session",
    name="Prepare Session",
    description="Prepare the next learning session and self-explanation prompts.",
    node_type="llm_generate",
    input_keys=["session_outline", "progress_report"],
    output_keys=["session_plan"],
    system_prompt="""\
You are a tutor preparing the next learning session. Select the session focus,
identify the key concept, and plan prompts that require self-explanation.

Session outline: {session_outline}
Progress report: {progress_report}

Return JSON as raw text (no markdown):
{
  "session_plan": {
    "focus": "...",
    "key_concepts": ["..."],
    "self_explanation_prompts": ["..."],
    "resources": ["..."]
  }
}
""",
    tools=[],
    max_retries=2,
)

# ---------------------------------------------------------------------------
# Node 4: Run self-explanation (human input)
# ---------------------------------------------------------------------------
run_self_explanation_node = NodeSpec(
    id="run-self-explanation",
    name="Run Self-Explanation",
    description="Capture learner self-explanations and misconceptions.",
    node_type="human_input",
    input_keys=["session_plan"],
    output_keys=["self_explanations"],
    system_prompt="""\
Prompt the learner to explain the key concept in their own words.
Ask follow-up questions that surface misconceptions. Record their
responses verbatim.

Session plan: {session_plan}

Return JSON as raw text (no markdown):
{
  "self_explanations": [
    {
      "prompt": "...",
      "learner_response": "...",
      "misconceptions": ["..."]
    }
  ]
}
""",
    tools=[],
    max_retries=1,
)

# ---------------------------------------------------------------------------
# Node 5: Generate practice
# ---------------------------------------------------------------------------
generate_practice_node = NodeSpec(
    id="generate-practice",
    name="Generate Practice",
    description="Generate retrieval, application, and reflection tasks.",
    node_type="llm_generate",
    input_keys=["session_plan", "self_explanations", "preferred_style"],
    output_keys=["practice_tasks"],
    system_prompt="""\
You are a practice designer. Generate retrieval, application, and reflection
tasks based on the learner's explanations. Provide hints only after the learner
attempts an answer.

Session plan: {session_plan}
Self-explanations: {self_explanations}
Preferred style: {preferred_style}

Return JSON as raw text (no markdown):
{
  "practice_tasks": [
    {
      "type": "retrieval",
      "prompt": "...",
      "expected_elements": ["..."],
      "hint": "..."
    }
  ]
}
""",
    tools=[],
    max_retries=2,
)

# ---------------------------------------------------------------------------
# Node 6: Evaluate mastery
# ---------------------------------------------------------------------------
evaluate_mastery_node = NodeSpec(
    id="evaluate-mastery",
    name="Evaluate Mastery",
    description="Assess mastery based on self-explanations and practice attempts.",
    node_type="llm_generate",
    input_keys=["practice_tasks", "self_explanations"],
    output_keys=["mastery_evaluation", "needs_remediation"],
    system_prompt="""\
You are an evaluator. Determine whether the learner demonstrated mastery
based on their self-explanations and practice attempts.

Practice tasks: {practice_tasks}
Self-explanations: {self_explanations}

Return JSON as raw text (no markdown):
{
  "mastery_evaluation": {
    "strengths": ["..."],
    "gaps": ["..."],
    "mastery_level": "low/medium/high"
  },
  "needs_remediation": true
}
""",
    tools=[],
    max_retries=2,
)

# ---------------------------------------------------------------------------
# Node 7: Update progress
# ---------------------------------------------------------------------------
update_progress_node = NodeSpec(
    id="update-progress",
    name="Update Progress",
    description="Update progress state based on the mastery evaluation.",
    node_type="function",
    function="update_progress",
    input_keys=["mastery_evaluation", "session_plan", "learning_plan"],
    output_keys=["progress_report"],
)

# All nodes for easy import
all_nodes = [
    intake_and_diagnose_node,
    plan_curriculum_node,
    prepare_session_node,
    run_self_explanation_node,
    generate_practice_node,
    evaluate_mastery_node,
    update_progress_node,
]
