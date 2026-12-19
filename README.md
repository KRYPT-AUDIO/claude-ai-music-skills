# Claude AI Music Skills

The KRYPT-AUDIO fork of [bitwize-music-studio/claude-ai-music-skills](https://github.com/bitwize-music-studio/claude-ai-music-skills), used for the KRYPT hard dance project.

What it does: a Claude Code plugin that turns a conversation into a full album production pipeline. You describe what you want to make, and it handles concept development, lyrics, [Suno](https://suno.com) prompts (an AI music generation platform), audio mastering, and release prep — with quality gates and source verification at every stage.

> [!NOTE]
> Based on upstream release **0.108.0** of `bitwize-music`, renamed to **`krypt-music`**: commands are `/krypt-music:<skill>`, the MCP server is `krypt-music-mcp`, and config lives in `~/.krypt-music/`.

Questions? See the [FAQ](FAQ.md).

![Version](https://img.shields.io/github/v/release/KRYPT-AUDIO/claude-ai-music-skills?label=version&color=blue)

> [!TIP]
> Problems with this fork? [Open an issue here](https://github.com/KRYPT-AUDIO/claude-ai-music-skills/issues). Bugs that also happen in the original plugin are best reported [upstream](https://github.com/bitwize-music-studio/claude-ai-music-skills/issues), where active development happens on the `develop` branch.

---

## See It in Action

![Listening to two takes in iTerm2 panes beside Claude Code, with the track's lyrics below](docs/images/listen-iterm2.gif)

`/krypt-music:listen the-nub 02 --iterm2` opens both takes of a track as Suno players beside the session, with the track's lyrics underneath, so you can hear them side by side without leaving the terminal.

Upstream is developed day to day on macOS, so that's where the plugin gets the most real-world use. Every change is also tested on Linux and Windows in CI. The iTerm2 panes shown here need macOS. Everywhere else, the same command opens your takes in the browser.

## Example Workflow

```
You:    "Let's make an album about the 2016 Bangladesh Bank heist"
Claude: Creates album structure, runs 7-phase concept planning

You:    "Start the research"
Claude: Dispatches legal, financial, and security researchers in parallel
        Gathers DOJ filings, SWIFT documentation, malware analysis
        Cross-verifies sources, flags claims that need human review

You:    "Sources look good. Let's write track 1"
Claude: Drafts lyrics, checks prosody and rhyme schemes
        Scans for pronunciation risks, suggests phonetic fixes
        Builds the Suno style prompt and generation settings (model, Variety, Max Mode)

You:    "What would two takes cost?"
Claude: Checks the generation gates and quotes the Suno credit cost

You:    "Go ahead at that price"
Claude: Generates both takes and opens them in the browser

You:    "Keep the second take. Here are the stems"
Claude: Imports the supplied stems and polishes each one
        Masters to -14 LUFS for streaming
        Makes promo videos and drafts social media copy

You:    "All the masters are ready. Let's plan the release"
Claude: Reviews the release checklist and prepares the distributor metadata
```

Concept to released album, from the terminal. Connect Suno's own MCP server and generation happens there too — and you still listen to every take before it's approved.

> [!WARNING]
> [Suno's MCP server](https://suno.com/mcp) is available on every Suno plan, and songs made through it use your plan's credits. Visuals (album art, lyric videos, promo clips and music videos) need a paid Suno plan, and some AI apps only let you add a connector on one of their own paid plans. Without the server, the rest of the plugin works the same, and you paste the lyrics and style prompt into suno.com as before. Suno still adds tools and changes their arguments, so if one of the skills that use it (`generate`, `listen`, `check-take`, `edit-take`, `extend-take`, `sound-effects`, `suno-voice`, `lyric-video`, `music-video` and `import-audio --from-suno`) misbehaves after a Suno update, [open an issue](https://github.com/KRYPT-AUDIO/claude-ai-music-skills/issues).

---

## Install

```bash
/plugin marketplace add KRYPT-AUDIO/claude-ai-music-skills
/plugin install krypt-music@krypt-music
```

Then run `/krypt-music:setup` to detect your environment and install dependencies. Run `/krypt-music:configure` to set your artist name (e.g. KRYPT) and workspace paths.

Already installed the original `bitwize-music` plugin? Remove it, then move your config so it carries over:

```bash
/plugin uninstall bitwize-music@bitwize-music
/plugin marketplace remove bitwize-music
mv ~/.bitwize-music ~/.krypt-music   # then edit any bitwize-music paths inside config.yaml

/plugin marketplace add KRYPT-AUDIO/claude-ai-music-skills
/plugin install krypt-music@krypt-music
```

To work from a local clone instead, point the marketplace at its folder:

```bash
git clone https://github.com/KRYPT-AUDIO/claude-ai-music-skills.git
/plugin marketplace add ./claude-ai-music-skills
```

**Platform**: macOS, Linux, WSL2, and native Windows are all fully supported. The full test suite runs on windows-latest in CI (plus dedicated Windows legs for the MCP boot check and MuseScore PDF export) — the MCP server, state cache, non-audio workflow, and the ffmpeg audio pipeline all run natively there. Promo video works on Windows too, though it's verified by hand rather than continuously guarded (its tests mock ffmpeg). Sheet music works natively too: MuseScore PDF export is CI-verified on windows-latest, and AnthemScore transcription runs against a licensed install (its free trial exposes no CLI on any OS, so that caveat isn't Windows-specific). Python 3.11+ for the MCP server and audio tools. See the [compatibility matrix](reference/cross-platform/tool-compatibility-matrix.md) for the per-feature breakdown.

### OpenAI Codex (experimental)

Install the plugin from this fork on GitHub.

```bash
codex plugin marketplace add KRYPT-AUDIO/claude-ai-music-skills
codex plugin add krypt-music@krypt-music
```

For a local checkout, pass its absolute path to `codex plugin marketplace add`,
then run the same `codex plugin add` command.

In a new Codex session, run `$krypt-music:setup`, then
`$krypt-music:configure` to set your artist name and workspace paths.
Both skills are also in the skill picker. Setup uses the installed plugin's
requirements and the Python 3.11+ venv shared with Claude Code at
`~/.krypt-music/venv`.
See the [runtime guide](reference/runtime-compatibility.md) for setup paths
and MCP checks.

The lyrics starter opens `lyric-writer`. Suno preparation opens `suno-engineer`.
Both load the installed guides and your workspace instructions even with
hooks disabled. So do `lyric-reviewer`, `pre-generation-check`, `generate`,
`new-album`, `researcher`, `import-audio` and `mix-engineer`.

[#548](https://github.com/bitwize-music-studio/claude-ai-music-skills/issues/548)
tracks Codex support for the plugin upstream.

---

## Architecture

This is where the engineering lives. The plugin is a case study in how far you can push Claude Code's plugin system.

### Skill System (63 Skills)

Each skill is a self-contained markdown file with a YAML frontmatter that declares its model, description, and when it should activate. Skills range from simple clipboard operations to multi-step creative workflows. Claude routes to skills automatically based on context, or you invoke them directly with `/krypt-music:<name>`.

The lyric-writer knows prosody rules, rhyme scheme analysis, and Suno's pronunciation quirks. The mastering-engineer knows loudness targets per platform and genre-specific EQ curves. The researcher coordinates parallel sub-agents across 10 domain specializations.

In Codex, run `$krypt-music:session-start` when you open your music
workspace. Use `$krypt-music:resume my-album` to resume a named album, or
omit the name to use the saved session. Both skills read the installed
[plugin rules](reference/plugin-rules.md) and your workspace overrides.

To load the rules automatically, review the optional `SessionStart` hook
in `/hooks` or Settings → Hooks on desktop. Once you trust it, sessions
in or under your content, audio and documents folders get the full rules.
Elsewhere you get a link or a setup hint. The hook runs with `python3`
(`py -3` on Windows). You can still run `$krypt-music:session-start`
without trusting the hook.

See [docs/skills.md](docs/skills.md) for the full reference.

### Multi-Model Orchestration

Skills declare which Claude model they need. Creative work that directly impacts music quality runs on Opus. Coordination and reasoning tasks use Sonnet. Mechanical operations (imports, validation, clipboard) run on Haiku.

| Tier | `model:` | Skills | Rationale |
|------|----------|--------|-----------|
| Creative | `opus` | 7 | Lyrics, Suno prompts, album concepts, legal/verification research — output quality defines the music |
| Reasoning | `sonnet` | 41 | Research coordination, pronunciation analysis, most workflows |
| Mechanical | `haiku` | 15 | Imports, validation, clipboard, help — speed over creativity |

Skills declare the tier alias, not a pinned version, so each one tracks the current frontier model in its tier automatically — no per-skill edit when a new Claude generation ships.

This project pushes Claude Code hard — multi-agent research, real-time audio analysis, sub-agent orchestration across model tiers. It works best on the Max subscription. The standard Pro subscription will hit rate limits during multi-track sessions.

See [reference/model-strategy.md](reference/model-strategy.md) for per-skill rationale.

### MCP Server (80+ Tools)

A Python MCP server exposes 80+ tools for instant state queries, audio analysis, lyrics processing, and database operations. The server is the plugin's nervous system — skills call MCP tools instead of reading files directly, which keeps responses fast and state consistent.

Key tool categories:
- **State management** — album/track lookups, session context, cache rebuild
- **Lyrics analysis** — syllable counting, readability scoring, rhyme detection, section validation, cross-track repetition
- **Audio processing** — mastering, stem analysis, QC checks, promo video generation
- **Database** — tweet/promo content management via PostgreSQL

### Research System

For documentary and true-story albums, the research system coordinates parallel investigation across 10 domain-specific sub-agents. A lead researcher dispatches to specialists (legal, financial, security, government, journalism, etc.), each trained on where to find primary sources in their domain. A verification agent cross-checks all claims before human review.

The full pipeline: gather sources, verify citations, require human sign-off, then — and only then — allow lyrics generation. Every claim in the music traces back to a captured, verified source.

### Quality Gates

Nothing ships without passing gates:
- **Lyrics**: 13-point checklist (rhyme, prosody, pronunciation, POV consistency, factual accuracy)
- **Pre-generation**: Sources verified, explicit flags set, style prompt complete, artist names cleared
- **Audio**: 7-point QC (loudness, clipping, silence, phase, stereo width, frequency balance, dynamic range)
- **Structure**: Album directory validation, file location checks, content integrity

### Genre Coverage

387 genre and subgenre directories with production guides, mastering presets, artist deep-dives, and Suno-specific tips. From afrobeats to vaporwave, each genre includes subgenre breakdowns, lyric conventions, and reference artists.

### CI/CD

7 GitHub Actions workflows: tests (~6,000 across ubuntu/macOS/Windows, plus lint, security scanning with bandit + pip-audit, and static validation), real-service integration (Postgres, SeaweedFS/S3, MuseScore), nightly deep tests, CodeQL code scanning, auto-release from changelog, PR target enforcement, and version sync. Dependabot watches pip and Actions versions weekly.

Coverage is measured on all three OSes and gated on the **combined** total, not one platform's view. That matters because every `sys.platform == "win32"` branch is unreachable on Linux — measuring only there made the platform-specific code invisible to the gate, which is exactly where this project's real bugs have lived. The merge is asserted rather than assumed: a mis-specified path mapping makes `coverage combine` report the Linux-only number while looking like success, so the job fails unless a known win32-only line is genuinely covered.

---

## Project Structure

```
skills/              63 skill definitions (markdown + YAML frontmatter)
servers/             MCP server (Python, 80+ tools)
tools/               Audio mastering, promo videos, sheet music, cloud uploads
reference/           57 docs — Suno guides, mastering workflows, genre references
genres/              387 genre and subgenre directories
templates/           Album, track, artist, research templates
tests/               ~6,000 tests (unit, integration, plugin, e2e)
config/              Example config and setup docs
```

---

## Detailed Documentation

| Topic | Location |
|-------|----------|
| All 63 skills | [docs/skills.md](docs/skills.md) |
| Configuration | [docs/configuration.md](docs/configuration.md) |
| Troubleshooting | [docs/troubleshooting.md](docs/troubleshooting.md) |
| Changelog | [CHANGELOG.md](CHANGELOG.md) |
| Contributing | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Model strategy | [reference/model-strategy.md](reference/model-strategy.md) |
| Skill decision tree | [reference/SKILL_INDEX.md](reference/SKILL_INDEX.md) |
| Suno best practices | [reference/suno/best-practices.md](reference/suno/best-practices.md) |
| Suno model catalog | [reference/suno/models.md](reference/suno/models.md) |
| The story behind the original plugin | [bitwizemusic.com/behind-the-music](https://www.bitwizemusic.com/behind-the-music/) |

---

## Credits

Built by [bitwize-music](https://github.com/bitwize-music) and the upstream contributors below. This fork just packages it for KRYPT-AUDIO — all the engineering is theirs.


<a href="https://github.com/bitwize-music"><img src="https://images.weserv.nl/?url=github.com/bitwize-music.png&h=60&w=60&fit=cover&mask=circle" width="60" height="60" alt="@bitwize-music"></a>
<a href="https://github.com/markus-michalski"><img src="https://images.weserv.nl/?url=github.com/markus-michalski.png&h=60&w=60&fit=cover&mask=circle" width="60" height="60" alt="@markus-michalski"></a>
<a href="https://github.com/zeel2104"><img src="https://images.weserv.nl/?url=github.com/zeel2104.png&h=60&w=60&fit=cover&mask=circle" width="60" height="60" alt="@zeel2104"></a>
<a href="https://github.com/alijahak"><img src="https://images.weserv.nl/?url=github.com/alijahak.png&h=60&w=60&fit=cover&mask=circle" width="60" height="60" alt="@alijahak"></a>
<a href="https://github.com/DaveMatNat"><img src="https://images.weserv.nl/?url=github.com/DaveMatNat.png&h=60&w=60&fit=cover&mask=circle" width="60" height="60" alt="@DaveMatNat"></a>
<a href="https://github.com/thejesh23"><img src="https://images.weserv.nl/?url=github.com/thejesh23.png&h=60&w=60&fit=cover&mask=circle" width="60" height="60" alt="@thejesh23"></a>
<a href="https://github.com/tgh612"><img src="https://images.weserv.nl/?url=github.com/tgh612.png&h=60&w=60&fit=cover&mask=circle" width="60" height="60" alt="@tgh612"></a>
<a href="https://github.com/MrReasonable"><img src="https://images.weserv.nl/?url=github.com/MrReasonable.png&h=60&w=60&fit=cover&mask=circle" width="60" height="60" alt="@MrReasonable"></a>
<a href="https://github.com/medinabestari"><img src="https://images.weserv.nl/?url=github.com/medinabestari.png&h=60&w=60&fit=cover&mask=circle" width="60" height="60" alt="@medinabestari"></a>
<a href="https://github.com/cbrahms"><img src="https://images.weserv.nl/?url=github.com/cbrahms.png&h=60&w=60&fit=cover&mask=circle" width="60" height="60" alt="@cbrahms"></a>
<a href="https://github.com/wufei-png"><img src="https://images.weserv.nl/?url=github.com/wufei-png.png&h=60&w=60&fit=cover&mask=circle" width="60" height="60" alt="@wufei-png"></a>
<a href="https://github.com/divya0795"><img src="https://images.weserv.nl/?url=github.com/divya0795.png&h=60&w=60&fit=cover&mask=circle" width="60" height="60" alt="@divya0795"></a>

Questions or ideas for this fork: [open a discussion](https://github.com/KRYPT-AUDIO/claude-ai-music-skills/discussions) or an issue. To reach the original author: [@bitwizemusic](https://x.com/bitwizemusic) on X or the [krypt-music Discord](https://discord.gg/dMURByGF).

### Keeping the fork up to date

```bash
git remote add upstream https://github.com/bitwize-music-studio/claude-ai-music-skills.git
git fetch upstream
git merge upstream/main
git push origin main
```

---

## License

CC0 — Public Domain, inherited from upstream. Do whatever you want with it.

## Disclaimer

Artist and song references in the genre documentation are for educational and reference purposes only. This plugin does not encourage creating infringing content. Users are responsible for ensuring their generated content complies with applicable laws and platform terms of service.
