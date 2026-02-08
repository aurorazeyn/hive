"""Runtime configuration for Self-Teaching Learning Platform Agent."""

from dataclasses import dataclass, field


@dataclass
class RuntimeConfig:
    model: str = "claude-haiku-4-5-20251001"
    max_tokens: int = 2048
    storage_path: str = "~/.hive/storage"
    mock_mode: bool = False


@dataclass
class AgentMetadata:
    name: str = "learning_platform"
    version: str = "0.1.0"
    description: str = "Self-teaching and self-explanation learning platform"
    author: str = ""
    tags: list[str] = field(
        default_factory=lambda: ["learning", "self-explanation", "template"]
    )


default_config = RuntimeConfig()
metadata = AgentMetadata()
