"""Offline smoke and regression tests. Uses bundled media offline."""
from pathlib import Path
import sys, unittest, tempfile, wave, re, json
ROOT=Path(__file__).resolve().parents[1]
SK=ROOT/'cityarc-studio'
sys.path.insert(0,str(SK/'scripts'))
import studio as s
from types import SimpleNamespace as Args

class Studio(unittest.TestCase):
    def test_included_audio(self):
        expected=s.read(SK/'assets/timing.json')['audio_hash']
        for media in [SK/'assets/default.m4a', ROOT/'examples/shunde/Shunde.mp4', ROOT/'examples/shunde/preview.mp4']:
            self.assertEqual(s.ahash(media),expected)
        self.assertEqual(s.music(SK/'assets/default.m4a',0,None)['profile'],'shunde')
    def test_metadata(self):
        front=(SK/'SKILL.md').read_text('utf8').split('---')[1]
        rows=dict(x.split(': ',1) for x in front.strip().splitlines())
        self.assertEqual(list(rows),['name','description'])
        self.assertRegex(rows['name'],r'^[a-z0-9-]{1,64}$')
        self.assertEqual(rows['name'],SK.name)
        self.assertTrue(10<len(rows['description'])<=1024)
        self.assertFalse(re.search(r'[<>]|: | #',rows['description']))
        for file in re.findall(r'\]\((references/[^)]+)\)',(SK/'SKILL.md').read_text('utf8')):
            self.assertTrue((SK/file).is_file())
        for line in (SK/'agents/openai.yaml').read_text('utf8').splitlines()[1:]:
            self.assertIsInstance(json.loads(line.split(': ',1)[1]),str)
    def test_cuts(self):
        t=s.read(SK/'assets/timing.json')['seconds']
        self.assertEqual(len(t),39)
        self.assertEqual([round(x*60) for x in t]+[1200],[0,85,149,209,238,250,265,296,332,363,398,434,463,497,533,554,578,595,625,649,670,693,713,731,758,776,789,809,827,845,866,878,896,912,929,943,954,968,1073,1200])
    def test_music(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.wav'
            x=s.np.zeros(80000,dtype='<i2')
            def dump():
                with wave.open(str(p),'wb') as f:
                    f.setparams((1,2,16000,0,'NONE','NONE'))
                    f.writeframes(x.tobytes())
            dump()
            with self.assertRaises(ValueError):s.music(p,0,None)
            for n in (16000,34000,52000):x[n:n+50]=20000
            dump()
            m=s.music(p,0,None)
            self.assertEqual(m['profile'],'custom')
            self.assertGreater(len(m['seconds']),2)
            with self.assertRaises(ValueError):s.music(p,2,5)
    def test_paths(self):
        with self.assertRaises(ValueError):s.local(SK,'../README.md')
    def test_arc(self):
        im=s.Image.new('RGB',(640,360))
        im.paste('white',(0,160,640,360))
        self.assertLess(abs(s.detect(im,.444)[2][0]-4/9),.004)
        with self.assertRaises(ValueError):s.position({'apex':.05})
    def test_old_review(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for name in ["review-1","review-2"]:
                (root/name).mkdir()
                s.save(root/name/"seal.json",{})
            with self.assertRaisesRegex(ValueError,"latest"):s.active(root,"review-1")
            self.assertNotEqual(s.review_key("a","gl","1"),s.review_key("a","cpu","1"))
            self.assertNotEqual(s.review_key("a","gl","1"),s.review_key("a","gl","2"))
    def test_demo(self):
        data=s.read(ROOT/'examples/shunde/storyboard.json')
        self.assertEqual(len(data['shots']),38)
        for shot in data['shots']:
            s.position(shot)
            self.assertIn(shot['effect'],s.EFFECTS)
            self.assertTrue(shot['cn'] and shot['en'] and shot['action'])
if __name__=='__main__':unittest.main()
