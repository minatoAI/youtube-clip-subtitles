# 下载单条视频或字幕

按需选一条命令。准备可用的 Node.js。已有可用原片时跳过视频下载。

~~~powershell
$url = 'https://www.youtube.com/watch?v=VIDEO_ID'
pwsh -NoProfile -File $v formats $url
pwsh -NoProfile -File $v download $url --quality 720p60
pwsh -NoProfile -File $v captions $url --lang 'en.*,zh-Hans'
~~~

按原声选择 --lang，日英混说可用 'ja.*,en.*,zh-Hans'。默认输出 sources/视频ID.*。不设 --quality 时下载最佳可用流。720p60 优先选择 720p 的 59.94/60 fps，再选更高分辨率同等或更高帧率。其他要求可用 yt-dlp 格式表达式，先看 formats。下载后核对实际媒体参数。captions 单独运行，以免字幕限流中断原片任务。检查是否真正取得字幕文件。

需要代理时在上述命令追加 --proxy http://127.0.0.1:端口，先核对本机实际地址。安装依赖需要代理时仅给当前进程设置 HTTPS_PROXY。遇到站点登录验证，优先复用本地原片，避免循环重试。不要自动改全局代理、读取浏览器会话或关闭浏览器。用户明确授权临时换线时先记录原选项，限制尝试次数，结束或异常都恢复并核查。

只下载时核对文件、时长、音视频轨、分辨率和帧率，长片无需默认完整解码。达不到指定下限就报告实际可选规格，勿放大或插帧。区分网络、站点验证、格式缺失和本机权限，保留可续传文件。
