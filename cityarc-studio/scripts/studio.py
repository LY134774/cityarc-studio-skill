"""CityArc Studio: offline production pipeline. No network calls."""
import argparse, base64, hashlib, io, json, math, os, re, shutil, subprocess, sys
from pathlib import Path
from html import escape
from datetime import datetime
import numpy as np
from PIL import Image, ImageFilter, ImageOps
import typography
ROOT=Path(__file__).resolve().parents[1]
FPS=60
SIZE=(1920,1080)
EFFECTS="river brush impact lake shade gleam pond milk steam pour flame silk lion spin lights sunset boat".split()

def require(ok,msg):
    if not ok: raise ValueError(msg)
def read(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def save(p,obj):
    with p.open("x",encoding="utf8") as f: json.dump(obj,f,ensure_ascii=False,indent=2)
def cmd(*a):
    return subprocess.check_output(list(map(str,a)),stdin=subprocess.DEVNULL)
def info(path):
    return json.loads(cmd("ffprobe","-v","error","-protocol_whitelist","file,pipe","-show_streams","-of","json",path))["streams"]
def ahash(path):
    return cmd("ffmpeg","-v","error","-protocol_whitelist","file,pipe","-i",path,"-map","0:a:0","-c:a","copy","-f","hash","-").decode().strip()
def local(folder,name):
    p=(folder/name).resolve()
    require(p.is_relative_to(folder) and p.is_file(),"Missing or external file: "+str(name))
    return p

def music(path,start,length):
    audio=next((s for s in info(path) if s["codec_type"]=="audio"),None)
    require(audio,"No audio stream")
    duration=float(audio.get("duration") or cmd("ffprobe","-v","error","-protocol_whitelist","file,pipe","-show_entries","format=duration","-of","csv=p=0",path))
    length=length if length is not None else duration-start
    require(start>=0 and 4<=length<=60.02 and start+length<=duration+.02,"Select an approved 4–60 second excerpt with --start and --length")
    data=cmd("ffmpeg","-v","error","-protocol_whitelist","file,pipe","-i",path,"-ss",start,"-t",length,"-map","0:a:0","-ac",1,"-ar",16000,"-f","f32le","-")
    samples=np.frombuffer(data,"<f4")
    require(abs(len(samples)/16000-length)<.12 and np.std(samples)>.0001,"Audio missing, truncated or silent")
    frames=np.lib.stride_tricks.sliding_window_view(samples,512)[::80]
    mag=np.log1p(3*np.abs(np.fft.rfft(frames*np.hanning(512))))
    flux=np.maximum(0,np.diff(mag,axis=0)).sum(axis=1)
    threshold=np.percentile(flux,72)
    strong=[i for i in range(6,len(flux)-6) if flux[i]==flux[i-6:i+7].max() and flux[i]>threshold]
    peaks=[(round(i*.005+.016,3),float(flux[i])) for i in strong]
    profile=read(ROOT/"assets"/"timing.json")
    sig=ahash(path)
    original=sig==profile["audio_hash"] and start==0 and abs(length-20.01)<.015
    if original:
        points=profile["seconds"]
        end=1200
    else:
        points=[0.]
        for t,power in sorted(peaks,key=lambda v:-v[1]):
            x=t/length
            gap=1.02-.80*x
            if t>=min(length*.2,1.15) and length-t>=min(1.4,length*.2) and min(abs(t-q) for q in points)>=gap:
                points.append(t)
            if len(points)>=min(59,round(length*2)-1): break
        points.sort()
        require(len(points)>=2,"Too few clear attacks. Ask for another excerpt or supply manually verified cue points.")
        end=round(length*FPS)
    return dict(start=start,length=length,seconds=points,end=end,audio_hash=sig,profile="shunde" if original else "custom",peaks=peaks,copy=audio["codec_name"]=="aac" and start==0 and abs(length-duration)<.001 and abs(float(audio.get("start_time",0)))<.001)

def init(a):
    src=Path(a.audio).resolve() if a.audio else (ROOT/"assets/default.m4a")
    require(src.is_file(),"Default audio unavailable. Ask for a local music or video file.")
    m=music(src,a.start,a.length)
    require(src.suffix.lower() in ".mp3 .mp4 .m4a .wav .aac .flac .ogg .webm .mov .mkv .opus".split(),"Unsupported extension")
    a.project.mkdir(parents=True,exist_ok=False)
    (a.project/"plates").mkdir()
    name="input"+src.suffix.lower()
    shutil.copyfile(src,a.project/name)
    shots=[]
    for i in range(len(m["seconds"])-1):
        shots.append(dict(cn=a.city if i==0 else "",en="",action="",effect="river" if i==0 else "gleam",image=f"plates/{i+1:02d}.png",apex=4/9,zoom=1,dark=False))
    save(a.project/"project.json",dict(city=a.city,audio=name,music=m,sources=[],shots=shots))
    print(len(shots),"unique images + opening repeated",m["profile"])

def picture(path):
    with Image.open(path) as raw:
        im=ImageOps.exif_transpose(raw).convert("RGB")
    require(im.width>=1280 and im.height>=720 and 1.69<im.width/im.height<1.86,"Need sharp landscape image >=1280x720: "+path.name)
    return im

def detect(im,guess):
    # Estimate edge on five vertical scan strips. Confidence is a hint, never evidence of geography.
    v=np.asarray(im.resize((640,360)),dtype=float)
    edges=[]
    for x in [-.8,-.4,0,.4,.8]:
        j=round(320*(1+x))
        y=round(360*(guess+.222*x*x+.019*x**4))
        d=np.abs(v[2:,j-7:j+8]-v[:-2,j-7:j+8]).mean(axis=(1,2))
        lo=max(0,y-29)
        k=int(np.argmax(d[lo:y+29]))+lo
        edges.append([round((k+1)/360,5),round(float(d[k]),1)])
    return edges

def position(s):
    apex=float(s.get("apex",4/9))
    zoom=float(s.get("zoom",1))
    require(.18<apex<.73 and 1<=zoom<=1.65,"Bad apex or zoom")
    top=4/9-zoom*apex
    require(top<=.085 and top+zoom>=.995,"Reframe image or increase zoom to avoid missing edges")
    return zoom,top

def fingerprint(root):
    p=read(root/"project.json")
    h=hashlib.sha256((root/"project.json").read_bytes())
    for f in [p["audio"]]+[s["image"] for s in p["shots"]]:
        with local(root,f).open("rb") as stream:
            for buf in iter(lambda:stream.read(1048576),b""):h.update(buf)
    for font in typography.locate(): h.update(hashlib.sha256(Path(font).read_bytes()).digest())
    for f in sorted((ROOT/"scripts").glob("*")):
        if f.suffix in [".py",".frag"]:h.update(f.read_bytes())
    return h.hexdigest()

def check(root):
    p=read(root/"project.json")
    m=p["music"]
    cuts=[round(t*FPS) for t in m["seconds"]]+[m["end"]]
    require(cuts[0]==0 and min(np.diff(cuts))>=6 and len(cuts)==len(p["shots"])+2,"Timing and storyboard mismatch")
    require(abs(m["length"]-cuts[-1]/60)<.02 and len(cuts)>=3,"Duration mismatch")
    require(ahash(local(root,p["audio"]))==m["audio_hash"],"Audio changed. Analyze a new project.")
    require(p["sources"] and all(str(x).startswith("https://") for x in p["sources"]),"Add verified source links")
    seen=set()
    for i,s in enumerate(p["shots"]):
        require(s["cn"].strip() and s["en"].strip() and s["action"].strip() and s["effect"] in EFFECTS,"Incomplete shot "+str(i+1))
        position(s)
        typography.label(s,i==0)
        file=local(root,s["image"])
        sig=hashlib.sha256(file.read_bytes()).digest()
        require(sig not in seen,"Duplicate plate: "+str(i+1))
        seen.add(sig)
    return p,cuts

def gpu():
    import moderngl as gl
    try: return gl.create_standalone_context(require=330)
    except Exception: return gl.create_standalone_context(require=330,backend="egl")

class Movie:
    def __init__(self,folder,p,cuts,engine,size):
        self.size=size
        self.folder,self.p,self.cuts=folder,p,cuts
        self.shots=p["shots"]+p["shots"][:1]
        self.current=-1
        self.ts=[]
        self.ctx=None
        if engine=="gl":
            import moderngl as gl
            self.ctx=gpu()
            print("GL",self.ctx.info["GL_RENDERER"])
            self.fbo=self.ctx.simple_framebuffer(size,components=3)
            self.fbo.use()
            self.prog=self.ctx.program(vertex_shader="""#version 330
out vec2 uv;
void main(){uv=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?1.:0.);uv.y*=2.;gl_Position=vec4(uv*2.-1.,0.,1.);}""",fragment_shader=(ROOT/"scripts/scene.frag").read_text(encoding="utf8"))
            self.vao=self.ctx.vertex_array(self.prog,[])
            self.prog["pic"]=0
            self.prog["letters"]=1

    def prepare(self,i):
        self.current=i
        s=self.shots[i]
        im=picture(local(self.folder,s["image"]))
        self.z,self.y=position(s)
        self.x=(1-self.z)*(1 if s.get("align")=="right" else .5)
        self.dark=bool(s.get("dark"))
        self.mask=typography.label(s,i in (0,len(self.shots)-1)).resize((840,288),Image.Resampling.LANCZOS).filter(ImageFilter.MaxFilter(3))
        self.shadow=self.mask.filter(ImageFilter.GaussianBlur(4))
        if self.ctx:
            for t in self.ts:t.release()
            self.ts=[]
            for j,img in enumerate([im,Image.merge("LA",(self.mask,self.shadow))]):
                tex=self.ctx.texture(img.size,3-j,img.tobytes(),alignment=1)
                tex.repeat_x=tex.repeat_y=False
                tex.use(j)
                self.ts.append(tex)
            for k,v in dict(zoom=self.z,top=self.y,left=self.x,dark=self.dark,id=EFFECTS.index(s["effect"])+1).items():
                self.prog[k]=v
        else:
            W,H=self.size
            self.im=im.resize((round(W*self.z),round(H*self.z)),Image.Resampling.LANCZOS)
            if self.y>0:
                n=round(H*self.y)
                ext=Image.new("RGB",(self.im.width,n+self.im.height))
                ext.paste(self.im,(0,n))
                ext.paste(ImageOps.flip(self.im.crop((0,0,self.im.width,n))))
                self.im=ext
                self.y=0

    def frame(self,n):
        import bisect
        i=bisect.bisect_right(self.cuts,n)-1
        if i!=self.current:self.prepare(i)
        a,b=self.cuts[i:i+2]
        t=(n-self.cuts[-1]+1 if i==len(self.shots)-1 else n)/60
        q=(n-a)/(b-a-1)
        if self.ctx:
            self.prog["p"]=q
            self.prog["t"]=t
            self.vao.render(vertices=3)
            return self.fbo.read(components=3,alignment=1)
        W,H=self.size
        z=1+.025*(1-math.cos(t*2)) if i in (0,len(self.shots)-1) else 1+.032*q
        x,y=-W*self.x+W*.5*(1-1/z),-H*self.y+H*4/9*(1-1/z)
        im=self.im.resize((W,H),Image.Resampling.BICUBIC,box=(x,y,min(self.im.width,x+W/z),min(self.im.height,y+H/z)))
        size=(int(W*840/1920),int(H*288/1080))
        xy=((W-size[0])//2,int(H*.265-size[1]/2))
        im.paste("white" if self.dark else "black",xy,self.shadow.resize(size))
        im.paste("#102222" if self.dark else "#fffaf0",xy,self.mask.resize(size))
        return im.tobytes()

def version(folder,kind):
    d=folder/(kind+"-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    d.mkdir()
    return d

def review_key(ident,engine,name):
    return hashlib.sha256((ident+engine+name).encode()).hexdigest()

def active(root,name):
    latest=max((p.name for p in root.glob("review-*") if (p/"seal.json").is_file()),default=None)
    require(latest==name,"Use the latest completed review")
    seal=read(local(root,name+"/seal.json"))
    require(seal["key"]==review_key(fingerprint(root),seal["engine"],name),"Stale project")
    require(seal["page"]==hashlib.sha256(local(root,name+"/index.html").read_bytes()).hexdigest(),"Review page changed")
    return seal

def review(a):
    root=a.project
    p,cuts=check(root)
    ident=fingerprint(root)
    dest=version(root,"review")
    key=review_key(ident,a.engine,dest.name)
    movie=Movie(root,p,cuts,a.engine,(960,540))
    line=" ".join(f"{i},{540*(.444444+.222*(i/480-1)**2+.019*(i/480-1)**4):.1f}" for i in range(0,961,4))
    page="""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>CityArc Studio · 分镜审阅</title><style>body{background:#f5f3ea;color:#113e35;font:16px/1.65 system-ui;margin:4%}main{display:grid;grid-template-columns:1fr 1fr;gap:20px}article{background:white;padding:12px}h1{font-family:serif}b{color:#a24121}nav{background:#113e35;color:white;padding:12px;position:sticky;top:0;z-index:1}figure{margin:0;position:relative}img,svg{width:100%;display:block}svg{display:none;position:absolute;inset:0}body:has(#arc:checked) svg{display:block}body:has(#one:checked) main{display:block}small{color:#526965}article{margin-top:12px}@media(max-width:800px){main{display:block}}</style>"""
    page+=f'<h1>{escape(p["city"])}的弧度</h1>AI 静态分镜 · {len(movie.shots)} 镜 · {cuts[-1]/60:.2f} 秒 · {a.engine.upper()} · {key[:12]}<p>以下为拟制作动作。青线是目标弧形，字幕与取景来自渲染器。</p><nav><label><input id=arc type=checkbox>参考弧线</label>　<label><input id=one type=checkbox>单列大图</label></nav><main>'
    metrics=[]
    for i,s in enumerate(movie.shots):
        img=Image.frombytes("RGB",movie.size,movie.frame((cuts[i]+cuts[i+1])//2))
        buf=io.BytesIO()
        img.save(buf,"JPEG",quality=93)
        uri=base64.b64encode(buf.getvalue()).decode()
        page+=f'<article><figure><img alt="{i+1}" src="data:image/jpeg;base64,{uri}"><svg viewBox="0 0 960 540"><polyline points="{line}" fill="none" stroke="#32ffed" stroke-width="2" stroke-dasharray="9 4"/></svg></figure><b>{i+1:02}　{escape(s["cn"])}</b>　{escape(s["en"])}<br><small>{cuts[i]/60:.3f} – {cuts[i+1]/60:.3f} 秒 · {cuts[i+1]-cuts[i]} 帧</small><br>{escape(s["action"])}</article>'
        edges=detect(img,4/9)
        metrics.append(dict(shot=i+1,edge=edges,inspect=abs(edges[2][0]-4/9)*1080>5 or edges[2][1]<12))
    (dest/"index.html").write_text(page+"</main></html>",encoding="utf8")
    save(dest/"edges.json",metrics)
    require(ident==fingerprint(root),"Files changed during proof")
    save(dest/"seal.json",dict(key=key,engine=a.engine,page=hashlib.sha256((dest/"index.html").read_bytes()).hexdigest()))
    print(dest,key[:12],"inspect", [e["shot"] for e in metrics if e["inspect"]])

def approve(a):
    root=a.project
    seal=active(root,a.review)
    require(a.confirm==seal["key"][:12],"Review stale or wrong confirmation")
    if not (root/a.review/"approved.json").exists(): save(root/a.review/"approved.json",seal)

def audit(file,cuts,m,src):
    video,audio=info(file)[:2]
    require((video["width"],video["height"])==SIZE and video["r_frame_rate"]=="60/1","Wrong output format")
    require(abs(float(video["start_time"])-float(audio["start_time"]))<=1/60,"AV start mismatch")
    require(abs(float(audio["duration"])-m["length"])<.04,"Audio duration mismatch")
    same=ahash(file)==m["audio_hash"]
    require(not m["copy"] or same,"Original AAC changed")
    data=cmd("ffmpeg","-v","error","-xerror","-i",file,"-vf","scale=128:72,format=gray","-f","rawvideo","-")
    frames=np.frombuffer(data,np.uint8).reshape(-1,9216)
    require(len(frames)==cuts[-1],"Frame count mismatch")
    d=np.abs(np.diff(frames.astype(np.int16),axis=0)).mean(axis=1)
    found=sorted((np.argsort(-d)[:len(cuts)-2]+1).tolist())
    missing=sorted(set(cuts[1:-1])-set(found))
    error=max(abs(n/60-t) for n,t in zip(cuts,m["seconds"]))
    mins=float(frames.mean(axis=1).min())
    loop=float(np.abs(frames[0].astype(float)-frames[-1]).mean())
    freezes=[i+1 for i,(a,b) in enumerate(zip(cuts,cuts[1:])) if d[a:b-1].max()<.02]
    return dict(frames=len(frames),cut_frames=found,unverified=missing,max_grid_error_ms=round(error*1000,3),
                audio_copy=same,min_luma=mins,loop_difference=loop,static=freezes,
                passed=not missing and error<=1/60 and mins>5 and loop<8 and not freezes)

def render(a):
    root=a.project
    seal=read(local(root,a.review+"/approved.json"))
    require(seal==active(root,a.review),"Make a fresh approved review")
    p,cuts=check(root)
    m=p["music"]
    src=local(root,p["audio"])
    dest=version(root,"render")
    movie=Movie(root,p,cuts,seal["engine"],SIZE)
    file=dest/"candidate.mp4"
    # Encoder adapted from CityArc contributors (MIT), see THIRD_PARTY_LICENSES.txt.
    args=["ffmpeg","-v","error","-nostdin","-n","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r","60","-i","pipe:0"]
    if not m["copy"]:args+=["-ss",str(m["start"]),"-t",str(m["length"])]
    args+=["-protocol_whitelist","file,pipe","-i",str(src),"-map","0:v:0","-map","1:a:0","-map_metadata","-1","-map_chapters","-1",
           "-c:v","libx264","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709",
           "-preset","fast","-crf","17","-threads","10","-video_track_timescale","60000","-bf","0","-maxrate","42M","-bufsize","85M"]
    args+=(["-c:a","copy"] if m["copy"] else ["-c:a","aac","-b:a","256k"])
    with subprocess.Popen(args+["-movflags","+faststart",str(file)],stdin=subprocess.PIPE) as proc:
        for n in range(cuts[-1]):
            if n in cuts: print("frame",n,flush=True)
            proc.stdin.write(movie.frame(n))
        proc.stdin.close()
        require(proc.wait()==0,"Encoding failed")
    report=audit(file,cuts,m,src)
    report.update(engine=seal["engine"],review=a.review)
    save(dest/"report.json",report)
    print(dest,report)
    require(report["passed"] and seal==active(root,a.review),"Manual review required. Do not deliver candidate.")
    file.rename(dest/"film.mp4")

def main():
    cli=argparse.ArgumentParser()
    sub=cli.add_subparsers(dest="mode",required=True)
    for name in ("doctor","init","scan","review","approve","render"):
        s=sub.add_parser(name)
        if name!="doctor":s.add_argument("project",type=Path)
        if name=="init":
            s.add_argument("city")
            s.add_argument("--audio")
            s.add_argument("--start",type=float,default=0.)
            s.add_argument("--length",type=float)
        if name=="review":s.add_argument("--engine",choices=["gl","cpu"],default="gl")
        if name in ["approve","render"]:s.add_argument("review")
        if name=="approve":s.add_argument("--confirm",required=True)
    a=cli.parse_args()
    if a.mode=="doctor":
        print(sys.version,typography.locate())
        require(shutil.which("ffprobe") and b"libx264" in cmd("ffmpeg","-v","error","-encoders"),"Need ffprobe and libx264")
        try: print(gpu().info["GL_RENDERER"])
        except Exception as e:print("GL unavailable. CPU simplified motion only:",e)
        return
    a.project=a.project.resolve()
    if a.mode=="scan":
        for i,s in enumerate(read(a.project/"project.json")["shots"]):
            if not (a.project/s["image"]).is_file():print(i+1,"missing");continue
            im=picture(local(a.project,s["image"]))
            print(i+1,detect(im,float(s.get("apex",4/9))))
        return
    if hasattr(a,"review"):require(re.fullmatch("review-[0-9-]+",a.review),"Invalid review name")
    dict(init=init,review=review,approve=approve,render=render)[a.mode](a)
if __name__=="__main__":main()
