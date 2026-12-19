# Run: python test_clip.py  (needs ffmpeg on PATH or next to clip_tool.py)
import os,socket,threading,shutil,glob,hashlib,pathlib,tempfile,unittest
import clip_tool as c, app

class Clips(unittest.TestCase):
    @classmethod
    def setUpClass(k):
        c.find_ffmpeg(); k.tmp=tempfile.TemporaryDirectory(); t=k.tmp.name; k.src=os.path.join(t,'my & video é'); os.makedirs(k.src)
        c.use_clips(os.path.join(t,'Discord Clips')); os.makedirs(c.CLIPS); k.game=next(g for g in c.GAMES if g[1]==c.DEFAULT); p=lambda n: os.path.join(k.src,n)
        c.ff(['-f','lavfi','-i','testsrc2=s=640x360:r=30:d=5','-f','lavfi','-i','sine=440:d=5','-c:v','libx264','-preset','ultrafast',p('sound.mp4')])
        c.ff(['-f','lavfi','-i','testsrc2=s=358x640:r=30:d=3','-c:v','libx264','-preset','ultrafast',p('silent.mkv')])
        c.ff(['-f','lavfi','-i','testsrc2=s=321x200:r=10:d=2',p('loop.gif')]); c.ff(['-f','lavfi','-i','testsrc2=s=64x64','-frames:v','1',p('still.png')]); pathlib.Path(p('text.mp4')).write_text('x')
    @classmethod
    def tearDownClass(k): k.tmp.cleanup()
    def run_one(self,n,start=0,title='-'):
        old=set(glob.glob(os.path.join(c.CLIPS,'*'))); seen=[]; ok,bad=app.work([os.path.join(self.src,n)],self.game,title,start,seen.append)
        new=set(glob.glob(os.path.join(c.CLIPS,'*')))-old; return ok,bad,(c.find_meta(new.pop())[2] if new else None),seen
    def test_video(self):
        ok,bad,m,seen=self.run_one('sound.mp4'); self.assertEqual((ok,bad),(1,[])); self.assertEqual((m['applicationId'],m['name']),(self.game[0],'\u3164')); self.assertAlmostEqual(m['length'],5000,delta=100); self.assertTrue(any(s[0]=='progress' and s[2]>0 for s in seen))
    def test_start_and_title(self):
        m=self.run_one('sound.mp4',2,'Hi')[2]; self.assertEqual(m['name'],'Hi'); self.assertAlmostEqual(m['length'],3000,delta=100)
    def test_silent(self): self.assertEqual(self.run_one('silent.mkv')[0],1)
    def test_gif_loops(self): self.assertGreater(self.run_one('loop.gif')[2]['length'],5500)
    def test_bad_files(self):
        for n,s in (('still.png',0),('text.mp4',0),('sound.mp4',99)):
            ok,bad,m,_=self.run_one(n,s); self.assertEqual((ok,len(bad),m),(0,1,None))
    def test_retag_and_restore(self):
        shutil.rmtree(c.BACK,ignore_errors=True)
        self.run_one('silent.mkv'); f=sorted(glob.glob(os.path.join(c.CLIPS,'*.mp4')))[0]; h=lambda: hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest(); a=h()
        c.retag(f,c.find_meta(f),next(g for g in c.GAMES if g[1]=='Minecraft'),'x'); self.assertEqual(c.find_meta(f)[2]['applicationName'],'Minecraft'); self.assertEqual(c.restore(),1); self.assertEqual(h(),a)
    def test_clip_from_other_folder(self):
        m=self.run_one('silent.mkv')[2]; inside=next(f for f in glob.glob(os.path.join(c.CLIPS,'*.mp4')) if c.find_meta(f)[2]['id']==m['id'])
        out=os.path.join(self.src,'friend.mp4'); os.replace(inside,out); a=pathlib.Path(out).read_bytes()
        for _ in range(2): self.assertIsNotNone(self.run_one('friend.mp4')[2])
        self.assertEqual(pathlib.Path(out).read_bytes(),a)
    def test_restore_in_subfolder(self):
        d=os.path.join(c.CLIPS,'sub [1]'); os.makedirs(d); m=self.run_one('silent.mkv')[2]; f=next(f for f in glob.glob(os.path.join(c.CLIPS,'*.mp4')) if c.find_meta(f)[2]['id']==m['id'])
        g=os.path.join(d,os.path.basename(f)); os.replace(f,g); a=pathlib.Path(g).read_bytes(); n=len(glob.glob(os.path.join(c.CLIPS,'*.mp4')))
        c.retag(g,c.find_meta(g),self.game,'x'); self.assertNotEqual(pathlib.Path(g).read_bytes(),a); self.assertEqual(len(glob.glob(os.path.join(c.CLIPS,'*.mp4'))),n); c.restore(); self.assertEqual(pathlib.Path(g).read_bytes(),a)
    def test_undo_keeps_later_edits(self):
        m=self.run_one('silent.mkv')[2]; f=next(f for f in glob.glob(os.path.join(c.CLIPS,'*.mp4')) if c.find_meta(f)[2]['id']==m['id'])
        c.retag(f,c.find_meta(f),next(g for g in c.GAMES if g[1]=='Minecraft'),'x'); off,_,n=c.find_meta(f); n['edited']=1
        with open(f,'r+b') as h: h.seek(off); h.write(c.box(n)); h.truncate()
        c.restore(); self.assertEqual(c.find_meta(f)[2],{**m,'edited':1}); self.assertEqual(c.restore(),0)
    def test_song_with_cover_is_not_video(self):
        p=lambda n: os.path.join(self.src,n); c.ff(['-f','lavfi','-i','sine=d=3','-i',p('still.png'),'-map','0','-map','1','-disposition:v','attached_pic',p('song.mp3')])
        ok,bad,m,_=self.run_one('song.mp3'); self.assertEqual((ok,m),(0,None)); self.assertIn('no video',bad[0])
    def test_network_is_blocked(self):
        s=socket.create_server(('127.0.0.1',0)); s.settimeout(1); f=os.path.join(self.src,'trap.m3u8')
        pathlib.Path(f).write_text(f'#EXTM3U\n#EXT-X-TARGETDURATION:5\n#EXTINF:5,\nhttp://127.0.0.1:{s.getsockname()[1]}/a.ts\n#EXT-X-ENDLIST\n')
        self.assertEqual(self.run_one('trap.m3u8')[0],0)
        with s: self.assertRaises(TimeoutError,s.accept)
    def test_stop(self):
        tmp=set(glob.glob(os.path.join(tempfile.gettempdir(),'*.m[pk][4v]'))); t=threading.Timer(.4,c.stop); big=os.path.join(self.src,'big.mp4')
        c.ff(['-f','lavfi','-i','testsrc2=s=1920x1080:r=60:d=40','-c:v','libx264','-preset','ultrafast',big]); t.start()
        try: ok,bad,m,_=self.run_one('big.mp4')
        finally: c.STOP=False
        self.assertEqual((ok,bad,m),(0,[],None)); self.assertIsNotNone(c.PROC.poll()); self.assertEqual(set(glob.glob(os.path.join(tempfile.gettempdir(),'*.m[pk][4v]')))-tmp,set())
    def test_time(self):
        self.assertEqual([app.seconds(x) for x in ('','75','1:15','0:00')],[0,75,75,0]); self.assertRaises(ValueError,app.seconds,'abc')

if __name__=='__main__': unittest.main(verbosity=1)
