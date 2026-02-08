"""CLI entry point for Self-Teaching Learning Platform Agent."""

import asyncio
import json
import sys


def main():
    from .agent import LearningPlatformAgent
    from .config import default_config

    input_data = {
        "learner_goal": "Learn SQL for analytics reporting",
        "time_budget": "4 weeks, 6 hours/week",
        "prior_knowledge": "Comfortable with spreadsheets and basic statistics",
        "preferred_style": "hands-on",
        "constraints": ["No paid tools", "Prefer short practice sessions"],
    }

    if len(sys.argv) > 1 and sys.argv[1] == "--input":
        input_data = json.loads(sys.argv[2])

    agent = LearningPlatformAgent(config=default_config)
    result = asyncio.run(agent.run(input_data))

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
