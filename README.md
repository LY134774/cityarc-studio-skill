# 万城一弧 · CityArc Studio

输入一个地名，审一遍分镜，把家乡的风物连成一条弧。

[English](README_EN.md) · [使用手册](docs/guide.md) · [顺德 39 镜方案](examples/shunde/storyboard.json) · [项目来源](NOTICE.md)

## 广东 · 顺德

**🔊 观看时请打开声音，留意龙舟鼓点和切换节奏。**

<!-- CITYARC_DEMO -->
[![点击观看广东顺德](examples/shunde/cover.jpg)](https://ly134774.github.io/cityarc-studio-skill/)

[▶ 播放预览](https://ly134774.github.io/cityarc-studio-skill/) · [1080p60 原片](https://ly134774.github.io/cityarc-studio-skill/examples/shunde/Shunde.mp4) · [分镜参数与动作说明](examples/shunde/storyboard.json)

20 秒，39 镜。点击封面打开播放页。

## 🚀 一句话安装（推荐）

复制下面整段话，发给 Codex、Claude Code 或其他支持 Skill 的 AI 助手。

```text
请帮我安装下面这个仓库里的 cityarc-studio Skill，并检查运行环境。
https://github.com/LY134774/cityarc-studio-skill
```

[下载 Skill 安装包（含默认音乐）](https://github.com/LY134774/cityarc-studio-skill/releases/download/v0.1.0/cityarc-studio-0.1.0.zip) · [安装与环境检查](docs/guide.md)

<details>
<summary>手动安装方法</summary>

解压后，将完整的 `cityarc-studio` 文件夹复制到对应目录，保留所有许可文件。已有同名文件夹时请先备份。

- Codex 使用 `~/.agents/skills/`
- Claude Code 使用 `~/.claude/skills/`

</details>

## 开始制作

安装完成后，新开一个对话，发送下面这句话。

```text
请用 $cityarc-studio 帮我制作一条城市宣传片。
```

1. **选地点**　告诉助手你想拍的城市、区县或家乡。
2. **选音乐**　使用[顺德样片的默认音乐](cityarc-studio/assets/MUSIC.md)，或上传自己的音频、视频。
3. **审分镜**　按镜号提出修改，满意后确认。助手会在本地合成 MP4 并检查成片。

助手负责调研、生图和卡点剪辑。无需编程或手动剪辑，首版不调用图生视频服务。生图需要助手支持，可能消耗额度。

需要 Python 3.10+、FFmpeg、ffprobe、中文字体及 Python 依赖，见[环境与测试](docs/guide.md)。Windows + AMD RX 6600 已跑通。其他系统仍需实机验证。自定义曲不固定为 39 镜。画面为 AI 艺术化演绎，结果受素材、音乐和显卡影响。

## 实测

顺德的 38 次画面切换均在本地回归成片中检出。按 60 帧网格取整后，选定起音与切点最大差约 7.7 毫秒。该结果仅适用于测试素材，不代表所有音乐的节拍识别准确率。

代码基于 CityArc 部分模块，见 [MIT 许可](LICENSE) 与 [第三方声明](NOTICE.md)。
