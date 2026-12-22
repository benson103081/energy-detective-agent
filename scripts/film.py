"""Render a narrated 16:9 lecture using exported PowerPoint slides and the demo stills."""
from pathlib import Path
import subprocess as sp
import wave

def render():
    root=Path(__file__).resolve().parents[1]
    tmp=root/'.media'
    lines=[row.split('|') for row in (root/'scripts/talk.txt').read_text(encoding='utf8').splitlines()]
    listing=[]
    audio=[]
    length=0
    for index,(key,tag,d,title,text) in enumerate(lines,1):
        durations=[10,9,10,12,9,11,10,10,9] if key=='12' else [int(d)]
        assert len(durations)==len(text.split('／')) and sum(durations)==int(d)
        for k,sec in enumerate(durations):
            shot=f'frame{k}' if key=='12' else f'slide{index}'
            j=len(audio)
            with wave.open(str(tmp/f'a{j}.wav')) as w:
                duration=w.getnframes()/w.getframerate()
            speed=duration/(sec-.50)
            if not .70<speed<1.32:
                raise ValueError((index,speed))
            sp.run(['ffmpeg','-v','error','-y','-i',f'a{j}.wav','-af',
                    f'atempo={speed:.8f},adelay=140,apad','-t',str(sec),f'n{j}.wav'],
                    cwd=tmp,check=True)
            listing.append(f"file '{shot}.png'\nduration 1\n"*sec)
            audio.append(f"file 'n{j}.wav'\n")
            length+=sec
    (tmp/'audio.txt').write_text(''.join(audio))
    (tmp/'full.txt').write_text(''.join(listing)+f"file '{shot}.png'\n")
    target='../deliverables/Final.mp4'
    sp.run(['ffmpeg','-v','error','-y','-f','concat','-i','full.txt','-f','concat','-i','audio.txt',
            '-i','review/Final.srt','-map','0:v','-map','1:a','-map','2:s',
            '-vf','fps=10:start_time=0,format=yuv420p','-c:v','libx264','-preset','veryfast',
            '-crf','16','-c:a','aac','-ar','44100','-b:a','128k','-c:s','mov_text',
            '-metadata:s:s:0','language=zho','-metadata:s:a:0','language=zho',
            '-metadata','title=Energy Detective | 第 3 組','-movflags','+faststart','-t',str(length),'lecture.mp4'],
            cwd=tmp,check=True)
    (tmp/'lecture.mp4').replace(tmp/target)
    print(length,'seconds',len(audio),'clips')
if __name__=='__main__':
    render()
