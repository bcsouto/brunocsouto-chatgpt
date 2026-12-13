from suporte import Case,Image,ImageChops
from detalhes import deblock,recover_edges
from contraste_local import local_contrast,shoulder
from diagnostico import neutral_balance
from PIL import ImageFilter


class Processamento(Case):
    def test_white_balance(self):
        im=Image.new("RGB",(32,32),(140,128,120))
        out,_=neutral_balance(im,(0,0,20,20),1)
        p=out.getpixel((12,12))
        self.assertLess(max(p)-min(p),20)

    def test_reject_cast(self):
        with self.assertRaises(ValueError):
            neutral_balance(Image.new("RGB",(16,16),"red"),(0,0,16,16),1)

    def test_highlights(self):
        self.assertEqual(shoulder(Image.new("L",(12,12),80),1).getextrema(),(80,80))
        self.assertEqual(shoulder(Image.new("L",(12,12),255),1).getextrema(),(231,231))

    def test_deblock(self):
        im=Image.new("L",(32,32),50)
        im.paste(58,(8,0,16,32))
        out=deblock(im,1)
        self.assertGreater(out.getpixel((7,2)),50)
        self.assertEqual(out.getpixel((4,2)),50)

    def test_no_ringing(self):
        im=Image.new("L",(48,48),45)
        im.paste(164,(24,0,48,48))
        soft=im.filter(ImageFilter.GaussianBlur(1.3))
        result=recover_edges(soft,.95)
        self.assertEqual(result.getextrema(),im.getextrema())
        self.assertGreater(result.getpixel((25,20)),soft.getpixel((25,20)))

    def test_flat(self):
        im=Image.new("L",(72,72),83)
        self.assertIsNone(ImageChops.difference(im,local_contrast(im,1)).getbbox())

    def test_local(self):
        a,_=self.run_cli("local","--shadows",".22","--shadow-region",".1",".1",".3",".3","--shadow-feather","0")
        self.assertEqual(a.crop((64,0,128,96)).tobytes(),self.im.crop((64,0,128,96)).tobytes())

    def test_conflicts(self):
        self.run_cli("f","--deblur",".5","--sharpen",".3",fail=True)
        self.run_cli("f","--clarity",".5","--detail","off",fail=True)
