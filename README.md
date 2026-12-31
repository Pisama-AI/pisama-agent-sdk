# pisama-agent-sdk

[![PyPI version](https://img.shields.io/pypi/v/pisama-agent-sdk.svg)](https://pypi.org/project/pisama-agent-sdk/)
[![Python versions](https://img.shields.io/pypi/pyversions/pisama-agent-sdk.svg)](https://pypi.org/project/pisama-agent-sdk/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![CI](https://github.com/Pisama-AI/pisama-agent-sdk/actions/workflows/ci.yml/badge.svg)](https://github.com/Pisama-AI/pisama-agent-sdk/actions/workflows/ci.yml)
[![Downloads](https://img.shields.io/pypi/dm/pisama-agent-sdk)](https://pypistats.org/packages/pisama-agent-sdk)

ATIF trace adapters and real-time failure detection hooks for agent runtimes,
including the
[Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk-python),
OpenHands, and Harbor-compatible evaluation flows.

Part of the [Pisama](https://pisama.ai) platform for single-agent, multi-agent, and sub-agent failure detection.

Requires Python 3.10 or newer. Python 3.10 through 3.13 are tested.

> **As of 0.4.0**, this package is a thin, permanent compatibility shim.
> The implementation now lives in `pisama.agents` (part of the
> [`pisama`](https://pypi.org/project/pisama/) base package, installed
> automatically as a dependency); every module here re-exports its
> `pisama.agents` equivalent under the original import path. Every API
> below works exactly as documented, unchanged, and this package stays
> fully supported for existing installs. New features and fixes land in
> `pisama.agents`, not here, so for new projects we recommend installing
> it directly: `pip install "pisama[agents]"` gets you the same module,
> one package instead of two.

## Install

```bash
pip install pisama-agent-sdk
```

New projects: install the extra directly instead, same module, one less
package to track.

```bash
pip install "pisama[agents]"
```

Then `from pisama.agents import ...` in place of `from pisama_agent_sdk
import ...`. Both stay in sync (this package re-exports `pisama.agents`
by reference); pick whichever import path suits your project. Everything
below uses the `pisama_agent_sdk` import path for existing users; swap in
`pisama.agents` if you installed the extra.

## Quick Start

### Passive Monitoring (hooks)

Register the hooks in your Claude Agent SDK options:

```python
from claude_agent_sdk import ClaudeAgentOptions, HookMatcher
from pisama_agent_sdk import pre_tool_use_hook, post_tool_use_hook

options = ClaudeAgentOptions(
    hooks={
        "PreToolUse": [HookMatcher(hooks=[pre_tool_use_hook])],
        "PostToolUse": [HookMatcher(hooks=[post_tool_use_hook])],
        "PostToolUseFailure": [HookMatcher(hooks=[post_tool_use_hook])],
    }
)
```

The SDK reports a tool that failed only to `PostToolUseFailure`. The hooks don't upload
the run and don't see how it ended: the SDK says that in its `ResultMessage`
(`error_max_turns`, for example).

Every tool call is now checked before it runs. A call that repeats the one before
it for the fifth time in a row is refused, and the model is told why. The agent
can carry on with another call. An agent that polls with the same command is
refused too. To only warn, call `configure_bridge(enable_blocking=False)`.

Before `pisama` 0.8.1 the hooks did not stop calls in the Claude Agent SDK.

### Active Self-Check

Let the agent verify its own output:

```python
import asyncio

from pisama_agent_sdk import check

result = asyncio.run(check(
    output="The server is healthy based on the metrics.",
    context={"query": "Is auth-service down?", "sources": ["CPU 20%"]},
))
if not result["passed"]:
    # result["issues"] describes what went wrong
    print(result["issues"])
```

### Custom Tool for Claude Agent SDK

Give the agent a tool it can call to self-check:

```python
from claude_agent_sdk import ClaudeAgentOptions, SdkMcpTool, create_sdk_mcp_server
from pisama_agent_sdk import create_check_tool

server = create_sdk_mcp_server("pisama", tools=[SdkMcpTool(**create_check_tool())])
options = ClaudeAgentOptions(
    mcp_servers={"pisama": server},
    allowed_tools=["mcp__pisama__pisama_check"],
)
```

### Interpreting synchronous healing results

`pisama_agent_sdk.heal.heal_now` forwards to `pisama.agents.heal.heal_now`.
When `applied=False` and `escalated=False`, remain observe-only. These flags
do not mean that a suggestion is absent: `fix` and a derived `prompt_patch`
may still be present for human inspection when calibration evidence is
unavailable. Their presence is not permission to apply a fix or evidence
that it was escalated for approval.

The current underlying Python parser preserves recognized fields including
`applied`, `escalated`, `message`, and `fix`, but does not expose unknown fields
such as `application_blocked_reason`. This compatibility is not certification
of autonomous safety if detector evidence is restored later.

## Configuration

```python
from pisama_agent_sdk import configure_bridge, BridgeConfig

configure_bridge(BridgeConfig(
    fail_open=True,           # Allow execution if detection errors (default: True)
    detection_timeout_ms=80,  # Max detection time per hook (default: 80)
))
```

## Tool Matchers

Control which tools get checked:

```python
import claude_agent_sdk
from pisama_agent_sdk import PreToolUseHook, HookMatcher

# Only check file and shell tools
matcher = HookMatcher(
    tool_name_pattern=r"^(Read|Write|Edit|Glob|Grep|Bash|bash|shell)$"
)
hook = PreToolUseHook(matcher=matcher)
options = claude_agent_sdk.ClaudeAgentOptions(
    hooks={"PreToolUse": [claude_agent_sdk.HookMatcher(hooks=[hook])]}
)
```

Built-in matchers: `ALL_TOOLS`, `FILE_TOOLS`, `SHELL_TOOLS`, `DANGEROUS_COMMANDS`, `AGENT_TOOLS`.

## How It Works

1. Your agent makes a tool call
2. `pre_tool_use_hook` converts the call into a Pisama `Span`
3. Registered detectors run against the span + recent session context
4. If a failure is detected (e.g., 5th consecutive `Read` of the same file), the hook refuses the call with `permissionDecision: "deny"`
5. The model reads the reason and can try something else

Detection runs entirely locally using `pisama-core` detectors. No network calls unless you configure a remote endpoint.

## Evaluator Mode

Use Pisama as an evaluator in multi-agent harnesses:

```python
from pisama_agent_sdk import PisamaEvaluator

evaluator = PisamaEvaluator(endpoint="https://your-pisama-instance/api/v1")
result = await evaluator.evaluate(trace_data)
print(result.passed, result.failures)
```

Requires `pip install pisama-agent-sdk[evaluator]`.

## License

MIT
