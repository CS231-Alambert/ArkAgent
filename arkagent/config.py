"""Server configuration"""

from dataclasses import dataclass, field
from pathlib import Path
import os


@dataclass
class ServerConfig:
    """ArkAgent MCP server configuration.

    All paths support environment variable overrides:
      - ARKAGENT_KB_PATH: knowledge base docs directory
      - ARKAGENT_INDEX_PATH: search index cache file
      - ARKAGENT_RULES_PATH: custom rules directory
    """

    # Knowledge base path (root with subdirectories: arkweb/, arkts/, arkui/, ui-design-kit/)
    kb_path: Path = Path(
        os.getenv("ARKAGENT_KB_PATH", "/root/.cc-switch/skills/harmonyos-arkts/docs")
    )

    # Index file path (generated at startup)
    index_path: Path = Path(
        os.getenv("ARKAGENT_INDEX_PATH", str(Path(__file__).resolve().parent.parent / "indexer" / "index.json"))
    )

    # Rules directory
    rules_path: Path = Path(
        os.getenv("ARKAGENT_RULES_PATH", "/root/.claude/rules/ecc/arkts")
    )

    # Default max results per search
    max_search_results: int = 5

    # Max tokens per tool response (approximate)
    max_response_tokens: int = 2000

    # Rebuild index if source files are newer than index
    auto_rebuild: bool = True


# Global config instance
config = ServerConfig()
