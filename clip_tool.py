# Turns any video into a Discord clip tagged with a game. Given a Discord clip, it only changes the tag.
import math,sys,os,re,json,struct,subprocess,uuid,time,base64,tempfile,argparse,shutil,glob,collections
HERE=os.path.dirname(os.path.abspath(__file__)); APP=os.path.join(os.environ.get('APPDATA',HERE),'DiscordWidgetClips') if getattr(sys,'frozen',False) else HERE
SET=os.path.join(APP,'settings.json'); FFMPEG='ffmpeg'
CLIPS=BACK=''
PROC=None; STOP=False; LOCAL=['-protocol_whitelist','file']  # LOCAL: input files may not make ffmpeg open network addresses
UID=bytes.fromhex('a1c8529933464db888f083f57a75a5ef')
CFG=json.load(open(os.path.join(HERE,'games.json'),encoding='utf8')); GAMES=CFG['games']; FAV=CFG['favorites']
DEFAULT='Exit'  # this game has no icon or cover on Discord

def videos_dir():
    try:
        import winreg
        k=winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders')
        return os.path.expandvars(winreg.QueryValueEx(k,'My Video')[0])
    except OSError: return os.path.join(os.path.expanduser('~'),'Videos')

def use_clips(path,save=False):
    global CLIPS,BACK
    CLIPS=os.path.abspath(path); BACK=CLIPS+' - tag backup'
    if save:
        os.makedirs(APP,exist_ok=True); json.dump({'clips':CLIPS},open(SET,'w',encoding='utf8'),ensure_ascii=False)

def find_clips():
    # clips folder: from settings.json, then the Videos folder
    c=''
    try: c=json.load(open(SET,encoding='utf8')).get('clips','')
    except (OSError,ValueError): pass
    if not os.path.isdir(c): c=os.path.join(videos_dir(),'Discord Clips')
    if os.path.isdir(c): use_clips(c); return True
    return False

def setup():
    while not find_clips():
        print('Could not find your Discord clips folder. Discord shows it in Settings > Clips.')
        c=input('Paste its path: ').strip().strip('"')
        if os.path.isdir(c): use_clips(c,True)

def find_ffmpeg():
    global FFMPEG
    w=os.path.join(os.environ.get('LOCALAPPDATA',''),'Microsoft','WinGet','Packages')
    for p in [os.path.join(HERE,'ffmpeg.exe'),shutil.which('ffmpeg')]+glob.glob(os.path.join(w,'Gyan.FFmpeg*','*','bin','ffmpeg.exe')):
        if p and os.path.exists(p): FFMPEG=p; return
    raise ValueError('ffmpeg is missing. Install it with: winget install Gyan.FFmpeg')

def ff(args,total=0,progress=None):
    # runs ffmpeg without a console window, returns stdout
    global PROC
    if STOP: raise RuntimeError('stopped')
    cmd=[FFMPEG,'-v','error','-nostdin','-y']+(['-progress','pipe:1'] if progress else [])+args
    p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    PROC=p
    if STOP: p.kill()
    if progress:
        for l in p.stdout:
            m=re.match(rb'out_time_us=(\d+)',l)
            if m and total: progress(min(1,int(m[1])/1e6/total))
        out=b''
    else: out=p.stdout.read()
    p.stdout.close()
    if p.wait(): raise subprocess.CalledProcessError(p.returncode,'ffmpeg')
    return out

def stop():
    # called when the window closes: end the running conversion
    global STOP
    STOP=True
    if PROC and PROC.poll() is None: PROC.kill()

def probe(f):
    # duration in seconds (0 if unknown) and stream kinds
    t=subprocess.run([FFMPEG,'-hide_banner','-nostdin',*LOCAL,'-i',f],stdin=subprocess.DEVNULL,capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)).stderr.decode('utf8','replace')
    d=re.search(r'^  Duration: (\d+):(\d+):([\d.]+)',t,re.M)
    return (int(d[1])*3600+int(d[2])*60+float(d[3]) if d else 0),[k.lower() for k in re.findall(r'^  Stream #0:\d+.*?: (Video|Audio): (?!.*\(attached pic\))',t,re.M)]

def my_id():
    # your Discord user ID is in nearly every clip you recorded, so take the most common one
    c=collections.Counter()
    for f in sorted(glob.glob(os.path.join(CLIPS,'*.mp4')),key=os.path.getmtime)[-60:]:
        try: m=find_meta(f)
        except (OSError,ValueError): m=None
        if m: c.update(set(m[2].get('users',[])))
    return [c.most_common(1)[0][0]] if c else []

def restore():
    if not os.path.isdir(BACK): print('Nothing to restore.'); return 0
    done=0
    for t in glob.glob(os.path.join(glob.escape(BACK),'*.tail')):
        n,off=os.path.basename(t)[:-5].rsplit('@',1); f=next(iter(glob.glob(os.path.join(glob.escape(CLIPS),'**',glob.escape(n)),recursive=True)),None)
        if not f: print('file not found:',n); continue
        m=find_meta(f)
        if not m or m[0]!=int(off): print('file has changed, skipping:',n); continue
        st=os.stat(f)
        with open(t,'rb') as h: raw=h.read()
        old=json.loads(raw[24:].decode('utf8')); cur=m[2]
        for k in ('applicationId','applicationName','name'):  # undo only what retag changed, keep later edits made in Discord
            if k in old: cur[k]=old[k]
            else: cur.pop(k,None)
        with open(f,'r+b') as h: h.seek(m[0]); h.write(raw if cur==old else box(cur)); h.truncate()
        os.utime(f,ns=(st.st_atime_ns,st.st_mtime_ns)); done+=1; print('restored:',n)
        if find_meta(f)[2]==cur: os.remove(t)
    return done

def title_of(t): return '\u3164' if t=='-' else t  # a minus means an invisible character

def find_meta(f):
    n=os.path.getsize(f)
    with open(f,'rb') as h:
        p=0
        while p+8<=n:
            h.seek(p); z,t=struct.unpack('>I4s',h.read(8))
            if z==1: z=struct.unpack('>Q',h.read(8))[0]
            if z<8: return None
            if t==b'uuid' and p+z==n:
                h.seek(p); b=h.read()
                return (p,b,json.loads(b[24:].decode('utf8'))) if b[8:24]==UID else None
            p+=z
    return None

def box(meta):
    j=json.dumps(meta,ensure_ascii=False,separators=(',',':')).encode('utf8')
    return struct.pack('>I4s',24+len(j),b'uuid')+UID+j

def pick(name=None):
    if name:
        for g in GAMES:
            if g[1].lower()==name.lower(): return g
        sys.exit('No such game: '+name)
    while True:
        print('\nWhich game is it?')
        for i,g in enumerate(FAV,1): print(f'  {i}. {g}'+(' (no icon, barely visible)' if g=='Exit' else ''))
        a=input('Number or name: ').strip()
        if a.isdigit() and 1<=int(a)<=len(FAV): return pick(FAV[int(a)-1])
        hit=sorted((g for g in GAMES if a and a.lower() in g[1].lower()),key=lambda g:(g[1].lower()!=a.lower(),len(g[1])))[:15]
        if not hit: print('Nothing found, try another spelling.'); continue
        for i,g in enumerate(hit,1): print(f'  {i}. {g[1]}')
        b=input('Number (Enter to search again): ').strip()
        if b.isdigit() and 1<=int(b)<=len(hit): return hit[int(b)-1]

def num(text,default):
    a=input(f'{text} [{default:g}]: ').strip().replace(',','.')
    try: return float(a) if a else default
    except ValueError: return default

def retag(f,m,game,title=''):
    if not (os.path.abspath(f).lower()+os.sep).startswith(os.path.join(CLIPS,'').lower()):
        # a clip from somewhere else: tag a copy inside the clips folder, leave the original alone
        n,x=os.path.splitext(os.path.basename(f)); d=os.path.join(CLIPS,n+x)
        if os.path.exists(d): d=os.path.join(CLIPS,f'{n}_{uuid.uuid4().hex[:8]}{x}')
        shutil.copy2(f,d); f=d; print('Copied to your Discord clips folder:',os.path.basename(d))
    off,old,o=m; os.makedirs(BACK,exist_ok=True)
    b=os.path.join(BACK,f'{os.path.basename(f)}@{off}.tail')
    if not os.path.exists(b):
        with open(b,'xb') as h: h.write(old)
    o['applicationId'],o['applicationName']=game
    if title: o['name']=title_of(title)
    st=os.stat(f)
    with open(f,'r+b') as h: h.seek(off); h.write(box(o)); h.truncate()
    os.utime(f,ns=(st.st_atime_ns,st.st_mtime_ns)); print('Tag changed:',game[1])

def is_anim(f):
    with open(f,'rb') as h: b=h.read(4096)
    return b[:4]==b'GIF8' or (b[:4]==b'RIFF' and b[8:12]==b'WEBP') or (b[:4]==b'\x89PNG')

def gif_to_video(f,tmp):
    # one lossless pass, then a whole number of repeats, so the loop has no jump
    one=tmp+'.one.mkv'; out=tmp+'.loop.mkv'; ok=False
    try:
        ff([*LOCAL,'-i',f,'-vf','format=rgba','-c:v','ffv1','-an',one])
        d=probe(one)[0]
        if d<0.1: raise ValueError('this is a still image with a single frame')
        n=max(1,math.ceil(6/d))
        fc=("color=black:s=1280x720:r=60[k];[0:v]split[a][b];[a]scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,gblur=sigma=30,eq=brightness=-0.12[bg];"
            "[b]scale=1280:720:force_original_aspect_ratio=decrease:flags=lanczos[fg];[k][bg]overlay=shortest=1[x];[x][fg]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]")
        ff(['-stream_loop',str(n-1),'-i',one,'-filter_complex',fc,'-map','[v]','-t',str(min(d*n,120)),'-c:v','libx264','-preset','ultrafast','-qp','0',out])
        ok=True; return out,min(d*n,120)
    finally:
        for x in (one,)+(() if ok else (out,)):
            if os.path.exists(x): os.remove(x)

def convert(f,game,title,start,dur,progress=None):
    if is_anim(f):
        tmp=os.path.join(tempfile.gettempdir(),str(uuid.uuid4())); v=None
        try:
            print('Animated image, looping it...'); v,d=gif_to_video(f,tmp); return convert(v,game,title,0,d,progress)
        finally:
            if v and os.path.exists(v): os.remove(v)
    total,kinds=probe(f)
    if 'video' not in kinds: raise ValueError('the file has no video')
    if not total: raise ValueError('could not read the length of this video')
    if start is None and total<=120: start,dur=0,dur or total
    if start is None:
        print(f'The video is longer than 2 minutes ({total:.0f} s), so pick a part of it.'); start=num('Start at second',0); dur=num('Length in seconds (up to 120)',min(30,total-start))
    start=max(0,min(start,total-1)); dur=max(1,min(dur or 30,120,total-start))
    cid=str(uuid.uuid4()); safe=''.join(c if c.isascii() and c.isalnum() else '_' for c in game[1])[:20]
    out=os.path.join(CLIPS,f'{safe}_{cid}.mp4'); tmp=os.path.join(tempfile.gettempdir(),cid+'.mp4')
    try:
        a='0:a:0' if 'audio' in kinds else '1:a:0'
        cmd=['-ss',str(start),*LOCAL,'-i',f,'-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t',str(dur),'-map','0:V:0','-map',a,'-map',a,'-map',a,
         '-vf',"scale='min(1920,iw)':'min(1080,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1",'-fpsmax','60','-c:v','libx264','-preset','fast','-crf','19','-profile:v','high','-pix_fmt','yuv420p',
         '-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-map_metadata','-1','-movflags','+faststart']
        for i,n in enumerate(('0:all','0:application','0:all_copy')): cmd+=[f'-metadata:s:a:{i}',f'handler_name={n}']
        print('Converting...'); ff(cmd+[tmp],dur,progress)
        real=probe(tmp)[0]
        jpg=ff(['-ss',str(real/3),'-i',tmp,'-frames:v','1','-vf','scale=512:-2','-f','image2pipe','-c:v','mjpeg','-q:v','5','-'])
        ms=round(real*1000); now=int(time.time()*1000)
        meta={'id':cid,'version':6,'applicationName':game[1],'applicationId':game[0],'name':title,'users':my_id(),'length':ms,'thumbnail':'data:image/jpeg;base64,'+base64.b64encode(jpg).decode(),
         'createdAt':now,'clipMethod':'manual','type':'clip','syncTimestamp':now,'editMetadata':{'start':0,'end':ms/1000,'voiceAudio':True,'applicationAudio':True,'soundboardAudio':True,'crop':{'preset':'original'}},
         'decision':{'signal':{'type':'manual'},'timestamp':ms},'isCandidate':False,'isPosted':False,'originalStartMs':0,'originalEndMs':ms,'timeline':[],'tracks':[]}
        with open(tmp,'ab') as h: h.write(box(meta))
        if not find_meta(tmp): raise ValueError('the tag was not written')
        shutil.move(tmp,out); print('Done:',os.path.basename(out))
        return out
    finally:
        if os.path.exists(tmp): os.remove(tmp)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('files',nargs='*'); ap.add_argument('--game'); ap.add_argument('--title'); ap.add_argument('--start',type=float); ap.add_argument('--dur',type=float); ap.add_argument('--ask',action='store_true'); ap.add_argument('--restore',action='store_true')
    a=ap.parse_args(); setup()
    if a.restore: return restore()
    if not a.ask: a.game=a.game or DEFAULT; a.title='-' if a.title is None else a.title  # default: no icon and no title
    if not a.files: a.files=[input('Drag a video here and press Enter: ').strip().strip('"')]
    for f in a.files:
        print('\n===',os.path.basename(f))
        try:
            m=find_meta(f); g=pick(a.game)
            if m:
                retag(f,m,g,a.title if a.title is not None else input('Title (Enter to keep, minus for none): ').strip()); continue
            find_ffmpeg()
            t=a.title if a.title is not None else input('Clip title (minus for none): ').strip()
            convert(f,g,title_of(t) or os.path.splitext(os.path.basename(f))[0],a.start,a.dur)
        except subprocess.CalledProcessError as e: print('Failed: ffmpeg could not process this file.')
        except Exception as e: print('Failed:',e)
    print('\nNow quit Discord completely (tray icon > Quit Discord) and open it again.')
if __name__=='__main__': main()
