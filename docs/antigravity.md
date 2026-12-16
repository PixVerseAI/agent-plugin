# Using PixVerse in Antigravity

Turn a product photo into a moving shot, write dialogue for a short film, or assemble clips with narration and timed captions. Describe the result in a conversation and attach the material you want PixVerse to work with.

[Get started](#install-and-connect) · [Try it](#try-it-in-a-conversation) · [CLI and MCP](#what-runs-in-each-environment) · [Skills](#choose-a-skill-by-what-you-want-to-make) · [Troubleshooting](#troubleshooting-and-support)


## Install and connect

1. **Install the supplied plugin.** If you received the PixVerse ZIP, extract it into a fresh folder. With the Antigravity CLI installed, run these commands from the directory containing that folder, replacing its name with yours.

   ```
   agy plugin validate ./pixverse-plugin
   agy plugin install ./pixverse-plugin
   agy plugin list
   ```

   If PixVerse is available in your Antigravity Marketplace, you can add it from **Customizations → Marketplace**.
2. **Open PixVerse.** Go to **Plugins → Installed → PixVerse**. The Skills tab lists the creative workflows. The MCP tab identifies the remote server at `https://mcp.pixverse.ai/mcp`.
3. **Connect an account for remote tools.** In **Accounts**, select **Sign in** and follow the PixVerse authorization flow. If Antigravity asks for a code, paste it into the app’s authorization field. A successful connection shows **Connected**. Keep authorization codes out of chat.
4. **Start a new conversation.** Ask for the result in your own words, choose a starter prompt, or invoke a Skill such as `/pixverse-video-script`. Scriptwriting works before sign-in. Media generation requires an eligible PixVerse account and may use credits.

## Try it in a conversation

### Write a script without generating media

> Write a 15-second coffee ad in three shots. Give me the action, camera direction, and voiceover for each shot. Stop after the script.

Expect editable text in the conversation. This example needs no media upload or generation credits.

### Check the signed-in MCP connection

> Use the PixVerse MCP account tool to check my available credits, then use capabilities to list the available video modes. Only run those two read-only checks.

Look for the PixVerse `account` and `capabilities` calls in the conversation. Expect an account result and the options currently available from the service. These calls submit no generation job.

### Turn a reference image into a clip

> Use my attached mug photo as the first frame. Keep the camera still while steam rises. I want one five-second clip. Show the supported settings and credit estimate before submitting.

Attach a photo you have permission to use. Review the settings and estimate, then confirm if you want the clip. PixVerse tracks the submitted request and returns the result when ready.

## What runs in each environment

### Desktop with a usable local terminal — managed PixVerse CLI

Ask “Check PixVerse local setup and tell me which account will be used.” Local workflows need Python 3.9 or later and Node.js 22.12 or later. The plugin manages the PixVerse CLI and checks readiness. Desktop editing may also need FFmpeg. This route supports local files, multi-shot assembly and delivery into your workspace. Canvas uses the managed CLI here. Cloud-only hosts can manage projects when the connected service exposes Canvas tools. MCP sign-in and local CLI readiness are checked separately.

### Session without a usable local executor — connected PixVerse MCP

Available server tools can generate images, video, voice and music; browse templates; and run supported Mini Apps. For existing footage, supported editing tools can trim and sequence clips, mix audio and burn captions when you supply the timestamps. More involved finishing requires a connected media sandbox that supports the selected workflow. Check the available tools before requesting a finished production.

### Remote Agents and mobile browsers

Availability follows the session you connect to. Remote Control uses the connected computer. Remote Agents run in Google’s cloud and require a supported plugin and account there. Desktop OAuth and read-only MCP calls have been verified for this release. End-to-end PixVerse sign-in from Remote Agents is pending verification. [Google’s Remote Agents guide](https://antigravity.google/docs/remote-agents/)

When the local CLI works, the plugin prefers it for production. A sign-in, credit or model-access error pauses the request on its current route. If a job is already running, ask for its status using the existing request ID.

## Choose a Skill by what you want to make

The plugin includes 44 Skills. Open **PixVerse → Skills** to see their commands. For example, `/pixverse-product-stills` turns reference photos into a coordinated set of product shots. Choose a workflow below, then check the environment guidance above for its execution requirements.

### Images and visual identity

Create Image, Product Stills, Character Sheet, Brand System, Listing Images and Cover Art help you explore a look, show a character from several angles or prepare a set of campaign images.

### Video, sound and scripts

Create Video, Create Voice, Create Music, Video Script, Template and Mini Apps cover individual clips, narration, soundtracks, scripts and supported effects. Ask to browse a template or inspect a Mini App’s required inputs before generating.

### Stories and entertainment

Pro MV uses the connected music analysis tools when available, including on desktop. Ask it to analyze a recording or make a music video for a passage or a whole song. Music Videos handles quick teasers and loops.

Cinematic Prompt writes narrative video prompts and revises existing scenes. Short Drama maintains cast and dialogue continuity across episodes. Explainer, Music Video and Game Trailer help plan shots around a topic, song or game concept.

### Products and demonstrations

Product Video, UGC Video, Unbox Video, How-To Video, Fashion Video and Ad Variants support demonstrations, creator-style ads and alternate campaign cuts.

### People and editorial formats

Talking Head, Presenter, Podcast Clip, Street Interview and Ranking Video help structure speaker-led pieces, interview excerpts and countdowns.

### Editing and adaptations

Video Editing, Captions, Motion Design, Video Remake, Video Restyle, Video Variants, Video Translate and Visual Recipes help assemble footage, add timed text or adapt existing material to another look, language or format.

### Planning, setup and delivery

Studio helps select a workflow. Setup checks the local environment. Canvas organizes references and connected shots in a project shared with the web editor. Delivery prepares the outputs available from the selected workflow.

## Troubleshooting and support

* **PixVerse is missing in chat.** Check that the plugin appears under Installed and is enabled. Open a new conversation after installation.
* **Remote tools ask for sign-in.** Open PixVerse → Accounts and check the connection. For local jobs, ask PixVerse to check the managed CLI account and dependencies.
* **A job stopped or a download failed.** Keep the request ID and ask PixVerse to check its status or retrieve the existing output. For help, include the operation, request ID and error message.

[Contact PixVerse support](mailto:support@pixverse.ai) · [Privacy policy](https://pixverse.ai/en/privacy-policy) · [Terms of service](https://pixverse.ai/en/terms-of-service)
