# Conflict Resolution & Redundancy Management

**Stage:** Resource Selection Engine

When multiple plugins, skills, MCP servers, or native tools overlap or
contradict each other, resolve conflicts deterministically **before** execution.

## 1. Precedence Hierarchy (Highest to Lowest)

1. **Explicit User Instructions & Global User Rules** (e.g., mandatory browser tool order or security constraints).
2. **Workspace / Project Rules & Skills** (`.agents/`, `AGENTS.md`, `GEMINI.md`).
3. **Official / Platform-Verified Plugin Skills & Docs** (maintained by the framework or vendor).
4. **User-Installed Global Skills & Third-Party Extensions**.
5. **Built-in General Skills & Fallback Heuristics**.

## 2. Redundancy Elimination

- Never activate two skills or MCP servers that perform the exact same step unless intentional redundancy is needed for **verification** (e.g., running unit tests and also inspecting the live UI in a browser).
- If native agent tools handle an operation reliably (e.g., reading local files or running `git` status), prefer native tools over redundant MCP wrappers unless the MCP adds needed isolation or semantics.
- When two resources are equally capable, select the **simpler, better-documented, and lower-friction** option.

## 3. Dependency & Instruction Conflicts

When two selected resources give conflicting guidance:

1. Identify the exact conflict (e.g., competing routers, incompatible package versions, or conflicting tool priorities).
2. Apply the higher-precedence rule from Section 1.
3. Prioritize official documentation and current project conventions (`package.json`, `pubspec.yaml`, `pyproject.toml`) over generic defaults.
4. If the conflict changes product behavior, architecture, or destructive permissions, ask the user to confirm rather than guessing.
