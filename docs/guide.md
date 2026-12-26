# 安装与验收

只安装 cityarc-studio 文件夹。Agent 开始前检查 Python、中文字体、FFmpeg 和生图能力。征得许可后在仓库外创建独立环境，以该环境的 Python 在仓库根目录运行

    python -m pip install -r cityarc-studio/requirements.txt
    python cityarc-studio/scripts/studio.py doctor
    python -B tests/test_studio.py

安装包已含 cityarc-studio/assets/default.m4a。选择默认音乐将沿用顺德样片的 39 镜节奏，也可传入自己的音频或视频。默认曲的既有切点只匹配对应音轨。其他文件走自适应分析，适用 4 至 60 秒片段。不会自动联网下载歌曲。

## 用户示例

> 做一支苏州宣传片，用我上传的视频原声。先做分镜。

> 保留其他镜头，把第 7 镜换成真实园林取景，再给我看。

> 继续上次的工程。只补缺失底图。

初次试用请预留时间和生图额度。默认模板需 38 张不同的图。调研、视觉复核和试错由运行 Skill 的 Agent 执行。无法生图时只能交付文字策划。脚本本身不包含生图模型。工程、音频和预览均存放在本地，请勿将工作目录推送到公开仓库。

具体参数见 [制作手册](../cityarc-studio/references/production.md)。