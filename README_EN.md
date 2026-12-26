# CityArc Studio

Make a short hometown film with aligned curved silhouettes, bilingual titles and music-driven edits. [中文](README.md)

[![Play Shunde](examples/shunde/cover.jpg)](https://ly134774.github.io/cityarc-studio-skill/)

**Turn on the sound when viewing the Shunde example.** [Play preview](https://ly134774.github.io/cityarc-studio-skill/) · [Full 1080p60 film](https://ly134774.github.io/cityarc-studio-skill/examples/shunde/Shunde.mp4) · [Storyboard](examples/shunde/storyboard.json)

## Install with one prompt

Copy both lines into Codex, Claude Code or another assistant that supports skills.

```text
Install the cityarc-studio skill from this repository and check the system requirements.
https://github.com/LY134774/cityarc-studio-skill
```

[Download the Skill ZIP with music](https://github.com/LY134774/cityarc-studio-skill/releases/download/v0.1.0/cityarc-studio-0.1.0.zip) · [Setup guide (Chinese)](docs/guide.md)

<details>
<summary>Manual installation</summary>

Extract the ZIP. Copy the entire `cityarc-studio` folder, including the license files, into `~/.agents/skills/` for Codex or `~/.claude/skills/` for Claude Code. Back up any existing copy first.

</details>

## Make your first film

Start a new conversation and send this prompt.

```text
Use $cityarc-studio to make a short film about my city.
```

1. **Choose a place.** Name a city, district or hometown.
2. **Choose the music.** Use the [included soundtrack](cityarc-studio/assets/MUSIC.md) or provide your own audio or video.
3. **Review the storyboard.** Request changes by shot number. Once you approve, the assistant renders and checks the MP4 locally.

You do not need to code or edit footage manually. The host agent handles research and image generation. Review the HTML storyboard before approving the render. Python 3.10+, FFmpeg with libx264, ffprobe, CJK fonts, the listed Python dependencies and OpenGL 3.3 are recommended. CPU fallback uses simplified motion. Image tools can incur costs. No video model is required. Windows on an RX 6600 was tested. Check local accuracy and music rights before publishing.

[Production guide](cityarc-studio/references/production.md) · [MIT](LICENSE) · [Credits](NOTICE.md)
