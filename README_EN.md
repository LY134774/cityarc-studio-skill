# CityArc Studio

Make a short hometown film with aligned curved silhouettes, bilingual titles and music-driven edits. [中文](README.md)

[![Play Shunde](examples/shunde/cover.jpg)](https://ly134774.github.io/cityarc-studio-skill/)

**Turn on the sound when viewing the Shunde example.** [Play preview](https://ly134774.github.io/cityarc-studio-skill/) · [Full 1080p60 film](https://ly134774.github.io/cityarc-studio-skill/examples/shunde/Shunde.mp4) · [Storyboard](examples/shunde/storyboard.json)

[Download the Skill ZIP](https://github.com/LY134774/cityarc-studio-skill/releases/download/v0.1.0/cityarc-studio-0.1.0.zip)

Copy the full cityarc-studio folder to ~/.agents/skills/ for Codex or ~/.claude/skills/ for Claude Code. Keep the license files. Reopen the session and ask the agent to create a film about your city. Choose the [included soundtrack](cityarc-studio/assets/MUSIC.md), your own track or a video you can use.

The host agent handles research and image generation. Review the HTML storyboard before approving the render. Python 3.10+, FFmpeg with libx264, ffprobe, CJK fonts, the listed Python dependencies and OpenGL 3.3 are recommended. CPU fallback uses simplified motion. Image tools can incur costs. No video model is required. Windows on an RX 6600 was tested. Check local accuracy and music rights before publishing.

[Production guide](cityarc-studio/references/production.md) · [MIT](LICENSE) · [Credits](NOTICE.md)