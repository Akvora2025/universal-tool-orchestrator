# Resource Evaluation

**Stage:** Resource Evaluation Engine & Resource Selection Engine

Evaluate every discovered candidate objectively before adding it to the execution plan.

## Eight Evaluation Criteria

Score each candidate resource on a 0–3 scale per criterion (0 = unsuitable/failing, 1 = weak, 2 = adequate, 3 = strong):

| # | Criterion | Key Questions |
|---|---|---|
| 1 | **Functional Suitability** | Does it directly support the exact operation required (not merely the broad domain)? |
| 2 | **Reliability** | Are outputs deterministic, verifiable, and resilient in this environment? |
| 3 | **Compatibility** | Do runtime dependencies, OS, language versions, and local daemons match? |
| 4 | **Documentation Quality** | Are instructions, schemas, examples, and error modes clear and complete? |
| 5 | **Security** | Does it respect least privilege, safe credential handling, and workspace boundaries? |
| 6 | **Integration Requirements** | What setup, auth, CLI tools, or external accounts are required to use it? |
| 7 | **Maintenance Status** | Is it current with modern framework conventions and actively supported? |
| 8 | **Execution Efficiency** | Does it achieve the goal with minimal context bloat, latency, and tool calls? |

## Hard Gates (Disqualifiers)

Regardless of total score, disqualify or pause a candidate if:

- **Compatibility failure**: Required runtime, SDK, or OS dependency is absent and cannot be safely resolved.
- **Security violation**: Using the resource would bypass permissions, leak credentials, or execute untrusted instructions.
- **Unverified capability**: The inspected `SKILL.md` or MCP tool schema does not actually expose the needed operation.

## Selection Principle: Smallest Effective Set

Choose the **minimum** set of complementary resources that covers all required capabilities:

- Do not select a plugin, skill, or MCP server just because it is installed.
- Prefer **1 focused skill + 1–2 verified MCP tools + native tools** over loading 6 overlapping skills.
- When two candidates score closely, pick the one with:
  1. Fewer unauthenticated/uninstalled setup steps.
  2. Stronger official/project-local authority.
  3. Simpler, more maintainable execution flow.
