# Template: Self-Teaching & Self-Explanation Learning Platform

A learner-centered platform that turns a goal into a structured learning journey. The agent diagnoses prior knowledge, plans a curriculum, prompts learners to self-explain, generates practice, and iterates until mastery is demonstrated.

## Workflow

```
[intake-and-diagnose] → [plan-curriculum] → [prepare-session]
                                           → [run-self-explanation]
                                           → [generate-practice]
                                           → [evaluate-mastery]
                                           → [update-progress]
                                                    |
                                           needs_remediation == True
                                                    |
                                           [prepare-session]
```

## Nodes

| Node | Type | Description |
|------|------|-------------|
| `intake-and-diagnose` | `llm_generate` | Clarifies the learning goal and diagnoses gaps |
| `plan-curriculum` | `llm_generate` | Creates a staged plan and session outline |
| `prepare-session` | `llm_generate` | Prepares the next session with self-explanation prompts |
| `run-self-explanation` | `human_input` | Captures learner explanations and misconceptions |
| `generate-practice` | `llm_generate` | Builds retrieval, application, and reflection tasks |
| `evaluate-mastery` | `llm_generate` | Assesses mastery and flags remediation needs |
| `update-progress` | `function` | Updates progress state based on evaluation |

## Usage

```bash
# From the repo root
uv run python -m examples.templates.learning_platform

# With custom input
uv run python -m examples.templates.learning_platform --input '{
  "learner_goal": "Learn SQL for analytics",
  "time_budget": "4 weeks, 6 hours/week",
  "prior_knowledge": "Basic spreadsheet experience",
  "preferred_style": "hands-on",
  "constraints": ["No paid tools"]
}'
```

## Customization ideas

- Add a spaced-repetition tool to schedule review sessions
- Insert a project capstone node for applied learning
- Swap `human_input` for peer review or instructor feedback

## File structure

```
learning_platform/
├── __init__.py       # Package exports
├── __main__.py       # CLI entry point
├── agent.py          # Goal, edges, graph spec, LearningPlatformAgent class
├── config.py         # RuntimeConfig and AgentMetadata
├── nodes/
│   └── __init__.py   # NodeSpec definitions
└── README.md         # This file
```
