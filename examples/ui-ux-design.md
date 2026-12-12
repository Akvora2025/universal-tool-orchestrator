# Example: UI/UX Design (With Missing Plugin Setup)

**User Prompt:**  
*"Convert our Figma design into responsive web components and verify mobile layout."*

## Orchestration Flow (Demonstrating Case C Plugin Setup)

### 1. Discovery & Evaluation
- Query `search_marketplace` with `["figma", "design"]`.
- Suppose `antigravity-plugins-partners/plugin/figma` is **available in Marketplace, not installed** (Case C).
- Installed alternative reference plugin: `mobbin` (UI pattern search, if needed for supplementary inspiration—not a substitute for the user's Figma file).

### 2. User-Approved Setup Flow (Case C)
1. Explain **why** the Figma plugin is needed (direct inspection of Figma frames, tokens, and Code Connect mappings).
2. Display the Marketplace card on its own line:
   ```markdown
   <plugin-card catalog-id="antigravity-plugins-partners/plugin/figma"></plugin-card>
   ```
3. Wait for the user to approve and install from the card (never install silently or invent URLs).
4. Once installed, verify availability/auth (Case B if OAuth is still required), inspect the Figma MCP tool schemas, and resume converting the design without asking the user to repeat their request.
5. Verify responsive layout in a live browser (`chrome_devtools` / `playwright` / prioritized browser workflow) across desktop and mobile viewports.
