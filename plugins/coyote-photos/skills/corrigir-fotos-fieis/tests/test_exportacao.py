from suporte import Case,Image
from ampliacao import enlarge


class Exportacao(Case):
    def test_original(self):
        raw=self.src.read_bytes()
        self.run_cli("copy")
        self.run_cli("copy",fail=True)
        self.assertEqual(raw,self.src.read_bytes())

    def test_alpha(self):
        Image.new("RGBA",(20,20),(10,20,30,25)).save(self.src)
        self.run_cli("alpha",fail=True)

    def test_orientation(self):
        exif=Image.Exif()
        exif[274]=6
        self.im.save(self.src,exif=exif)
        out,r=self.run_cli("rot")
        self.assertEqual(out.size,(96,128))
        self.assertFalse(out.getexif())

    def test_mono(self):
        self.im.convert("L").save(self.src)
        out,r=self.run_cli("mono")
        self.assertEqual(out.mode,"L")

    def test_enlarge(self):
        for method in ("lanczos","adaptive"):
            out,r=self.run_cli(method,"--manual","--upscale","256","--resample",method)
            self.assertEqual(out.size,(256,192))
            self.assertFalse(r["generative"])

    def test_limits(self):
        for n in (16,8193):
            with self.assertRaises(ValueError):
                enlarge(self.im,n,"adaptive")
        with self.assertRaises(ValueError):
            enlarge(Image.new("L",(100,100)),8192,"lanczos")
