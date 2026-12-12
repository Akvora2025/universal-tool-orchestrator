# MCP Server & Individual Tool Selection

**Stage:** Capability Discovery Engine & Resource Selection Engine

Never select an MCP server by name alone. An MCP server exposes discrete tools
with specific schemas, prerequisites, and side effects; selection must happen at
the **individual tool** level.

## Pre-Invocation Checklist

Before calling any MCP tool:

1. **Inspect tool schema**: Read the tool's JSON schema via the platform adapter to confirm exact tool name, parameter names, types, enums, and required fields.
2. **Read server instructions**: If the MCP server provides an `instructions.md` (or equivalent guidance), read it before the first call.
3. **Verify authentication & runtime prerequisites**:
   - Remote SaaS MCPs: Check plugin/OAuth status first; never work around sign-in prompts.
   - Local daemon MCPs (browsers, mobile devices, Dart/Flutter tooling, databases): Verify the target app, device, emulator, or service is active.
4. **Confirm minimal scope**: Select only the 1–3 tools required for the current step.
5. **Validate returned output**: Check for error payloads, empty results, or truncated outputs before using them downstream.

## Fallback Strategy

If an MCP tool fails or is unavailable:

1. Distinguish **missing auth** (trigger Case B in [Plugin Installation & Auth](./plugin-installation.md)) from **unsupported operation** or **server unreachable**.
2. Check if another configured MCP tool, installed skill, or native CLI accomplishes the same step cleanly.
3. Respect user-configured tool priority rules (for example, if user rules mandate a primary browser automation tool over a secondary MCP, follow the user's priority order).
4. Report unresolvable gaps honestly rather than guessing tool parameters or fabricating outputs.
