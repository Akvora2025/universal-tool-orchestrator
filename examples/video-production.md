# Example: Video Production

**User Prompt:**  
*"Create a professional promotional video with animated text and background audio."*

## Orchestration Flow

### 1. Discovery & Evaluation
- **Candidate skills discovered:**
  - `remotion-create` (project scaffolding)
  - `remotion-video-creation` (domain best practices)
  - `remotion-markup` / `kinetic-typography` (text and motion animation)
  - `remotion-render` (MP4 export)
  - `ffmpeg` (only if asset transcoding/audio mixing is required)
  - `music` / `text-to-speech` (audio asset generation if requested and API key is configured)
- **Skill deduplication:** Load `remotion-create`, `remotion-video-creation`, `kinetic-typography`, and `remotion-render` rather than loading every Remotion sub-skill (`remotion-captions`, `remotion-multimedia`) unless captions or Mediabunny are actually needed.

### 2. Pre-Execution Report (Example Output)

```markdown
## Task Analysis
- **Objective:** Create and render a promotional video with animated typography and audio.
- **Required capabilities:** Programmatic video composition, motion typography, audio preparation, video rendering.
- **Expected output:** Rendered MP4 promotional video verified by frame/duration inspection.

## Selected Resources
| Category | Resource | Responsibility |
|---|---|---|
| Skill | `remotion-create`, `remotion-video-creation` | Scaffold composition and follow Remotion standards |
| Skill | `kinetic-typography`, `remotion-render` | Motion text choreography and final MP4 export |
| Skill | `ffmpeg` | Media asset inspection and format conversion |

## Setup Requirements
- All required resources are available. No additional setup is required.
```

### 3. Verification
- Run the Remotion render workflow, check non-zero duration/file output, and inspect extracted frames or preview (`remotion-studio`) before declaring completion.
