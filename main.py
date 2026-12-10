"""Generate three local, royalty-free text-led Shorts. Upload only when explicitly enabled."""
import json, os, subprocess, math, wave, random, re
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from content import daily_content

OUT=Path("output"); OUT.mkdir(exist_ok=True)
FONT="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
W,H=1080,1920

def font(size):
    return ImageFont.truetype(FONT,size)

def wrap(draw, msg, f, max_width=900):
    rows=[]; line=""
    for ch in msg:
        trial=line+ch
        if draw.textbbox((0,0),trial,font=f)[2]>max_width and line:
            rows.append(line); line=ch
        else: line=trial
    if line: rows.append(line)
    return rows

def panel(category,heading,body,slide_num,total,kind):
    img=Image.new("RGB",(W,H), (14,29,45) if kind!="fire" else (42,25,20))
    draw=ImageDraw.Draw(img)
    # Handmade geometric texture: no copyrighted source media.
    r=random.Random(slide_num*119+len(heading))
    if kind=="rain":
        for _ in range(115):
            x=r.randint(0,W); y=r.randint(0,H); length=r.randint(35,150)
            draw.line([(x,y),(x-16,y+length)],fill=(35,77,105),width=3)
    elif kind=="fire":
        for _ in range(90):
            x=r.randint(200,880); y=r.randint(1100,1740)
            draw.ellipse((x,y,x+9,y+9),fill=r.choice([(171,82,27),(215,121,34),(244,178,65)]))
    else:
        for i in range(15):
            draw.rounded_rectangle((70+i*20,1260+i*12,1010-i*17,1350+i*14),radius=20,outline=(36+i*2,74+i*2,102+i*2),width=3)
    label=font(46); title=font(83); bodyfont=font(64)
    draw.text((90,160),category,font=label,fill=(130,218,218))
    y=380
    for line in wrap(draw,heading,title):
        draw.text((90,y),line,font=title,fill=(248,251,255));y+=124
    y+=130
    for line in wrap(draw,body,bodyfont):
        draw.text((90,y),line,font=bodyfont,fill=(216,228,235));y+=104
    draw.text((90,1735),f"{slide_num}/{total}   •   원본 자체 제작 콘텐츠",font=font(37),fill=(146,169,189))
    return img

def audio(path,seconds,kind,seed):
    rate=16000; n=rate*seconds
    rng=np.random.default_rng(seed)
    if kind=="rain":
        # Original synthesised steady rain-like sound
        noise=rng.normal(0,.16,n)
        tail=np.zeros(n)
        for k in (120,420,980):
            tail[k:]+=noise[:-k]*(.18 if k!=980 else .09)
        arr=noise+tail
    elif kind=="fire":
        arr=rng.normal(0,.055,n)
        for p in rng.integers(0,n-160,180):
            size=int(rng.integers(30,150)); end=min(n,p+size)
            arr[p:end]+=rng.uniform(.12,.35)*np.exp(-np.arange(end-p)/35)*rng.choice([-1,1])
    else:
        t=np.arange(n)/rate
        arr=(.06*np.sin(2*np.pi*180*t)+.025*np.sin(2*np.pi*270*t))
        # No music samples or copyrighted recordings.
    arr=np.clip(arr,-.85,.85)
    fade=min(rate//2,n//8)
    arr[:fade]*=np.linspace(0,1,fade)
    arr[-fade:]*=np.linspace(1,0,fade)
    with wave.open(str(path),"wb") as wav:
        wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(rate);wav.writeframes((arr*32767).astype("<i2").tobytes())

def render(item, index, day):
    kind=item["kind"]; slides=item["slides"]
    durations=[8]*len(slides) if kind=="info" else [24]
    fragments=[]
    stem=f"{day:%Y%m%d}_{index}"
    for j,(body,duration) in enumerate(zip(slides,durations),start=1):
        photo=OUT/f"{stem}_{j}.png"
        panel(item["category"],item["title"],body,j,len(slides),kind).save(photo)
        seg=OUT/f"{stem}_{j}.mp4"
        cmd=["ffmpeg","-hide_banner","-loglevel","error","-y","-loop","1","-framerate","24","-i",str(photo),"-t",str(duration),"-vf","format=yuv420p","-c:v","libx264","-preset","veryfast","-crf","28","-r","24",str(seg)]
        subprocess.run(cmd,check=True)
        fragments.append(seg)
    concat=OUT/f"{stem}_concat.txt"
    concat.write_text("".join(f"file '{s.resolve()}'\n" for s in fragments))
    bare=OUT/f"{stem}_bare.mp4"
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(bare)],check=True)
    soundtrack=OUT/f"{stem}.wav";audio(soundtrack,sum(durations),kind,item["seed"])
    final=OUT/f"{stem}.mp4"
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(bare),"-i",str(soundtrack),"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","96k","-shortest","-movflags","+faststart",str(final)],check=True)
    return final

def main():
    day=datetime.now(ZoneInfo("Asia/Seoul")).date()
    items=daily_content(day)
    mode=os.environ.get("UPLOAD_MODE","none")
    if mode not in {"none","private","unlisted","public"}:raise ValueError("Invalid upload mode")
    results=[]
    for i,item in enumerate(items,1):
        path=render(item,i,day)
        result={"title":item["title"],"path":str(path),"mode":mode}
        if mode!="none":
            from youtube_upload import youtube, already_uploaded, upload_video
            client=youtube()
            key=f"AutoShort {day.isoformat()} #{i}"
            if already_uploaded(client,key):
                result["status"]="skipped duplicate"
            else:
                result["url"]=upload_video(client,path,item,key,mode)
        results.append(result)
        print(json.dumps(result,ensure_ascii=False))
    (OUT/"results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
