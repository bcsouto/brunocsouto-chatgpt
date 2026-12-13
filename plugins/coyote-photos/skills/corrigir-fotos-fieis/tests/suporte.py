import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops

S=Path(__file__).resolve().parents[1]/"scripts"
sys.path.insert(0,str(S))


class Case(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root=Path(t.name)
        self.src=self.root/"source.png"
        im=Image.new("RGB",(128,96),(65,70,72))
        dr=ImageDraw.Draw(im)
        for i in range(16):
            dr.rectangle((i*8,0,i*8+7,61),fill=(40+i*11,45+i*10,37+i*10))
        im.save(self.src)
        self.im=im

    def run_cli(self,name,*args,fail=False):
        out=self.root/(name+".png")
        proc=subprocess.run([sys.executable,str(S/"correcao_convencional.py"),str(self.src),str(out),*args],
                            stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        if fail:
            self.assertNotEqual(proc.returncode,0)
            self.assertIn(b"error:",proc.stderr)
            return
        self.assertEqual(proc.returncode,0,proc.stderr)
        with Image.open(out) as im:
            return im.copy(),json.loads(out.with_suffix(".report.json").read_text(encoding="utf8"))
