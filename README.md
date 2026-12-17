# YouTube 下载、剪辑与双语字幕

给 AI Agent 用的视频处理 Skill。可以从链接、本地视频或一份 SRT 开始。Agent 负责选段、听写、翻译和校对，脚本调用 yt-dlp 与 FFmpeg 下载、剪辑和烧录。只翻译字幕时无需运行脚本。

默认上行中文，下行随原声逐句切换。例如日语主播配中日字幕，英语游戏角色配中英字幕。

![合成视频下缘的字幕实拍，中文在上，英文在下](assets/preview.png)

## 试着这样说

- **只下载**　下载这条 YouTube 视频，优先 720p60。没有就选更高清的 60 帧版本，保留原片。
- **只剪辑**　用本地 input.mp4，从第 28 秒附近转场开始，剪到第 85 秒附近下一次转场之前。告诉我实际切点。
- **只配字幕**　把这份英文 SRT 翻成中文，保留原时间轴和英文，另存双语 SRT。
- **剪辑并烧录**　把 input.mp4 的前两秒配上 assets/example.srt，输出双语 MP4。

## 安装到 Codex

以下示例面向 Windows 和 PowerShell 7.3+。准备 Git 和 [uv](https://docs.astral.sh/uv/)。下载 YouTube 内容时另备 [Node.js](https://nodejs.org/)。在新的会话中用 $youtube-clip-subtitles 指定技能。已有能识别的安装时请沿用原目录。

~~~powershell
$skill = Join-Path $HOME '.codex/skills/youtube-clip-subtitles'
git clone https://github.com/minatoAI/youtube-clip-subtitles.git $skill
~~~

更新时执行 git -C $skill pull --ff-only。其他支持 SKILL.md 的工具可将仓库克隆到其技能目录，并相应修改脚本路径。启动脚本使用 Windows 虚拟环境布局。

## 本地试跑

在有音轨且至少两秒长的横屏 input.mp4 所在目录执行。沿用上面的 $skill 变量。首次调用会在当前目录的 .video-tools 下准备 Python 3.12 环境，按需安装依赖。优先使用 VIDEO_FFMPEG 或 PATH 中的 FFmpeg，烧录需要 ass 滤镜和覆盖中文和原声文字的字体。

~~~powershell
$v = Join-Path $skill 'scripts/video.ps1'
pwsh -NoProfile -File $v cut input.mp4 0 2 demo.mp4 --srt "$skill/assets/example.srt"
pwsh -NoProfile -File $v verify demo.mp4
~~~

打开 demo.mp4 对照上方预览。verify 解码首条视频轨和音轨，字幕同步和遮挡需要目视检查。输出重名时请另取文件名。

## 按需阅读

- [下载](references/download.md) 支持单条视频、格式查询和站点字幕。只处理有权使用的素材。站点验证或格式缺失可能导致下载失败。
- [剪辑](references/clip.md) 可先看转场缩略图，已知时间直接剪。剪辑和烧录可以一次编码完成。
- [字幕](references/subtitles.md) 使用[双语 SRT 示例](assets/example.srt)的格式，时间相对片段起点。站点 VTT 需先整理。脚本不内置语音识别或翻译模型。
- [设计参考](references/workflow.md) 收录相关开源项目和工具文档。
