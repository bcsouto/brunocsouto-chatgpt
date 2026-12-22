from arquivos import check_path, open_image
from PIL import Image, ImageDraw, ImageFont

def font(size):
    for family in ("DejaVuSans.ttf","arial.ttf","Arial.ttf","LiberationSans-Regular.ttf"):
        try:
            return ImageFont.truetype(family,size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def wrapped(draw, text, face, width):
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if line and draw.textbbox((0, 0), trial, font=face)[2] > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + ([line] if line else [])


def make_comparison(before, after, mode, note, edge):
    scale = min(1, edge / max(after.size))
    size = tuple(max(1, round(v * scale)) for v in after.size)
    # Both panels have the same display scale and framing; PNG result is separate.
    left = before.convert("RGB").resize(size, Image.Resampling.LANCZOS)
    right = after.convert("RGB").resize(size, Image.Resampling.LANCZOS)
    face = font(18)
    column = max(size[0], 96)
    width = max(600, column * 2 + 36)
    probe = ImageDraw.Draw(Image.new("RGB", (width, 100)))
    label = f"Coyote Photos - Modo {mode}. {note}"
    if not getattr(face,"path",None) or not isinstance(face.path,(str,bytes)):
        import unicodedata
        label = unicodedata.normalize("NFKD",label).encode("ascii","ignore").decode()
    caption = wrapped(probe, label, face, width - 24)
    result = Image.new("RGB", (width, size[1] + 58 + len(caption) * 25), "#f3f3f3")
    draw = ImageDraw.Draw(result)
    draw.text((12, 8), "Antes", font=face, fill="#222222")
    draw.text((column + 24, 8), "Depois", font=face, fill="#222222")
    result.paste(left, (12, 36))
    result.paste(right, (column + 24, 36))
    for index, line in enumerate(caption):
        draw.text((12, size[1] + 44 + index * 25), line, font=face, fill="#222222")
    return result



WEIGHTS=(30,20,15,15,10,10)


def score(values, veto=False):
    if len(values)!=6 or not all(0<=x<=10 for x in values):
        raise ValueError("Six numeric ratings from 0 to 10 required")
    return None if veto else round(sum(a*b for a,b in zip(values,WEIGHTS))/100,2)


def blind(paths,folder,region=None):
    import secrets
    import json
    from PIL import ImageOps
    from protecao import protected_boxes
    from correcao_convencional import validate_srgb
    check_path(folder)
    if not 2<=len(paths)<=12 or len({p.resolve() for p in paths})!=len(paths):
        raise ValueError("Choose 2 to 12 distinct files")
    if region and not (0<=region[0]<region[2]<=1 and 0<=region[1]<region[3]<=1):
        raise ValueError("Invalid normalized crop")
    original_order=tuple(paths)
    paths=list(original_order)
    secrets.SystemRandom().shuffle(paths)
    thumbs=[]
    mapping={}
    ratio=None
    for i,path in enumerate(paths):
        with open_image(path, pixels=52_000_000) as im:
            if (im.width*im.height>52_000_000 or im.mode not in ("RGB","L") or
                getattr(im,"n_frames",1)!=1 or "transparency" in im.info):
                raise ValueError("Use comparable, opaque static images")
            validate_srgb(im.info.get("icc_profile"),im.mode)
            img=ImageOps.exif_transpose(im)
            if ratio is None:
                ratio=img.width/img.height
            if abs(img.width/img.height/ratio-1)>.005:
                raise ValueError("Different framing or orientation")
            if region:
                img=img.crop(protected_boxes(img.size,[region])[0])
            thumb=ImageOps.contain(img.convert("RGB"),(480,640),Image.Resampling.LANCZOS)
            thumb.info.clear()
            thumbs.append(thumb)
            mapping[chr(65+i)]={"file":path.name,"index":list(original_order).index(path)+1}
    cols=min(len(paths),3)
    board=Image.new("RGB",(cols*500,690*((len(paths)+cols-1)//cols)),"#eeeeee")
    draw=ImageDraw.Draw(board)
    for i,thumb in enumerate(thumbs):
        x=(i%cols)*500
        y=(i//cols)*690
        board.paste(thumb,(x+(500-thumb.width)//2,y+36+(640-thumb.height)//2))
        draw.text((x+12,y+5),chr(65+i),fill="black",font=font(22))
    folder.mkdir(exist_ok=False)
    with (folder/"painel.png").open("xb") as file:
        board.save(file, "PNG")
    with (folder/"chave.json").open("x", encoding="utf8") as file:
        json.dump(mapping, file, ensure_ascii=False, indent=2)


if __name__=="__main__":
    from pathlib import Path
    import argparse
    cli=argparse.ArgumentParser()
    cli.add_argument("folder",type=Path)
    cli.add_argument("images",type=Path,nargs="+")
    cli.add_argument("--region",type=float,nargs=4)
    args=cli.parse_args()
    blind(args.images,args.folder,args.region)
