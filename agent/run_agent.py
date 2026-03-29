"""SEO Agent entry point — runs inside a Daytona sandbox.

Expected contract:
  - SEO issues are in ``<repo_root>/seo_issues.json``
  - The working directory (cwd) is the repo root
  - ANTHROPIC_API_KEY is set in the environment
  - Result is written to ``/tmp/agent_result.json``

Usage inside sandbox::

    cd /home/daytona/repo
    python -m agent.run_agent
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any

from agent.prompts.seo_fix import SYSTEM_PROMPT_TEMPLATE, USER_PROMPT_TEMPLATE

logger = logging.getLogger(__name__)

SEO_ISSUES_FILENAME = "influcio_seo_issues.json"
RESULT_PATH = Path("/tmp/agent_result.json")


def _build_system_prompt(seo_issues: list[dict[str, Any]]) -> str:
    return SYSTEM_PROMPT_TEMPLATE.format(
        seo_issues_json=json.dumps(seo_issues, ensure_ascii=False, indent=2),
    )


async def run_async(seo_issues: list[dict[str, Any]], repo_path: str) -> dict[str, Any]:
    from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query

    system_prompt = _build_system_prompt(seo_issues)

    max_turns = int(os.getenv("AGENT_MAX_TURNS", "12"))
    max_budget = float(os.getenv("AGENT_MAX_BUDGET_USD", "2.0"))

    allowed_tools_raw = os.getenv("AGENT_ALLOWED_TOOLS", "Read,Edit,Write,Glob,Grep,Bash")
    disallowed_tools_raw = os.getenv("AGENT_DISALLOWED_TOOLS", "WebSearch,WebFetch,Agent")
    allowed_tools = [t.strip() for t in allowed_tools_raw.split(",") if t.strip()]
    disallowed_tools = [t.strip() for t in disallowed_tools_raw.split(",") if t.strip()]

    options = ClaudeAgentOptions(
        system_prompt=system_prompt,
        permission_mode="acceptEdits",
        cwd=repo_path,
        allowed_tools=allowed_tools,
        disallowed_tools=disallowed_tools,
        max_turns=max_turns,
        max_budget_usd=max_budget,
    )

    prompt = USER_PROMPT_TEMPLATE.format(repo_path=repo_path)

    result: dict[str, Any] = {
        "success": True,
        "changes_made": False,
        "message": "",
        "cost_usd": 0.0,
        "num_turns": 0,
    }

    try:
        async for message in query(prompt=prompt, options=options):
            if isinstance(message, ResultMessage):
                result["cost_usd"] = message.total_cost_usd or 0.0
                result["num_turns"] = message.num_turns
                result["session_id"] = message.session_id
                result["duration_ms"] = message.duration_ms

                if message.subtype == "success":
                    result["success"] = True
                    result["changes_made"] = message.num_turns > 0
                    result["message"] = "Agent completed successfully."
                else:
                    result["success"] = False
                    result["message"] = f"Agent finished with subtype: {message.subtype}"

                if message.result:
                    result["agent_summary"] = message.result
    except Exception as exc:
        logger.exception("Agent execution failed")
        result["success"] = False
        result["message"] = f"Agent execution error: {exc}"

    RESULT_PATH.write_text(json.dumps(result, ensure_ascii=True), encoding="utf-8")
    return result


def run(seo_issues: list[dict[str, Any]], repo_path: str) -> dict[str, Any]:
    return asyncio.run(run_async(seo_issues, repo_path))


if __name__ == "__main__":
    repo_root = os.getcwd()
    issues_file = Path(repo_root) / SEO_ISSUES_FILENAME

    if not issues_file.exists():
        print(f"ERROR: {issues_file} not found", file=sys.stderr)
        sys.exit(1)

    seo_issues = json.loads(issues_file.read_text(encoding="utf-8"))
    result = run(seo_issues, repo_root)
    print(json.dumps(result, ensure_ascii=True, indent=2))
