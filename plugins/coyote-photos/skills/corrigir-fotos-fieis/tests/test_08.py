from suporte import Case,S,Image,ImageChops,ImageDraw,subprocess,sys,json
from contraluz import correct,verify
from diagnostico_regional import diagnose_regions
from avaliacao_regional import evaluate
from selecao_candidatos import rank

class Backlight(Case):
    def setUp(self):
        super().setUp()
        self.pic=Image.new("RGB",(128,96),(231,234,235))
        ImageDraw.Draw(self.pic).rectangle((16,12,111,83),fill=(45,37,32))
        self.pic.save(self.src)
        self.box=(16,12,112,84)
        self.reg=diagnose_regions(self.pic,{"F1":[self.box],"hair":[(16,12,112,26)],"F0":[(40,40,54,55)]})
    def test_pixel_limits(self):
        out=correct(self.pic,self.reg,"equilibrado")
        audit=verify(self.pic,out,self.reg)
        self.assertGreater(audit["peak"],5)
        self.assertLessEqual(audit["peak"],24)
        self.assertEqual(out.getpixel((48,48)),self.pic.getpixel((48,48)))
        self.assertEqual(out.getpixel((60,22)),self.pic.getpixel((60,22)))
        self.assertGreater(out.getpixel((68,50))[0],45)
    def test_no_accumulation(self):
        a=correct(self.pic,self.reg,"intenso")
        b=correct(self.pic,self.reg*2,"intenso")
        self.assertEqual(a.tobytes(),b.tobytes())
    def test_gray(self):
        a=self.pic.convert("L")
        self.assertGreater(verify(a,correct(a,self.reg,"conservador"),self.reg)["peak"],0)
    def test_bright_and_black(self):
        for x in ((0,0,0),(218,225,231),(255,5,0)):
            a=Image.new("RGB",self.pic.size,x)
            self.assertEqual(a.tobytes(),correct(a,self.reg,"intenso").tobytes())
    def test_bad_region(self):
        self.assertRaises(ValueError,correct,self.pic,[],"intenso")
        bad=self.pic.copy()
        bad.putpixel((2,2),(0,0,0))
        self.assertRaises(ValueError,verify,self.pic,bad,self.reg)
    def test_hair_veto(self):
        b=self.pic.copy()
        ImageDraw.Draw(b).rectangle((16,12,111,25),fill=(120,120,120))
        rows=evaluate(self.pic,b,self.reg)
        self.assertIn("hair_lift",rank(rows)["risk"])
    def test_command(self):
        out=self.root/"local"
        p=subprocess.run([sys.executable,str(S/"pipeline.py"),"/contraluz",str(self.src),str(out),
          "--faces","1","--face",".125",".125",".875",".875","--hair-region",".125",".125",".875",".25"],
          capture_output=True)
        self.assertEqual(p.returncode,0,p.stderr)
        log=json.loads((out/"base.report.json").read_text("utf8"))
        self.assertTrue(log["backlight"]["outside_unchanged"])
        self.assertGreater(log["backlight"]["peak"],0)
        self.assertEqual(log["regional"][0]["kind"],"F1")
        self.assertTrue(json.loads(p.stdout)["review_required"])
    def test_gray_texture(self):
        from protecao_facial import enforce_limits
        a=self.pic.convert("L")
        b=Image.new("L",a.size,250)
        out=enforce_limits(a,b,[dict(kind="F2+",box=self.box,plan={"cap":8})])
        self.assertEqual(ImageChops.difference(a.crop(self.box),out.crop(self.box)).getextrema()[1],8)
    def test_no_subject(self):
        out=self.root/"invalid"
        p=subprocess.run([sys.executable,str(S/"pipeline.py"),"/contraluz",str(self.src),str(out),"--faces","0"],capture_output=True)
        self.assertNotEqual(p.returncode,0)
        self.assertFalse(out.exists())
