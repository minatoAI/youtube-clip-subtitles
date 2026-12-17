# 精剪本地视频

仅按明确时间剪辑且已有可信 FFmpeg 时，直接执行即可，免建 Python 环境。示例截取第 30 至 60 秒。

~~~powershell
ffmpeg -nostdin -n -ss 30 -i input.mp4 -t 30 -map 0:v:0 -map '0:a:0?' -c:v libx264 -crf 16 -preset fast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart clean.mp4
ffmpeg -nostdin -xerror -i clean.mp4 -f null -
~~~

## 使用脚本

精确时间直接 cut，区间含起点、不含终点。约略时间才用 inspect，结合前后一帧和声音排除快速运动误报。多个区间共用原片。已有可信 FFmpeg 时可直接用它；脚本也会查 PATH 或显式指定的 VIDEO_FFMPEG。

~~~powershell
$src = 'sources/VIDEO_ID.mkv'
pwsh -NoProfile -File $v inspect $src 27 29 first.jpg
pwsh -NoProfile -File $v inspect $src 82 87 last.jpg
pwsh -NoProfile -File $v cut $src 28.033333 84.883333 clean.mp4
pwsh -NoProfile -File $v cut $src 28.033333 84.883333 bilingual.mp4 --srt lines.srt
pwsh -NoProfile -File $v verify bilingual.mp4
~~~

inspect 每次最多 12 秒，输出从左到右、从上到下的 30 张图。日志里的 pts_time 是窗口内偏移，需加窗口起点。--threshold 可调场景变化阈值。需要逐帧时用下列方式，示例针对 60 fps。若只拿到短片，起点设 0，终点用实际画面时长。verify 检查解码及音视频轨，另对比期望帧数，防止输入比请求区间短。

~~~powershell
$ff = $env:VIDEO_FFMPEG
if (!$ff) { $ff = (Get-Command ffmpeg -ErrorAction SilentlyContinue).Source }
if (!$ff) { $ff = & .\.video-tools\env\Scripts\python.exe -IB -c 'import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())' }
& $ff -n -ss 27.95 -i $src -vf 'scale=320:-2,tile=4x3' -frames:v 1 boundary.jpg
~~~

两种 cut 示例按需选用。对短片运行 verify，核对首末帧、音轨、时长、帧率和分辨率，交付时说明实际切点。
