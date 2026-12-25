---
name: pixverse-3d
description: "Use for explicit PixVerse 3D requests, text-to-model, white-background modeling references, four views and model previews. Use even without a PixVerse mention for detailed 3D scenes, characters, game assets, complex image-to-3D references, multiple custom subjects, small prop refinements, rigging, retargeting, retopology, texturing, component separation, exploded views, GLB import and mesh exports. For games, product animation, interactive sites or large environments, assess host and PixVerse 3D tools per asset when distinct models are needed. On hosts lacking execution or export, also evaluate simple props, large scenes and motion projects. Skip ordinary image or video requests by default."
---

# PixVerse 3D | From reference to usable model

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. Check actual host modeling, export and inspection capabilities first. Use connected MCP for PixVerse 3D operations even on desktop. No managed CLI setup is needed for these operations. Preserve explicit local-only work and existing projects.
For separate local media generation follow `../../skills-shared/cli-workflow.md`.
For direct MCP operations, read `../../skills-shared/mcp-workflow.md` and follow the MCP scope below.
Do not execute the local setup, queue, filesystem, QA or finishing instructions below on the direct MCP route.
Script-only work needs no login or tools.

### MCP Scope

Use the connected PixVerse MCP for supported 3D work. Read capabilities(mode=3d), verify the selected workspace and exact asset, quote each create_3d request and wait for approval. Recover via generation_status. Use render_media for interactive cards or a verified render of this exact version for a static preview. Deliver a verified original result link when available. Only explicit tool downloads require download_media. Before importing a GLB explain that anyone with its link can download it and wait for explicit consent. Use only declared GLB import routes. Separate image, video and cloud rendering operations require their own scope and approval.

List accessible workspaces or inspect the current selection. Switch only to the user's explicitly requested workspace using the freshly verified expected_current_workspace_id. This does not authorize spending or team administration.

## Recognize the intended deliverable

For an explicit Canvas target, hand off to [Canvas](../pixverse-canvas/SKILL.md) first. Keep the project and node workflow there. Never substitute an independent model for a requested project edit.

Decide what the user needs before selecting tools. Loading this skill initiates no uploads, quotes or generation. Answer planning requests with a plan. Honor explicit tool choices, local-only constraints, budgets and formats. Ask only when it changes the route, for example “Do you need an editable game model or just a video?”

- Engage for characters, detailed objects, complex static scenes, reference reconstruction, custom sets, local refinements and rigging. “Refine the pocket watch in the corner of the display case” qualifies. Judge detail and intended use independently of physical size.
- For games, showrooms, product films and animated scenes, look for separately built, editable, reusable or close-up assets. For pure repetition, camera work, particles, fluids or existing asset playback, use a capable host directly unless the user explicitly chose a plugin. Only skip plugin checks when the host can fulfill the request independently and no plugin was requested.

## Check delivery capability across platforms

This check overrides later defaults and examples. Reassess when the platform, permissions, input version or deliverable changes. Never assume a modeling environment for simple props, large scenes or effects. Do not rank models by brand, self-description or version.

1. **Identify the deliverable.** Distinguish editable projects, standalone meshes, rigged or animated assets, faithful renders and creative videos. Check only required stages. A working download link can deliver a standalone file but cannot establish game integration.
2. **Inspect available tools.** Check access to the requested input, execution, saving and export, inspection or playback, file delivery and target project editing independently. Writing code or drawing images cannot establish execution or export. Without local Blender, look for native modeling tools, remote execution and PixVerse interfaces. Map tool names to actual client capabilities. Never assume a terminal, UI cards, file pickers or fixed directories. Resolve unknowns with read-only discovery, then existing examples or a minimal free offline test if needed. Never spend credits on an automatic probe.
3. **Evaluate actual output.** At delivery size inspect reference fidelity, silhouette and key details. For games inspect triangle budget, sockets and joint deformation. For motion check playback, clipping and timing. Prefer existing evidence. For an uncertain complex batch, validate one representative item within the approved scope before scaling. Opening a file establishes readability only. Mark unseen output unverified. Do not treat uncertainty as failure or automatically regenerate.

| Actual environment | Action |
|---|---|
| Host can complete required steps at acceptable quality | Deliver directly. If only preview is missing, add a preview without rebuilding. |
| Host handles layout but falls short on detailed assets | Keep successful parts, use PixVerse for the missing assets, reintegrate and check. |
| Chat or code authoring only, with PixVerse 3D tool access | Prefer plugin-led creation and processing for supported tasks, even ordinary props. Return originals and available previews. Avoid a low-quality first attempt or asking users to run scripts. |
| Scene editing, simulation or rendering missing | Check remote execution and asset access, then confirm applicable costs. With create_3d alone offer supported standalone assets. Never promise a complete city or simulation. If individual assets cannot meet the goal, confirm reduced scope before spending. |
| No execution, read-only plugin or missing input channel | Reuse accessible registered assets and prior jobs. Name the specific gap and shortest recovery step. Continue independent work. Label any plans or scripts unexecuted. Never switch platforms, transmit files externally or substitute footage for a model without consent. |

For “build a shopping street with signs”, instance buildings and create distinctive signs separately when scene tools exist. With modeling tools alone ask “I can make individual storefronts and signs here, but can’t assemble the street. Would you like a reusable storefront first?” For footage alone, consider video generation and disclose that it provides no editable scene.

## Plan the modeling strategy

Apply the following defaults only where supported and adequate. Honor explicit tool choices and privacy constraints first.

| Task | Preferred allocation |
|---|---|
| Cities, terrain, rooms, repeated furnishings, dimensioned regular parts | Host procedural layout, instancing or parametric modeling. Reuse identical items. |
| Motion effects, camera, lighting, physics, game logic | Host orchestration. Render existing models directly for turntables. |
| Detailed characters, complex organic forms, ornate subjects or multiview reconstruction | Evaluate PixVerse modeling first. Preserve the mesh for surface-only edits and prefer texturing. Reuse adequate assets. |
| Biped rigging, preset motion, reduction or retexturing | Select the relevant plugin operation and preserve originals. Use Blender for separation and exploded views. |
| Host lacks reliable modeling or a specific part falls short | Prefer available PixVerse tools for that asset without forcing a failed trial. If neither route is available, explain the gap and continue independent work. |

## Assign assets and integrate results

1. Identify subjects, replaceable parts and background from the project, references and closest shot. Isolate distinct custom subjects for clean references while keeping style and scale consistent. Preserve assembly relationships for grouped deliverables. Avoid separate jobs for every ornament.
2. Track purpose, input version, reuse or creation, tool, dependencies and acceptance criteria per asset. Set shot, triangle budget, units, orientation, pivot, material and output format. Summarize the key division of work and reason in one sentence. Itemize costs separately under section 4.
3. Use read-only discovery for candidate tools. Quote and submit only selected plugin branches. Finish host-only work directly when sufficient. After any required sample review, parallelize remaining independent approved assets when supported. Wait for upstream rig and motion dependencies. A localized failure never authorizes rebuilding the scene or spending more.
4. Integrate in a project copy at the original placement and scale. Preserve cameras, lights, unrelated assets and animation. Inspect contacts, occlusion, style and intended shots. Check runtime budgets and motion for games. Deliver the integrated result when the project can be edited, integrated and checked. If only a standalone asset can be delivered, give import settings and disclose pending integration.

With scene tools available for a magic shop, let the host build the room, instance shelves and background bottles, and direct particles and cameras. Evaluate the shopkeeper and three distinct close-up potions individually. If only a bottle cap needs refinement, preserve the shop and bottle and edit the cap alone.

## Guide the next decision

- Match the user’s language. When a decision matters, state the visible result or issue in one sentence, then ask one short question about the most useful next step. Aim for an easy yes or no. If context is missing, ask only for the detail that matters most.
- Describe outcomes such as seeing the character walk or getting smoother playback on a phone. Keep tool names, IDs and parameters in the operation record. Expand on technical details when requested.
- Continue through already authorized steps. These examples are alternatives, never a sequence of mandatory questions. Respect prior answers. Offer at most one relevant follow-up at delivery and stop if the user wants only files or declines.
- Keep quotes, links, verification and necessary risks in separate concise details. Interest alone never authorizes spending. Before charging, name the action and cost from a valid quote. Itemize batches and show the total. Adapt examples to facts and replace X with the live price.

| Situation | Suggested wording |
|---|---|
| Busy background | The hair blends into the background. Want me to put it on white first? |
| Front view only | The back is hidden. Should I infer the other three views from this one? |
| Unclear use | Will you use this character mainly for close-ups or in a game? |
| Ready to rig | The character passed the check. Can I spend X credits to add a skeleton for animation? |
| Rig complete | The skeleton is ready. Want to see the character walk? |
| Failed check | The arms are fused to the torso. Could you share a full-body photo with the arms slightly apart? |

Give a specific diagnosis only when verified. Otherwise say “This version didn’t pass the rigging check. Want me to inspect the model?”

## Component separation and exploded views

Consider separation after design approval and before reduction or rigging. Start existing assets at their current stage. Distinguish independent edits, swappable parts and inspection. For inspection alone work on a preview copy and spread existing objects directly. For color changes prefer materials. Keep separation optional.

| Stage and intent | Guidance and handling |
|---|---|
| Game equipment | “Want the weapon and backpack saved separately so you can swap them in game?” Group by replaceable unit. Preserve grips, sockets, orientation and assembly coordinates. Check clothing weights and hidden surfaces. Keep the body intact. |
| Product demo or assembly guide | “Want to spread the casing and parts apart to see how they fit?” Follow assembly hierarchy, move small sets together and show only modeled internals. |
| Head or accessory refinement | “Want the head isolated for editing while keeping the neck seam aligned?” Isolate only the target. Record boundaries, UVs and seams. Disclose missing hidden surfaces before proposing reconstruction. |
| Existing rig or animation | “Want a separated preview on a copy? The original keeps its animation.” Use a posed snapshot for inspection. For animated parts preserve armature references, weights and shape keys and retest the original clips. |

Pick one relevant prompt and proceed directly when already requested. Use Blender when available for separation and exploded views. Prefer a readable local original. Confirm cloud costs under section 4. If the mesh or tools are unavailable, state the gap. Never invent plugin modes or substitute reference images.

1. **Identify parts.** Inspect hierarchy, connectivity, material slots and rig. Reuse objects first, then separate loose mesh islands and regroup fragments by function. Materials and bone weights are clues only. For ambiguous fused surfaces confirm proposed cuts on a marked preview before cutting. Avoid promising automatic segmentation, caps or reconstructed interiors.
2. **Preserve assembly.** Keep the source read-only. Record names, parents, world transforms, units and pivots. Use separate editing and display copies. For component delivery provide an assembled editable project, parts list and requested individual files. Include reassembly transforms for centered exports. Skip individual exports for preview-only requests.
3. **Explode.** Lock the core and front three-quarter camera. Translate groups along assembly axes or outward in layers without rotation or scaling. Adjust gaps for visibility and frame the full spread. Number key parts and match names and quantities. Default to matched assembled and exploded stills side by side. For motion use a roughly five-second loop from assembled to expanded, hold, then reset. Offer a slider and reset only when actually supported.
4. **Verify and deliver.** After reset compare positions, silhouettes, materials, seams and sockets per component. Check for missing or duplicate parts. Reopen exports to verify units, orientation, actual triangle counts and spatial positions. UV and normal boundaries may increase exported vertex records, so vertex count alone cannot establish damage. Keep preview offsets out of production assets and original clips. Mark animated parts unverified until playback passes.

## Match retopology advice to the project stage

When a model arrives, the goal changes or rigging is next, infer the intended use, current version and completed work. Actively assess retopology for games and skeletal animation. Inspect what is available before asking anything. Ask only when the answer changes the plan. If “smoother” is ambiguous, ask “Does playback stutter, or do the joints look odd when they bend?”

| Stage | Decision | Example when applicable |
|---|---|---|
| Concept or reference | Settle silhouette, proportions and pose. Apply known game budgets during initial modeling. Assess the mesh once the design is stable. | Will players see this character on a phone or a computer? |
| Game mesh approved, before rigging | Check platform, simultaneous character count and triangle budget. Recommend reduction if over budget or profiling implicates mesh load. Otherwise proceed to rig checks. | This character exceeds the game’s triangle budget. Want a lighter version to compare? |
| Running, dancing or large movements planned | Before rigging inspect edge flow and room for bending at shoulders, elbows, hips and knees. Recommend remeshing when joint layout is poor. Include this check for animated game characters. | Since the character will dance, want me to check how the shoulders and knees will bend? |
| Already rigged or animated | Play the existing clip first. For stutter inspect device performance, materials and mesh load. For joint collapse check bone placement, skin weights and edge flow. For choppy timing check keyframes and frame rate. Recommend remeshing only for mesh issues. | The shoulder caves in when the arm lifts. Want me to check how it follows the bones? |
| Still, orbit or reference-only video | Preserve detail and usually skip remeshing and rigging. Use the animation route for actual skeletal motion. | Want to see the model from all sides? |

**Choose the right output.** For reduction before in-plugin rigging use retopology to produce a triangle GLB. For further joint editing in Blender or similar software offer retopology_quad for quad FBX. For example, “The mesh is tangled at the elbow. Want to tidy it up before animating the arm?” Inspect quad results. Never feed FBX directly to rig_check. For a return to the plugin, confirm an external review and compatible GLB export are acceptable before reimport. Use section 4 conversions for format-only requests.

**Compare before switching.** Follow section 4 quotes and approvals. Keep the original and a separate candidate. Compare measured triangles, silhouette, face, fingers and texture seams. Test on the target device or inspect joint motion as appropriate. Avoid promising higher frame rates or natural deformation. Warn before modifying rigged meshes that binding and motion may need rework. Recheck changed meshes as new versions. Verify before reusing a rig or claiming motion survived.

### Check what this client can do

For plugin branches only, check live capabilities(mode="3d"), callable tools and the target version. Discovery describes service support. A quote validates pricing for specific inputs only. Record completion and file inspection separately. Mention only limitations relevant to the current request.

- **Existing GLB.** Page through studio_assets(asset_type=5,limit=10). Distinguish uploaded asset_source 0 from generated 1 and verify the exact version via studio_asset_detail. Use asset_sources only when filtering is supported. Reuse an authorized match, never the latest by default.
- **New file.** model_upload alone cannot guarantee a file picker. Skip open_3d_upload if absent and skip any import_asset, import_url or sandbox_upload route declaring only image, video and audio. Never disguise a GLB as other media. For local inspection alone use local Blender when available without requiring upload.

## Local or edited models

When the user has an existing GLB, preserve their edits. Check capabilities(mode="3d").model_upload and the selected workspace. Before any first import, explain that upload costs zero credits and anyone with the resulting link can download the model. Wait for explicit consent to that access for the specified files before transferring bytes, importing a URL or opening the picker. Bind consent to the connection, workspace ID and exact file revision (digest or immutable version), or to one new picker session for the agreed selection. Immediately before each transfer, verify the current workspace, file revision and any picker session against that approval. A filename or mutable URL alone is insufficient. If any binding changes, including a same-name replacement, a workspace switch or a reopened picker, stop and obtain fresh explicit consent before proceeding. If the binding cannot be verified, do not transfer. Checking an existing receipt needs no new upload consent. An attachment, processing request or credit approval alone does not grant this consent. If declined, keep the originals local and offer local processing when available. Accept self-contained GLB 2.0 with ordinary float positions up to max_bytes (150000000). For external textures or compression, request an embedded, uncompressed GLB export.

- Check the actual host tools first. Use each route only when it supports 3D. If discovery and tool declarations conflict, avoid guessing upload parameters. If the picker is missing, reuse a verified registered GLB or request a connection refresh or registered asset ID. For an authorized HTTPS GLB use import_url when supported. For a host attachment call import_asset with media_type="3d". For a file still on the user's device call open_3d_upload and wait for selection. For a file already in the sandbox use sandbox_upload(action="deliver", media_type="3d") with a stable client_request_id. Never send file bytes or local paths in chat.
- Recover by operation_id with import_status. On completion record asset.task_id and asset.asset_id. Use the asset ID for processing. Only for requested preview or delivery follow the same host, format and verified-link rules as generated models, using the task ID. If the card has already completed, use its IDs directly. Recover missing IDs from studio_assets with asset_type=5 and check asset_source=0, verifying the file before processing.
- For remeshing requests quote retopology for triangle reduction or retopology_quad for quad FBX. For rigging follow section 5. Apply the standard approval and recovery rules below. Keep the original and return the new version separately. Stop on an unavailable upload capability or failed import.

## New models

For new plugin models, use one sentence recommending how to prepare the input and which quality tier to use. Base the choice on the closest shot, camera movement, animation and target triangle budget. Use available context. Run only the requested branches. Usually choose either single-image or multiview modeling.

## 1. Choose detail for the final shot

Inspect silhouettes, openings and joints at delivery size, then zoom in to inspect surfaces. Extra triangles usually add little to a simple prop with a smooth outline in a medium or wide shot. For blurry graphics, check source resolution and textures first. For a misshapen backpack, add a rear view. For a fused mug handle, add a side view showing the gap. Raising the cap cannot reveal hidden structure.

| Use | Starting point | What to check |
|---|---|---|
| Blockout or proportion study | economy, 50k cap, with consent for a low-cost draft | Use geometry for shape alone |
| Furniture, props, everyday products, simple cartoon figures in medium shots | standard + pbr, 300k | Stop if contours and openings read clearly. For mobile, cap to budget and inspect thin supports and curves |
| Realistic people, complex limbs, fingers, layered clothing, open mechanical parts in close-up | high + pbr, 600k | Improve angle coverage first. Check joint topology and deformation for animation |
| Extreme close-ups of skin, fabric or product finishes | Consider ultra + pbr, 1M, when texture limits the shot | Both high and ultra use detailed geometry processing. Texture processing changes from detailed to extreme |

Refresh these manual presets against live capabilities. quality sets processing detail. Omit face_limit unless a triangle ceiling matters. Check face_limit_range (currently 20,000–1,000,000). Changing the cap alone leaves price and texture detail unchanged. Actual counts may be lower. Respect explicit settings, budget and hard limits. Explain conflicts. For a mobile hero capped at 80k triangles, for example, quote high with face_limit=80000, then measure the export and inspect joints. Choose texture for basic color maps and pbr for relighting.

## 2. Prepare a reliable master image

Preserve originals and track versions. Inspect with read_image. Reuse a clean white-background reference. For clutter, any nonwhite background or weak separation, hand off to pixverse-create-image for reference-guided cleanup. Let that Skill select the execution route and obtain approval. Resume modeling with the verified output in the same workspace. Preserve edge shading on white objects, transparent parts and negative space. Clarify the target if multiple subjects are ambiguous. For video, use read_video to select an unobstructed sharp frame, extract a native-resolution PNG and register it. For text alone use text_to_model, or establish a master first when character identity matters.

**Background cleanup prompt**

> Isolate the selected subject. Match the original proportions, colors, materials, markings and accessories. Use seamless pure white, even soft light, crisp edges and a small clear margin around the entire subject. Remove scenery, cast shadows and unrelated text. Preserve printed designs and logos on the subject. Leave hidden details unresolved.

**Anime and flat illustrations** benefit from an optional white-background 3D interpretation. Combine it with cleanup when practical. Retain flat shading if requested. Compare face shape, eye spacing, hair clumps, garment layers and asymmetric markings with the source before continuing. Correct drift. Request missing body or rear references first and label any authorized inference.

> Render the same character as a stylized 3D design. Preserve facial shape, expression, head-to-body ratio, palette and line character. Use gentle modeling light to reveal the bridge of the nose, jawline, hair volume and fabric folds. Avoid photorealism. Pure white background, eye-level frontal full-body view, relaxed A-pose, arms clear of torso, feet apart. Include every finger, both feet, hair tips and all accessories.

## 3. Keep four views consistent

Recommend four views for characters, orbit shots, complex backs and asymmetric objects. Reliable angles reduce depth and rear ambiguity. A generated back from a single front remains inferred. For simple fixed shots use image_to_model directly.

1. Reuse consistent supplied views. For missing coverage run image_to_multiview on the approved front master and inspect each entry in views. Use the following constraints for review and reference-guided repairs. Avoid sending unsupported controls to this mode.
2. Always anchor repairs to the same master and trusted angles. Change one direction at a time.

> Produce one standalone white-background image of the same subject from [choose one of front, subject’s left, back, subject’s right]. Orbit the vertical axis in 90° increments, eye-level, near orthographic. Lock pose, expression, focal length, lighting, framing, subject height, centerline and ground line. Keep accessories on their anatomical side. No mirroring, three-quarter angles, grids, labels or cropping.

3. Align crown, shoulders, waist and soles. Check nose direction, earrings, backpack straps, patterns and fingers. For objects check handles, openings and thickness. Repair only inconsistent views, then recheck the set. If drift or fusion persists, explain the risk and ask about using a trusted subset or a single image.
4. For multiview_to_model send four separate images with only type, id and view per entry. Use front, left, back, right. The minimum is two distinct directions including front. Split and inspect contact sheets first. Preserve returned types. Use upload for uploads and image for generated images.

**Facial close-ups** warrant an optional, separately quoted head model if eyelids, lip corners or expression get lost in the full body. Prefer a sharp original portrait. Include hair, ears and the neck junction. Match expression on white, add side and back views as needed and start with high. Deliver a separate head GLB. Integration requires matching scale, neck seam, materials and rig. A static expression provides no evidence of facial controls.

## 4. Execute through the plugin

Apply only to selected plugin operations. Use the PixVerse connection selected by the user. Check create_3d before creation. If missing, suggest refreshing the connection.

- Check account and workspace(action="current") for identity, balance and space. Read capabilities(mode="3d") for service status, tiers, limits and pricing version. Check tool availability. Stay on the selected connection and workspace. Never switch test, production or team contexts automatically. Query only while paused. For image references, use a callable import_asset with media_type="image" for host attachments or import_url for authorized links. Follow queued operations with import_status. For interactive selection use open_creation_workspace only when available and wait for a registered image ID. If only that picker is available, ask the user to select the image there. Opening it does not import an attachment. If neither route is available, request a registered image ID. Never use open_3d_upload for images. Verify current PNG/JPEG limits. The current limit is 20 MiB per image.
- For each create_3d operation set a fresh UUID as client_request_id, current expected_workspace_id, inputs and quote_only=true. Only the three modeling modes accept face_limit. Standalone texture accepts standard/high/ultra with either a prompt or a reference image. Omit quality, material and face_limit for other processing modes.
- Show input version, space, settings, credits, expiration and deliverable. Estimate dependent work until inputs exist. After explicit approval keep inputs and UUID unchanged, set quote_only=false and include the original quote_id and integer max_credits equal to the approved amount. Submit once. On expiry or changes check for an existing order before obtaining fresh approval for a new quote. Check capabilities, fees and approvals separately for image preparation, rendering and video.
- Once any required sample review is complete and supports_parallel_tasks=true, submit independent approved jobs in the same workspace without waiting for earlier results. If the host calls tools sequentially, submit all ready jobs before polling. Show itemized quotes and the total for batch approval. Bind each result to its own client_request_id, quote_id and max_credits. Keep a per-item record of inputs, approval, task ID, status and charge. Only submit dependent work after its required asset or report exists.
- Only when both the host and current GLB version support interactive cards, call render_media(type="3d",id=task_id) after submission. Poll generation_status(type="3d",id=task_id,wait_seconds=15) to terminal status. Recover each interrupted job by task ID or original UUID without resubmission. Never retry a whole batch. A missing asset in history does not prove a task was never submitted. Stop new submissions on an entitlement failure or uncertain payment. Continue tracking accepted tasks. Preserve numeric IDs as exact decimal strings. Pass asset.asset_id for processing and task IDs for status and downloads. Check lineage via studio_assets(asset_type=5) and studio_asset_detail.
- Text modeling takes a prompt of 1–1024 characters. Deliver individual uploaded views from image_to_multiview via source="uploaded", type="image" and each view id for preview or download.
- If shape is approved and only color or surface changes, reuse the GLB with texture. Pass asset_id and either a prompt or one reference image. Choose texture or pbr material. Keep the original and compare markings, seams, sides and back.
- Separate remeshing from conversion. Choose retopology for triangle reduction or retopology_quad for quad remeshing. For exports alone choose convert_fbx (FBX), convert_fbx_quad (quad FBX conversion) or convert_stl (STL). Keep the GLB for processing. Verify quad coverage, material and rig preservation before claiming them.

### Select processing and exports

- **Surface changes.** For a new finish or color match preserve the original GLB. For texture use either prompt or one registered reference in images. Select standard, high or ultra. Ask when needed, “Keep the shape and just change the finish?” Compare silhouette, materials and seams. Recheck the rig before further animation.
- **Editing.** Use convert_fbx for ordinary FBX, convert_fbx_quad for quad FBX conversion and retopology_quad for rebuilding edge flow. Reopen in a fresh scene and inspect mesh, face types, materials and available clips. File extensions cannot establish game readiness.
- **Printing.** Treat convert_stl as shape only. Check target dimensions, units, watertightness, normals and wall thickness. Mark print suitability unverified when unchecked.
- Indicative 3d-2 credits are 20/40/60 for texturing, 70 for triangle reduction, 80 for quad remeshing, 10 for FBX, 20 for quad FBX conversion and 10 for STL. Quote each requested operation under section 4. Avoid exporting every format by default.

## 5. Biped rigging and motion retargeting

For playable characters, game assets or motion demos, identify the final full-body GLB. Offer optional rigging for static characters. Skip to motion selection for a verified compatible rig. Stop at the rigged GLB for rig-only requests. A video preview can run independently.

1. **Prepare.** Prefer one upright biped in an A or T pose, hands and feet intact, with clear gaps between arms and torso and between legs. Avoid props obscuring joints. Apply the stage-specific retopology guidance and settle the final mesh before binding. This biped workflow makes no promise of standalone head, quadruped, facial or custom rigs.
2. **Check.** Apply section 4 quotes and approvals at each stage. Run create_3d(mode="rig_check") with the selected GLB asset_id. Return the report and read report.supported, riggable and rig_type. Proceed only with report.supported=true and no conflicting findings. Otherwise explain the result and recommend pose correction, separating fused limbs or replacing the mesh. Recheck every changed version.
3. **Bind.** Run rig on the exact GLB asset_id that passed, never the report ID. Keep the original and rigged GLB and record lineage. Stop dependent actions on failure.
4. **Animate.** Run retarget on the rigged asset_id with one animation per job. Read live animations first. Suggest walk for gait inspection. Branch approved actions from the same rig in parallel when supported. Never chain motion outputs. Avoid silently substituting unavailable actions or promising custom motion uploads or clip assembly.
5. **Inspect.** Return the original, report, rig and individual motion GLBs with links or results, charges and status. Where readable, check skins, joints, JOINTS_0 and WEIGHTS_0. Check animations tracks and duration on motion outputs. Play back to inspect foot sliding, elbow or knee flips, clothing intersections and limb stretching. Mark cover-only evidence unverified. Prefer rendering the selected motion GLB for video.

The 3d-2 pricing example lists 0 credits for checking, 50 for binding and 20 per action. Estimate 70 for an existing static model with one action or 20 for one action on a compatible rig. Use live itemized quotes. Omit quality, material and face_limit for all three modes.

| Group | Animation values |
|---|---|
| Basics | idle, walk, run, jump, turn |
| Traversal | dive, climb |
| Combat and reactions | slash, shoot, hurt, fall |

### Special characters and custom motion

Current automatic binding targets bipeds. retarget accepts only live animations values. Keep automatic quadruped rigs, facial rigs and custom motion uploads out of the biped flow unless explicitly supported. Determine whether the user needs editable assets or footage.

- For existing rigged animals or animated files inspect the skeleton, skin and clips in a Blender copy and render available motion. A static mesh needs its own compatible rig and weights.
- For expressions inspect shape keys, facial bones and associated tracks. Preview only actual controls or animation. A detailed head, static smile or generated clip does not supply a facial rig.
- For custom motion inspect the source clip, bone mapping, rest poses and scale. Cross-rig transfer requires separate adaptation and verification. If unclear ask “Do you need an editable animation file or just a video preview?”
- **Playback checks.** In Blender play each clip. Inspect planted feet for drift, bent elbows and knees for intersections, clothing for clipping and loops for jumps at the seam. Note timestamps. When only tracks are readable, say “Animation data found. Playback remains unchecked.”

## 6. Model previews and measurements

Deliver **one main preview → one compact stats line → view and download links → one relevant suggestion**. Honor file-only requests. Show the current output. Never substitute source art, synthesized footage or an earlier version for the actual model.

### Three basic views

On compatible clients open **Inspect 3D** on the completed GLB card. Use **Finish**, **Clay** or **Wire** without changing the source. **Before** switches to the authorized parent GLB when present. **After** returns to the current version. Both views are centered and normalized for visual comparison, not physical scale. Use **Rig** for available bones. For supported walking clips, **Follow** keeps the character centered. Turn it off to inspect actual travel. Keep downloads bound to the current task. Only report metrics actually available to you. A hidden card or an unsupported format needs the fallback below.

Prefer switches in one viewer. If switches are unavailable but renders exist, use one labeled comparison sheet. Offer only working options. Frame the entire subject at a front three-quarter angle on a neutral background with soft side lighting. Match camera, pose, scale and lighting across views.

| User label | Display | What to inspect |
|---|---|---|
| Finish · Materials | Default to original materials and maps. Label verified PBR as PBR, basic textures as textured. Open geometry-only assets in clay view. | Color, finish, reflections and texture seams |
| Clay · Shape | On a preview copy use matte light gray, disable textures, normal and bump maps, retain soft shading | Silhouette, proportions and modeled relief |
| Wireframe · Structure | Overlay visible dark edges on a light solid surface. Hide rear edges. Magnify joints or curved regions on dense meshes. | Density and edge flow. Label triangulated GLB as triangle mesh. It cannot establish source quad topology. |

### Choose the main visual by task

- For parts or assembly inspection lead with matched assembled and exploded views, part count and numbered list. Follow “Component separation and exploded views” and skip unrelated character demo prompts.

- For a first model lead with the finish and offer clay and wireframe when available. Add a face detail for characters or a key feature for products. Keep technical views optional for casual viewing.
- For retexturing show old and new finishes under matching light. For reduction or remeshing prioritize synchronized before/after wireframe and clay views. Show measured triangle counts and percentage reduction only for comparable counts with a positive baseline. Inspect the original quad FBX and distinguish quads from triangulated counts.
- For binding show the actual skeleton over the mesh with bone count and skin status. A check report alone warrants only a check result. For motion lead with a loop of the actual clip, its name and duration. A turntable cannot verify animation.

### Stats and delivery checks

- Lead with up to four fields, normally “format · measured triangles · material · file size”. Substitute task-specific values such as “clip · duration · bones · format”. List version, quality, triangle cap, charges and verified details such as vertices, materials, texture resolutions, rig and clips separately. Use the corresponding file or explicit result fields. Omit unknowns or mark unmeasured. Never infer zero, missing rigs or measured counts from presets.
- Reuse the section 4 render_media card once per task. If interaction is unavailable prefer an existing real MP4 render (a 6–8 second orbit for static assets), then GIF, multiple stills or a labeled cover. State cover-only limitations. If no preview exists, provide the original and disclose the gap. Follow section 4 for extra sandbox rendering costs. Never regenerate the asset or publish it externally just to provide a preview.
- Use download_media when available or a verified result link for plugin originals. Attach local outputs directly. Include available individual views. Where possible verify sha256, inspect sides, back and details, and play motion to check deformation. Report observations only when actually inspected. Mark remaining checks unverified.

## 7. Offer a motion demo

Skip this section for parts-only or assembly previews. After completing the requested character work and optimization, adapt this offer to the result and ask once unless the user has already decided.

> Your character is ready. Want a quick five-second PixVerse clip to see it move?

Separate faithful playback from creative generation. For motion review alone play the original or deliver a real render. Prefer local Blender when available. Confirm sandbox costs before cloud work. Only when the installed distribution includes an authorized cloud Blender workflow and its tools, follow [PixVerse Studio](../pixverse-studio/SKILL.md) for project handoff, pricing, approval, submission and recovery. Keep the checkpoint, plan and job IDs. Deliver the original render separately. Without that workflow or local execution, provide the original model and any existing verified renders, explain the playback limitation and stop.

For creative footage or a new setting, hand off to pixverse-create-video. That Skill selects the execution route, checks reference or transition support and obtains approval. Return its verified output to the project. Verify model support for reference video or the required frame count. Never use a GLB directly as a video reference.

Use these creative constraints with the video Skill after approval.

- **Test the model in video.** Download and inspect the GLB. Render in Blender. For animation export an MP4 at the original frame rate or first and last PNGs. For a static mesh orbit the camera to capture frames. Label generated body movement as video synthesis. Register sandbox output via sandbox_upload(action="deliver") or local images and videos through a compatible import_asset route. Check import_status if queued. Use registered media in reference or transition mode. Keep the original render for comparison.
- **Preview the concept.** If only images are available, use front and side images in reference mode. Disclose that this tests image references alone and leaves GLB use unverified. If video is unavailable, deliver the model and references and mark video untested.

Use a stable full-body shot, one action and a simple background. Check status and deliver a playable clip. Compare opening, middle and final frames for identity, wardrobe, hands, feet, motion and flicker. Report deviations. Generated footage cannot certify exact rig or motion fidelity.