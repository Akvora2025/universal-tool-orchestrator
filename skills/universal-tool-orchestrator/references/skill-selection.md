# Skill Selection & Coordination

**Stage:** Resource Selection Engine & Execution Coordination

Agent skills encode domain procedures, mandatory guardrails, and verified tool
workflows. Treating a skill name as sufficient causes missed rules and broken
runs.

## Selection Protocol

1. **Identify candidates** from the platform's discovered skill inventory (descriptions and triggers).
2. **Read `SKILL.md` in full** before committing to a skill.
3. **Inspect supporting files** (`references/`, `scripts/`, `examples/`, `resources/`) only when relevant to the current step.
4. **Resolve skill dependencies**: If a `SKILL.md` references prerequisite skills, tools, or setup steps, discover and validate those dependencies before starting execution.
5. **Follow mandatory constraints**: Honor all `MUST`, `NEVER`, and `CAUTION` rules inside selected skills (unless overridden by higher-priority user/workspace safety rules).
6. **Avoid context bloat**: Do not load unrelated skills, and do not load every skill in a family when only one sub-workflow applies.

## Coordinating Complementary Skills

Assign each selected skill a clean, non-overlapping responsibility:

- **Web / Full-Stack**: Architecture/framework skill → database/auth skill → accessibility/performance debugging skill → deployment skill.
- **Flutter / Mobile**: Architecture/routing/serialization skill → UI layout/preview skill → widget/integration testing skill → static analysis (`dart analyze`).
- **Video Production**: Project scaffolding skill → composition/animation/caption skill → rendering skill → media transcoding (`ffmpeg`) only if format/asset conversion is needed.

Reassess skill choices whenever the project transitions to a new phase.
