# Recipe: Self-Teaching & Self-Explanation Learning Platform

A learner-centered platform that turns a goal into a structured learning journey. The agent diagnoses prior knowledge, plans a curriculum, prompts learners to self-explain, generates practice, and iterates until mastery is demonstrated.

## Goal

```
Name:        Self-Teach & Self-Explain Learning Platform
Description: Help learners define a topic, build a structured learning path,
             practice via self-explanation, and demonstrate mastery through
             retrieval and application tasks.

Success criteria:
  - Learner goal is clarified into a specific target outcome
  - A staged learning plan is generated with time estimates
  - Each concept includes a self-explanation prompt and practice tasks
  - Mastery checks include retrieval, application, and reflection
  - Progress is tracked and gaps trigger remediation

Constraints:
  - (hard) Do not introduce new topics without learner consent
  - (hard) Always ask for self-explanation before giving the final answer
  - (soft) Prefer low-stakes checks before high-stakes assessments
```

## Input / Output

**Input:**
- `learner_goal` (str) — What the learner wants to achieve
- `time_budget` (str) — Available time (e.g., "4 weeks, 6 hours/week")
- `prior_knowledge` (str) — Learner background and experience
- `preferred_style` (str) — Learning preferences (e.g., "visual", "hands-on")
- `constraints` (list[str]) — Any constraints (tools, accessibility, etc.)

**Output:**
- `learning_plan` (dict) — Stages, milestones, estimated time
- `session_outline` (list[dict]) — Per-session focus and activities
- `self_explanations` (list[dict]) — Prompts and learner responses
- `practice_tasks` (list[dict]) — Retrieval, application, and reflection tasks
- `progress_report` (dict) — Mastery signals, gaps, and next steps

## Workflow

```
[intake_and_diagnose] → [plan_curriculum] → [prepare_session]
                                        → [run_self_explanation]
                                        → [generate_practice]
                                        → [evaluate_mastery]
                                        → [update_progress]
                                                 |
                                          needs_remediation == True
                                                 |
                                          [prepare_session]
```

## Nodes

### 1. intake_and_diagnose

| Field | Value |
|-------|-------|
| Type | `llm_generate` |
| Input keys | `learner_goal`, `prior_knowledge`, `time_budget`, `constraints` |
| Output keys | `diagnosis`, `target_outcome` |
| Tools | None |

**System prompt:**
```
You are a learning designer. Clarify the learner's goal into a specific
outcome, diagnose prior knowledge, and identify gaps.

Learner goal: {learner_goal}
Prior knowledge: {prior_knowledge}
Time budget: {time_budget}
Constraints: {constraints}

Return JSON:
{
  "target_outcome": "...",
  "diagnosis": {
    "current_level": "...",
    "strengths": ["..."],
    "gaps": ["..."],
    "confidence": "low/medium/high"
  }
}
```

### 2. plan_curriculum

| Field | Value |
|-------|-------|
| Type | `llm_generate` |
| Input keys | `target_outcome`, `diagnosis`, `time_budget`, `preferred_style` |
| Output keys | `learning_plan`, `session_outline` |
| Tools | None |

**System prompt:**
```
You are a curriculum planner. Build a staged plan that fits the time budget
and includes milestones with mastery criteria.

Target outcome: {target_outcome}
Diagnosis: {diagnosis}
Time budget: {time_budget}
Preferred style: {preferred_style}

Return JSON:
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
```

### 3. prepare_session

| Field | Value |
|-------|-------|
| Type | `llm_generate` |
| Input keys | `session_outline`, `progress_report` |
| Output keys | `session_plan` |
| Tools | None |

**System prompt:**
```
You are a tutor preparing the next learning session. Select the session focus,
identify the key concept, and plan prompts that require self-explanation.

Session outline: {session_outline}
Progress report: {progress_report}

Return JSON:
{
  "session_plan": {
    "focus": "...",
    "key_concepts": ["..."],
    "self_explanation_prompts": ["..."],
    "resources": ["..."]
  }
}
```

### 4. run_self_explanation

| Field | Value |
|-------|-------|
| Type | `human_input` |
| Input keys | `session_plan` |
| Output keys | `self_explanations` |
| Tools | None |

**System prompt:**
```
Prompt the learner to explain the key concept in their own words.
Ask follow-up questions that surface misconceptions. Record their
responses verbatim.

Session plan: {session_plan}

Return JSON:
{
  "self_explanations": [
    {
      "prompt": "...",
      "learner_response": "...",
      "misconceptions": ["..."]
    }
  ]
}
```

### 5. generate_practice

| Field | Value |
|-------|-------|
| Type | `llm_generate` |
| Input keys | `session_plan`, `self_explanations`, `preferred_style` |
| Output keys | `practice_tasks` |
| Tools | None |

**System prompt:**
```
You are a practice designer. Generate retrieval, application, and reflection
tasks based on the learner's explanations. Provide hints only after the learner
attempts an answer.

Session plan: {session_plan}
Self-explanations: {self_explanations}
Preferred style: {preferred_style}

Return JSON:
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
```

### 6. evaluate_mastery

| Field | Value |
|-------|-------|
| Type | `llm_generate` |
| Input keys | `practice_tasks`, `self_explanations` |
| Output keys | `mastery_evaluation`, `needs_remediation` |
| Tools | None |

**System prompt:**
```
You are an evaluator. Determine whether the learner demonstrated mastery
based on their self-explanations and practice attempts.

Practice tasks: {practice_tasks}
Self-explanations: {self_explanations}

Return JSON:
{
  "mastery_evaluation": {
    "strengths": ["..."],
    "gaps": ["..."],
    "mastery_level": "low/medium/high"
  },
  "needs_remediation": true
}
```

### 7. update_progress

| Field | Value |
|-------|-------|
| Type | `function` |
| Input keys | `mastery_evaluation`, `session_plan`, `learning_plan` |
| Output keys | `progress_report` |
| Tools | None |

**Pseudo-code:**
```
progress_report = {
  "completed_concepts": [],
  "in_progress": [],
  "gaps": mastery_evaluation.gaps,
  "next_step": "...",
  "confidence": mastery_evaluation.mastery_level
}
```

## Edges

| Source | Target | Condition | Priority |
|--------|--------|-----------|----------|
| intake_and_diagnose | plan_curriculum | `on_success` | 0 |
| plan_curriculum | prepare_session | `on_success` | 0 |
| prepare_session | run_self_explanation | `on_success` | 0 |
| run_self_explanation | generate_practice | `on_success` | 0 |
| generate_practice | evaluate_mastery | `on_success` | 0 |
| evaluate_mastery | update_progress | `on_success` | 0 |
| update_progress | prepare_session | `conditional: needs_remediation == True` | 10 |

## Tools

This recipe uses no external tools. Optional extensions:
- A spaced-repetition tool for scheduling review sessions
- A whiteboard or diagram tool for visual self-explanations
- A knowledge base connector to pull in vetted learning resources

## Variations

- **Peer mode**: Swap `human_input` with a peer-review workflow
- **Project mode**: Add a capstone builder node for applied learning
- **Coach mode**: Insert a human-in-the-loop node for instructor feedback
