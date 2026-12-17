"""Run from the job directory. Times in seconds. SRT times relative to clip."""
import argparse, re, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import urlsplit
import os, shutil

def executable():
    path = os.getenv('VIDEO_FFMPEG') or shutil.which('ffmpeg')
    if path:
        return str(Path(path).resolve(strict=True))
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()

def run(*args, cwd=None):
    subprocess.run([executable(), '-hide_banner','-nostdin','-n',*map(str,args)],check=True,cwd=cwd)

def fetch(a):
    u=urlsplit(a.source)
    if u.scheme!='https' or u.hostname not in ('youtube.com','www.youtube.com','m.youtube.com','youtu.be','music.youtube.com'):
        raise ValueError('Expected single YouTube HTTPS URL')
    dest=Path(a.output).resolve()
    dest.mkdir(parents=True,exist_ok=True)
    opts=['--ignore-config','--no-cache-dir','--no-playlist','--no-overwrites',
          '--js-runtimes','node','-P',str(dest),'-o','%(id)s.%(ext)s']
    if a.proxy: opts+=['--proxy',a.proxy]
    if a.mode=='formats': opts+=['-F','--list-subs']
    elif a.mode=='captions':
        opts+=['--skip-download','--write-subs','--write-auto-subs','--sub-langs',a.lang,'--sub-format','vtt/best']
    else:
        fmt={'best':'bv+ba/b','720p60':'bv[height=720][fps>=59.9]+ba/bv[height>720][fps>=59.9]+ba'}
        opts+=['--ffmpeg-location',executable(),'-f',fmt.get(a.quality,a.quality),'--merge-output-format','mkv']
    raise SystemExit(subprocess.run([sys.executable,'-I','-B','-X','utf8','-m','yt_dlp',*opts,'--',a.source]).returncode)

def ass(srt,duration):
    head="""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: CN,Microsoft YaHei,44,&H00FFFFFF,&H00FFFFFF,&H00101014,&H80000000,-1,0,0,0,100,100,0,0,1,3,1,2,10,10,55,1
Style: Original,Arial,32,&H00A4E7FF,&H00FFFFFF,&H00101014,&H80000000,-1,0,0,0,100,100,0,0,1,2.5,1,2,10,10,20,1
Style: JA,Yu Gothic,36,&H00A4E7FF,&H00FFFFFF,&H00101014,&H80000000,-1,0,0,0,100,100,0,0,1,2.5,1,2,10,10,20,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    def stamp(s):
        m=re.fullmatch(r'(\d+):([0-5]\d):([0-5]\d),(\d{3})',s.strip())
        if not m: raise ValueError(s)
        h,mi,se,ms=map(int,m.groups())
        return ((h*60+mi)*60+se)*1000+ms
    def fmt(ms):
        t=(ms+5)//10
        return f'{t//360000}:{t//6000%60:02}:{t//100%60:02}.{t%100:02}'
    rows=[head]
    last=0
    for block in re.split(r'\n\s*\n',Path(srt).read_text(encoding='utf-8-sig').strip()):
        index,times,cn,original=block.splitlines()
        x,y=map(stamp,times.split('-->'))
        if x<last or y-x<10 or (duration is not None and y>round(duration*1000)+1):
            raise ValueError('Invalid or overlapping cue '+index)
        last=y
        source_style = 'JA' if re.search(r'[ぁ-ヿｦ-ﾟ]', original) else 'Original'
        for layer,style,line in [(1,'CN',cn),(0,source_style,original)]:
            if not line.strip() or re.search(r'[{}\\]',line): raise ValueError('Use plain text at '+index)
            if len(line)>(25 if layer else 57): print('Check width:',index,line)
            rows.append(f'Dialogue: {layer},{fmt(x)},{fmt(y)},{style},,0,0,0,,{line}\n')
    return ''.join(rows)

def local(a):
    src=Path(a.source).resolve(strict=True)
    if a.mode=='verify':
        run('-xerror','-i',src,'-map','0:v:0','-map','0:a:0','-f','null','-')
        return
    out=Path(a.output).resolve()
    if out.exists(): raise FileExistsError(out)
    out.parent.mkdir(parents=True,exist_ok=True)
    if a.mode=='burn':
        inp=['-i',src]
        dur=None
    else:
        dur=a.end-a.start
        if not (0<=a.start<a.end<float('inf')): raise ValueError('Invalid interval')
        inp=['-ss',a.start,'-i',src,'-t',round(dur,6)]
    if a.mode=='audio':
        run(*inp,'-vn','-ac','1','-ar','16000',out)
    elif a.mode=='inspect':
        if dur>12: raise ValueError('Inspect up to 12s per call')
        # Bound the filter input as well as the output.
        run('-ss',a.start,'-t',dur,'-i',src,'-an','-vf',
            f"select='gt(scene,{a.threshold})',showinfo",'-f','null','-')
        run('-ss',a.start,'-t',dur,'-i',src,'-vf',
            f'fps={30/dur},scale=240:-2,tile=5x6','-frames:v','1',out)
    else:
        with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
            vf='setpts=PTS-STARTPTS'
            if a.srt:
                Path(tmp,'dual.ass').write_text(ass(a.srt,dur),encoding='utf8')
                vf+=',ass=dual.ass'
            run(*inp,'-map','0:v:0','-map','0:a:0?','-vf',vf,'-c:v','libx264','-crf','16',
                '-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',
                '-movflags','+faststart',out,cwd=tmp)

p=argparse.ArgumentParser()
sub=p.add_subparsers(dest='mode',required=True)
for mode in ['formats','download','captions','audio','inspect','cut','burn','verify']:
    q=sub.add_parser(mode)
    q.add_argument('source')
    if mode in ('formats','download','captions'):
        q.add_argument('--output',default='sources')
        q.add_argument('--proxy')
        if mode=='download': q.add_argument('--quality',default='best')
        if mode=='captions': q.add_argument('--lang',default='en.*,zh-Hans')
        q.set_defaults(func=fetch)
    else:
        q.set_defaults(func=local)
        if mode=='burn':
            q.add_argument('srt')
            q.add_argument('output')
        elif mode!='verify':
            q.add_argument('start',type=float)
            q.add_argument('end',type=float)
            q.add_argument('output')
        if mode=='cut': q.add_argument('--srt')
        if mode=='inspect': q.add_argument('--threshold',type=float,default=.25)
a=p.parse_args()
a.func(a)
