"""Synthetic tests for Coyote Photos, with no network or third-party sample data."""
from pathlib import Path
import json
import random
import subprocess
import sys
import tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageStat
import correcao_convencional as p

script = Path(__file__).with_name("correcao_convencional.py")
passed = []


def call(src,dst,*args,fail=False):
    run = subprocess.run([sys.executable, str(script), str(src), str(dst), *args],
                         capture_output=True, text=True, encoding="utf-8",errors="replace")
    if fail:
        if not run.returncode or "error:" not in run.stderr:
            raise AssertionError("Invalid options were not rejected correctly")
        return
    if run.returncode:
        raise RuntimeError(run.stderr)
    return json.loads(dst.with_suffix(".report.json").read_text(encoding="utf-8"))


def check(label,valid):
    if not valid:
        raise AssertionError(label)
    passed.append(label)


def main():
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        rng=random.Random(2105)
        im=Image.new('L',(192,120)); im.putdata([int(47+rng.gauss(0,6)) for _ in range(192*120)])
        im.save(d/'noise.png')
        r=call(d/'noise.png',d/'night.png','--detail','night','--manual')
        ratio=ImageStat.Stat(Image.open(d/'night.png')).stddev[0]/ImageStat.Stat(im).stddev[0]
        print("gray noise remaining",ratio)
        check('gray reduction',ratio<.86 and r['detail']['profile']=='night')
        rgb=Image.new('RGB',im.size)
        rgb.putdata([(51+2*x,51-x,51) for x in [rng.randrange(-6,7) for _ in range(192*120)]])
        rgb.save(d/'rgb.png')
        r=call(d/'rgb.png',d/'noisecolor.png','--manual','--detail','night')
        ratio=ImageStat.Stat(Image.open(d/'noisecolor.png')).stddev[0]/ImageStat.Stat(rgb).stddev[0]
        print('color noise remaining',ratio)
        check('chroma',ratio<.75 and r['detail']['chroma_residual_p75']>0)
        for i,args in enumerate([['--detail','night','--sharpen','.3'],['--tone-only-region','.2','.1','.1','.3'],['--detail','auto','--denoise','.1']]):
         call(d/'noise.png',d/('error%d.png'%i),*args,fail=True)
         check('reject'+str(i),True)
        call(d/'noise.png',d/'tone.png','--detail','off')
        r=call(d/'noise.png',d/'tone2.png','--tone-only-region','0','0','0.5','1','--detail','night')
        box=(0,0,96,120)
        check('tone',r['tone_only_pre_resize_verified'] and Image.open(d/'tone.png').crop(box).tobytes()==Image.open(d/'tone2.png').crop(box).tobytes())
        check('auto mode',r['detail']['profile']=='night')
        r=call(d/'noise.png',d/'both.png','--tone-only-region','0','0','0.5','1','--protect-region','.25','.2','.75','.8','--detail','night')
        check('priority',r['protected_export_verified'] and r['tone_only_pre_resize_verified'])
        r=call(d/'noise.png',d/'man.png','--manual','--sharpen','0.4','--tone-only-region','0','0','.5','1')
        check('manual texture protected',Image.open(d/'man.png').crop(box).tobytes()==im.crop(box).tobytes())
        im=Image.new('L',(160,120),60)
        ImageDraw.Draw(im).rectangle((80,0,159,119),fill=160)
        a=im.filter(ImageFilter.GaussianBlur(1.6))
        b=p.detail_tile(a, .94,0,0,True)
        edge=lambda c:c.getpixel((81,55))-c.getpixel((78,55))
        print("edge",edge(a),edge(b))
        check("soft edge",edge(b)>edge(a))
        check("halo",b.getextrema()==a.getextrema())
        check("constant",p.detail_tile(im,.94,0,0,True).tobytes()==im.tobytes())
        im=Image.new("L",(826,800))
        im.putdata([rng.randrange(45,95) for _ in range(826*800)])
        out,r=p.refine_detail(im,im,p.analyze(im),'equilibrado','night')
        block=p.detail_tile(im,.94,r['residual_p75'],0,True)
        check("tile continuity",out.tobytes()==block.tobytes())
        check("tiny",p.refine_detail(a.resize((7,7)),a.resize((7,7)),p.analyze(a),"intenso","auto")[1]["profile"]=="off")
        print('TOTAL',len(passed))


if __name__ == "__main__":
    main()
