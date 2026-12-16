---
name: pixverse-pro-mv
description: "Analyze an existing song for beats, sections, lyrics or vocals. Direct or revise a music video (MV) for the whole recording or any passage, including H3 Max singing lip sync, lyric videos, animation and mixed media. Simple loops and quick teasers can use PixVerse Music Videos."
---

# PixVerse Pro MV

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. For music analysis and its inputs, use connected PixVerse MCP (`analyze_music` and `music_analysis_status`) even on desktop. No local setup is needed for analysis. For separate media generation, select the corresponding creation Skill before choosing CLI or MCP. Keep Pro MV spending approvals in effect. For local generation follow `../../skills-shared/cli-workflow.md`.
For cloud finishing, follow `../../skills-shared/cloud-sandbox.md` when the sandbox tools are callable. Before paid generation or allocation, verify the live routes for required processing, QA, media and sidecar delivery. Reuse media and QA steps with confirmed cloud equivalents for required desktop helpers. Do not run desktop setup, managed CLI or local queues there.
For direct MCP operations, read `../../skills-shared/mcp-workflow.md` and follow the MCP scope below.
Do not execute the local setup, queue, filesystem, QA or finishing instructions below on the direct MCP route.
Script-only work needs no login or tools.

### MCP Scope

Analyze an authorized recording and retrieve its timing and available vocal stem following [Music analysis](./references/music-analysis.md). For intermediate PixVerse generation use the corresponding creation Skills. The sandbox can create original animation, render and composite as well as finish the film.

List accessible workspaces or inspect the current selection. Switch only to the user's explicitly requested workspace using the freshly verified expected_current_workspace_id. This does not authorize spending or team administration.

## Start with the recording

For an MV with a track, get [music analysis](./references/music-analysis.md) of the exact mix and passage first. Reuse a verified match or run the connected analysis tool. Read the result before deciding on a concept, generating visuals or cutting the film. Listen as well when the host supports audio. A filename, transcript or duration alone cannot tell you how the performance feels.

## Shape the film together

For an MV, use the analysis wait to learn what matters to the user. Build on what they already shared. Ask a few natural questions that could change the film. What feeling should linger? Is there a visual reference they love, or a look to avoid? Invite them to share an artist image if they want a particular singer. If lip sync matters, ask whether they imagine a few lines, a whole chorus or most of the film. Let them leave choices to you. Skip this conversation for analysis alone.

Once you have the music evidence, pitch a distinctive idea in a few sentences. Show how a specific moment in the song changes the picture, how their references shape it and what you would like to surprise them with. Invite edits and wait for the user to approve the direction before producing footage or rendering. Keep the pitch conversational. No shot list is required.

## Agree on spending

For a large production, offer a short representative test first, such as the trickiest sung phrase or a signature effect. If the user chooses a test, show it against the music and use the feedback.

Before opening or reopening a paid sandbox, verify the live session maximum and remaining budget. Explain the maximum charge including idle time and get separate approval for that session even under `skip`. This applies even to a probe, stem download, measurement or audio slice. A generation or render budget alone does not cover session fees. Reuse an approved active session within its cap.

Before every paid batch, including low-cost batches, paid samples and paid cloud renders, run a read-only preflight. Show the output count, durations, models and estimated credits from a current quote. Propose a credit cap and wait for explicit approval of the batch and spending limit, even under `skip`. This overrides automatic submission for Pro MV across CLI and MCP, including calls through other Skills. Keep existing confirmation preferences unchanged.

Approval of the direction or a sample alone never authorizes a paid batch. If pricing is uncertain, disclose that and propose a smaller step with a verifiable cap. Pause if you cannot bound the cost. Get fresh approval before changing the agreed scope or exceeding the limit.

After direction approval, proceed freely with local animation, compositing and 3D work within scope.

## Direction

Direct the film you would want to watch twice. Take the user's taste seriously, especially the detail they love in a reference or the thing they never want to see. Let those preferences shape the work. When they give you freedom, make a bold choice of your own.

Find what makes this recording different. Follow a breath, a shift in texture, an unexpected silence or anything else that changes how you see the song. Use measured timings for precision. Treat section labels as estimates and missing lyrics as unknown. Keep your interpretation distinct from what you could actually hear or measure.

Think across your entire toolkit. Generate footage, shoot virtually in a 3D world, write a renderer, animate by hand or with code, simulate materials, track a performance, composite many layers, or invent a technique the song calls for. You can build the entire film in code, use existing material alone, or combine tools within a single shot. Let the desired image determine how far you go. Spend the effort where it changes what the viewer feels. A few extraordinary seconds can make a quiet passage land.

For PixVerse generation, use [Create Images](../pixverse-create-image/SKILL.md) or [Create Videos](../pixverse-create-video/SKILL.md) and keep directing the film here. Unless the user specifies otherwise, pass the model and 1080p explicitly for each generated video shot.

- For visible lip sync, prefer MiniMax H3 Max (`minimax-h3-max`) in `reference` mode with the [isolated vocal slice](./references/h3-singing.md).
- For all other generated shots, use PixVerse V7 (`pixverse-v7`) in `video` or `reference` mode. A shot can play over singing without showing a mouth that needs to sync.

These choices override the general video defaults for Pro MV. Check live capabilities before submission. If a model or mode is unavailable, use another creative technique or confirm a model change with the user. Never fall back to Seedance automatically. Keep the original song and selected range continuous in the edit and discard generated clip audio unless the user wants it.

Choose your own process. Plan, prototype and revise in whatever form helps the work. Keep production notes private unless they help the user decide or are part of the requested delivery. Follow the installed rules for the tools you use, including permissions, spending and recovery.

If the user wants analysis or ideas, give them that. If they want a film, carry it through to a playable cut. Watch it with the music when possible. Where does it feel interchangeable with another video? Where would you replay it? Use that judgment to refine the piece within scope. Be honest about anything you could not verify. For a cloud cut use the [finished movie handoff](./references/music-analysis.md#deliver-a-cloud-cut).