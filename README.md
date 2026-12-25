# PixVerse Agent Plugin

Your AI video and image studio

Create and edit videos and images with PixVerse. Explore visual ideas, refine your
references, and make product photos, character designs, brand visuals and video scripts
through conversation.

Use PixVerse with Grok Build (Cursor), Google Antigravity, Claude Code, Grok Bot, Pi,
OpenCode, Hermes Agent, and OpenClaw.
Describe what you want to make, provide references when needed, and let your assistant
guide the workflow from prompt to result.

- **PixVerse CLI** runs creative workflows when your assistant has a supported local
  terminal, with downloaded results in your workspace.
- **PixVerse MCP** connects your assistant to the remote PixVerse service when local
  execution is unavailable. Pro MV also uses this connection for music analysis
  on both desktop and mobile when those tools are available.

Install for your assistant: [ChatGPT and Codex](#chatgpt-and-codex) ·
[Grok Build (Cursor)](#grok-build-cursor) · [Google Antigravity](#google-antigravity) ·
[Claude Code](#claude-code) · [Grok Bot](#grok-bot) ·
[Pi](#pi) · [OpenCode](#opencode) · [Hermes Agent](#hermes-agent) · [OpenClaw](#openclaw).

## What You Can Create

**Pro MV** can analyze a song on its own or direct a music video for the whole
recording or a favorite passage. Share your taste and references, or leave the
direction open. The assistant can combine footage, animation, 3D and compositing
using the tools available in your session.

The plugin includes 45 Skills for creation, 3D modeling, production, editing, Mini Apps, Canvas and delivery. The basic creation workflows include:

| Skill | What it does |
| :--- | :--- |
| Image Generation | Create or edit images from prompts and references, including product photos, character references, and visual concepts. |
| Video Generation | Generate video clips from text or images, with supported reference, transition, and transformation modes. |
| Voice Generation | Create standalone narration, dialogue and sound effects. Use the Sound Effect Generator Mini App for a synchronized video soundtrack. |
| Music Generation | Create music from a prompt using the available models and options. |
| Templates and Effects | Browse PixVerse templates, check their required inputs, and generate images or videos. |
| Video Scripts | Write complete scripts, narration, and scene plans without generating media. |

For a story or script adaptation, Cinematic Prompt handles the complete video
prompt and follow-up edits to that segment. Short Drama keeps track of the cast,
dialogue and continuity across scenes or episodes. Full narrative prompt writing uses connected PixVerse MCP when available and may cost credits. Local edits stay in chat.

For website design, select PixVerse and describe the site you want. The Web Design Skill
builds in the PixVerse cloud sandbox and delivers one standalone HTML file with the generated assets embedded. It includes English copies of Hallmark, Frontend Design and Taste,
including their scripts, references and design assets. A host with Sites can also deploy the tested site for preview.

Available models, formats, and reference options depend on the operation and your account.
Ask for the finished deliverable, such as a captioned product ad, character sheet or translated video. The assistant selects the matching Skill.

## Get Started

You need a [PixVerse account](https://app.pixverse.ai) to generate media. Install the plugin
for your assistant, then sign in when prompted. Authentication uses OAuth; you do not need
to copy an API key or token. Writing a video script does not require an account or tools.

**For local CLI workflows:** Python 3.9 or later and a supported Node.js installation are
required. Ask your assistant to check PixVerse setup. PixVerse Runtime manages the CLI
installation and reports the required Node.js and PixVerse CLI versions.

**For MCP workflows:** connect PixVerse through your assistant and complete authorization.
MCP sign-in and local CLI sign-in are separate; authorize the connection your workflow uses.

## ChatGPT and Codex

Install [PixVerse ChatGPT Plugin](https://chatgpt.com/plugins/plugin_asdk_app_6adab2e460408191a82e46388be67a30)
for either ChatGPT or Codex, then connect your PixVerse account when prompted.

Use it for multi-scene production, Canvas projects, video editing, captions, and timed assembly.
For cloud finishing, the connected PixVerse MCP server must expose the sandbox lifecycle and delivery tools. On hosts without local execution, the Canvas Skill can inspect projects through `canvas_read` and batch related reads. Use one `canvas_apply` with `direct=true` for supported ordinary edits. Make reviewed changes through `canvas_prepare` and `canvas_apply` when the connected service provides them.

## Grok Build (Cursor)

We recommend [PixVerse on the Cursor Marketplace](https://cursor.com/marketplace/cursor/pixverse).
Add it from the listing, or enter `/add-plugin pixverse` in the editor. Sign in to PixVerse
when prompted to use its media tools through MCP.

## Google Antigravity

Read [Using PixVerse in Antigravity](docs/antigravity.md) for setup, creative workflows and support.

Clone the complete repository and install it with the Antigravity CLI:

```sh
git clone https://github.com/PixVerseAI/agent-plugin.git
agy plugin validate ./agent-plugin
agy plugin install ./agent-plugin
agy plugin list
```

Open a new session and ask PixVerse to check local setup. When using remote tools,
authorize the PixVerse MCP connection. See [Google's plugin guide](https://antigravity.google/docs/build-plugins).

## Claude Code

Add the repository and install the plugin from your terminal:

```sh
claude plugin marketplace add PixVerseAI/agent-plugin
claude plugin install pixverse@pixverse
```

If you already downloaded or cloned the repository, you can use `./agent-plugin` instead
of `PixVerseAI/agent-plugin` when adding the marketplace from its parent directory.

Start a new Claude Code session and ask PixVerse to check local setup. To connect
PixVerse MCP, open `/mcp` and sign in to PixVerse.

To update:

```sh
claude plugin marketplace update pixverse
claude plugin update pixverse@pixverse
```

<a id="grokbot"></a>

## Grok Bot

Open **Connect apps** in the sidebar and search for **PixVerse**. If it appears, add it
and authorize your PixVerse account. If the listing offers Skills, install the plugin with its Skills
and check that the Skills are enabled for your Bot. In chat, type `@` to attach PixVerse
and ask your Bot to check PixVerse setup.

If your catalog has no PixVerse entry and your workspace allows custom connectors, open
**Connect apps → Add a custom connector** on desktop. Choose **Remote HTTPS**, enter
`https://mcp.pixverse.ai/mcp`, and authorize PixVerse. This gives your Bot access to the
media tools. A PixVerse MCP connection alone does not install the Skills.
See the [Grok Bot connection guide](https://docs.grok.com/grok-bot/computer-and-apps#connect-an-app).

## Pi

Clone the complete repository where Pi runs, keeping `skills-shared/` and `scripts/` alongside the Skills:

```sh
git clone https://github.com/PixVerseAI/agent-plugin.git
```

Add the following to `~/.pi/agent/settings.json`, using your clone's absolute path and
preserving existing settings:

```jsonc
{ "skills": ["/absolute/path/to/agent-plugin/skills"] }
```

Restart Pi and ask it to check PixVerse setup. For a single session, use
`pi --skill /absolute/path/to/agent-plugin/skills`.

If local execution is structurally unavailable, add the following to `~/.pi/agent/mcp.json`
and sign in with `pi mcp login pixverse`:

```jsonc
{ "mcpServers": { "pixverse": { "type": "http", "url": "https://mcp.pixverse.ai/mcp" } } }
```

See [Pi Skills](https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/docs/skills.md)
and [Pi MCP](https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/docs/mcp.md).

## OpenCode

Clone the complete repository where OpenCode runs, keeping `skills-shared/` and `scripts/` alongside the Skills:

```sh
git clone https://github.com/PixVerseAI/agent-plugin.git
```

Add the following to `~/.config/opencode/opencode.json`, using your clone's absolute path
and preserving existing settings:

```jsonc
{ "skills": { "paths": ["/absolute/path/to/agent-plugin/skills"] } }
```

Restart OpenCode, verify discovery with `opencode debug skill`, and ask it to check PixVerse setup.
If local execution is structurally unavailable, add the following to the same config and
run `opencode mcp auth pixverse`:

```jsonc
{ "mcp": { "pixverse": { "type": "remote", "url": "https://mcp.pixverse.ai/mcp", "enabled": true } } }
```

See [OpenCode Skills](https://opencode.ai/docs/skills/) and
[OpenCode MCP](https://opencode.ai/docs/mcp-servers/).

## Hermes Agent

Clone the complete repository where Hermes runs, keeping `skills-shared/` and `scripts/` alongside the Skills:

```sh
git clone https://github.com/PixVerseAI/agent-plugin.git
```

Add the following to `~/.hermes/config.yaml`, using your clone's absolute path and
preserving existing settings:

```yaml
skills:
  external_dirs:
    - /absolute/path/to/agent-plugin/skills
```

Restart Hermes, check discovery with `hermes skills list`, and ask it to check PixVerse setup.
Give Hermes the repository path so it can read the shared files from the local filesystem;
`skill_view` only opens files inside a Skill directory.
If local execution is structurally unavailable, add the following to the same config and use
`hermes mcp login pixverse` to authorize:

```yaml
mcp_servers:
  pixverse:
    url: https://mcp.pixverse.ai/mcp
    auth: oauth
```

See [Hermes Skills](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/user-guide/features/skills.md)
and [Hermes MCP](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/user-guide/features/mcp.md).

## OpenClaw

Clone the complete repository where OpenClaw runs, keeping `skills-shared/` and `scripts/` alongside the Skills:

```sh
git clone https://github.com/PixVerseAI/agent-plugin.git
```

Add the following to `~/.openclaw/openclaw.json`, using your clone's absolute path and
preserving existing settings:

```jsonc
{ "skills": { "load": { "extraDirs": ["/absolute/path/to/agent-plugin/skills"] } } }
```

Restart OpenClaw, check discovery with `openclaw skills list`, and ask it to check PixVerse setup.
If local execution is structurally unavailable, add the following to the same config,
then authorize through **Settings → MCP** or
`openclaw mcp login pixverse` (follow OpenClaw's Gateway instructions for CLI login):

```jsonc
{ "mcp": { "servers": { "pixverse": { "url": "https://mcp.pixverse.ai/mcp", "transport": "streamable-http", "auth": "oauth" } } } }
```

See [OpenClaw Skills](https://docs.openclaw.ai/tools/skills) and
[OpenClaw MCP](https://docs.openclaw.ai/tools/mcp).

## Usage

Ask your assistant in natural language:

- "Create one studio product image of a matte blue ceramic mug."
- "Animate my reference image as one five-second clip with a slow camera move."
- "Generate speech saying: A warm cup. A better morning."
- "Create a gentle piano instrumental for a coffee shop, with no vocals."
- "Browse three effect templates and explain the inputs for the first. Do not generate yet."
- "Write a complete 30-second product video script. Do not generate media."

Your assistant checks the supported options, follows generation progress, and returns
previews, links, or downloaded files according to its available tools.

If a connection or preview is interrupted, ask it to check the existing generation.
A missing preview or expired download link does not require a new generation.
Authentication, credit, or generation errors pause the workflow so the issue can be resolved
without switching connections or automatically submitting another generation.

## Account and Credits

Media generation uses credits from your PixVerse account. Model and feature access depends
on your subscription; see [PixVerse Subscription Plans](https://app.pixverse.ai/subscribe).
Your assistant checks account access and credits before generation, and asks before switching
to a lower-quality alternative. Writing a script does not generate media or use generation credits.

## Other MCP Clients

Add the PixVerse MCP server to an MCP-compatible client and sign in with PixVerse:

```json
{
  "mcpServers": {
    "pixverse": {
      "type": "http",
      "url": "https://mcp.pixverse.ai/mcp"
    }
  }
}
```

The server provides PixVerse tools. Installing PixVerse Agent Plugin also adds the creative
Skills in this repository. Keep one active PixVerse MCP connection in each assistant
to avoid duplicate tools.

## Support

- [PixVerse Documentation](https://docs.pixverse.ai/PixVerse-Official-Guides-6e66b59c781746839f76ad84ef6ddf82)
- Email: support@pixverse.ai
- [Privacy Policy](https://pixverse.ai/en/privacy-policy)
- [Terms of Service](https://pixverse.ai/en/terms-of-service)

## License

Plugin files are available under the [MIT License](./LICENSE).
Use of the PixVerse service is governed by PixVerse's Terms of Service.
