# 本地工作手册

## 环境
Python 3.10+，FFmpeg、ffprobe 需在命令路径中，FFmpeg 支持 libx264。先查已有环境。经许可才在工程外建专用虚拟环境并运行 python -m pip install -r requirements.txt。推荐 OpenGL 3.3。命令使用该环境的 Python，路径含空格用双引号。Windows 如控制台乱码，加 -X utf8。字体使用系统宋体或 Noto Serif CJK，缺字时可在进程范围指定 CITYARC_FONT、CITYARC_LATIN 到合法字体文件。不要将字体放进仓库。

## 工作顺序
示例中的 P 替换为不存在的新工程目录。项目已存在就读取并续做。所有命令在 Skill 目录内执行。

    python scripts/studio.py doctor
    python scripts/studio.py init P 顺德
    python scripts/studio.py init P2 大理 --audio "用户本地视频.mp4" --start 5 --length 20
    python scripts/studio.py scan P
    python scripts/studio.py review P
    python scripts/studio.py approve P review-年月日-时分秒-微秒 --confirm 审阅编号
    python scripts/studio.py render P review-年月日-时分秒-微秒

CPU 需在 review 加 --engine cpu，出片使用相同引擎。目录名和编号取自 review 输出。确认前不要运行后两条。工程会保存输入文件副本，包括视频原始画面，请勿提交工程或公开用户隐私。独立工程中的每次 review 和 render 都有新目录。单镜修改另存 plates/12-v2.png 并改索引。保留上一版 project.json 快照。已有通过报告时优先复用。中断后可从分镜或底图继续，未完成的编码从头再跑。

## 数据
project.json 的 sources 写真实 HTTPS 资料链接。shots 是独立镜头数组，最后一次回到片头由程序自动添加。每镜示例

    {"cn":"杏坛·逢简水乡","en":"XINGTAN · FENGJIAN","image":"plates/04.png","effect":"lake","action":"桥面固定，倒影轻晃。","apex":0.44,"zoom":1.03,"align":"center","dark":true,"prompt":"记录完整生图描述","source":"记录该镜资料"}

apex 是原图弧顶从上向下占比。scan 每个点返回高度占比、边缘强度。按画面宽度 10%、30%、50%、70%、90% 测量。中心读数先由 Agent 识别是否为真实边沿，正确才回填 apex。zoom 为等比取景倍数 1–1.65，默认居中，可设 right。取景后中心目标 4/9，顶部缺口仅在不超过 8.5% 且为纯水面、纯色等可自然镜像背景时允许，否则换图。浅背景用 dark=true。review 图宽 960，最终 1920。底图低于 1280×720 拒绝。推荐原生 1920×1080 或更高，勿宣称低分辨率输入为原生高清。

music.seconds 从零开始，单位秒，最后一个值是回到片头的时间。music.end 是总帧数。仅在分镜前根据试听和 peaks 校准 seconds 与 shots，数量关系为秒数数组长度等于独立图数加一。代表段落优先。4–60 秒，最长约 59 张独立图。过短、静音、缺失、峰值不足换段重试。自定义曲检测为频谱变化峰值，可能把人声或切分音误判为重拍，人工复核重点动作。完整 AAC 尽量复制，其余按原速转 AAC。默认档须匹配已验证音轨，自行替换 assets/default.m4a 时不匹配则走自定义分析。不得只换文件名冒充原曲。

## 动效
GL 支持 river 上方江水、lake 下方倒影、pond 鱼塘、shade 斑驳光、gleam 扫光、milk 轻颤、steam 蒸汽、pour 右侧液流高光、flame 右侧火光、silk 布面、lion 抬头、spin 金属旋转、lights 点灯、sunset 夕照、boat 下方剪影横移、brush 右下点睛、impact 鼓槌水花。均为局部程序效果，不能创造真实肢体运动。首镜和末镜优先 river，前后保持水纹时间连续。用其他效果须验证循环差异。不要给没有水的建筑强加水波。

## 验收
检查输出分辨率、时长、全帧解码、切换点、亮度、停滞、首尾差与音轨。unverified 列出未能由画面最大变化复核的切点。相似画面可能误报，先逐帧检查。审核页通过不代表视频已通过。门禁防止误用旧稿，不是账号认证。每次变更分镜、时间、脚本、图片或音频都应重做 review。