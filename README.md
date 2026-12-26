# 万城一弧 · CityArc Studio

输入一个地名，审一遍分镜，把家乡的风物连成一条弧。

[English](README_EN.md) · [使用手册](docs/guide.md) · [顺德 39 镜方案](examples/shunde/storyboard.json) · [项目来源](NOTICE.md)

## 广东 · 顺德

**🔊 观看时请打开声音，留意龙舟鼓点和切换节奏。**

<!-- CITYARC_DEMO -->
[![点击观看广东顺德](examples/shunde/cover.jpg)](https://ly134774.github.io/cityarc-studio-skill/)

[▶ 播放预览](https://ly134774.github.io/cityarc-studio-skill/) · [1080p60 原片](https://ly134774.github.io/cityarc-studio-skill/examples/shunde/Shunde.mp4) · [分镜参数与动作说明](examples/shunde/storyboard.json)

20 秒，39 镜。点击封面打开播放页。

## 怎么用

[下载 Skill 安装包（内含默认音乐）](https://github.com/LY134774/cityarc-studio-skill/releases/download/v0.1.0/cityarc-studio-0.1.0.zip)

把本仓库交给支持 Skill 的助手，告诉它

> 请检查并安装这个仓库里的 cityarc-studio。帮我做一条广东顺德宣传片，先给我看分镜。

手动安装时将整个 [cityarc-studio](cityarc-studio) 目录复制到 Codex 的 ~/.agents/skills/ 或 Claude Code 的 ~/.claude/skills/，保留目录里的许可文件。不要覆盖已有同名目录。重新打开会话，再输入地名。

1. 选一个地方，再选本地默认音乐、自己的音频或视频原声。已附顺德样片的默认音乐，详见[音乐说明](cityarc-studio/assets/MUSIC.md)。
2. Agent 调研、分析节拍，生成独立图片和可打开参考弧线的分镜页。生图需宿主支持，可能消耗额度。
3. 按镜号反馈或确认。通过后在本地生成 MP4 和检查报告。首版不用图生视频服务。

需要 Python 3.10+、FFmpeg、ffprobe、中文字体及 Python 依赖，见[环境与测试](docs/guide.md)。Windows + AMD RX 6600 已跑通。其他系统仍需实机验证。自定义曲不固定为 39 镜。画面为 AI 艺术化演绎，结果受素材、音乐和显卡影响。

## 实测

顺德的 38 次画面切换均在本地回归成片中检出。按 60 帧网格取整后，选定起音与切点最大差约 7.7 毫秒。该结果仅适用于测试素材，不代表所有音乐的节拍识别准确率。

代码基于 CityArc 部分模块，见 [MIT 许可](LICENSE) 与 [第三方声明](NOTICE.md)。