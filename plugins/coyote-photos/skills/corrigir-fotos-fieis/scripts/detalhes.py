import math
from PIL import Image, ImageChops, ImageFilter
from diagnostico import low_light, smoothstep, percentile

def detail_estimate(image):
    """Use native-scale patches, never a resized image, to estimate roughness."""
    hist,colors = [0]*256,[0]*256
    count = 0
    for j in range(3):
        for i in range(3):
            x = max(0, (image.width-160)*i//2)
            y = max(0, (image.height-160)*j//2)
            sample = image.crop((x,y,min(image.width,x+160),min(image.height,y+160)))
            patch = sample.convert("L")
            if min(patch.size)<8:
                continue
            smooth = patch.filter(ImageFilter.GaussianBlur(1.2))
            spread = ImageChops.subtract(smooth.filter(ImageFilter.MaxFilter(3)),
                                         smooth.filter(ImageFilter.MinFilter(3)))
            flat = spread.point([255 if v<=9 else 0 for v in range(256)])
            mid = smooth.point([255 if 8<=v<=204 else 0 for v in range(256)])
            residual = ImageChops.difference(patch,smooth)
            selected = ImageChops.multiply(flat,mid)
            h = residual.histogram(mask=selected)
            if sample.mode=="RGB":
                _,cb,cr = sample.convert("YCbCr").split()
                chroma = ImageChops.lighter(*[ImageChops.difference(c,c.filter(
                    ImageFilter.GaussianBlur(1.55))) for c in (cb,cr)])
                colors = [a+b for a,b in zip(colors,chroma.histogram(mask=selected))]
            hist = [a+b for a,b in zip(hist,h)]
            count += sum(h)
    if count<160:
        return 0,0
    return percentile(hist,.75),percentile(colors,.75) if sum(colors) else 0


def add_luma(image, correction):
    """Add a signed brightness offset (zero at 128) to each channel equally."""
    if image.mode=="L":
        return ImageChops.add(image, correction, offset=-128)
    return Image.merge("RGB",tuple(ImageChops.add(c,correction,offset=-128)
                                   for c in image.split()))


def detail_tile(tile, amount, noise, color_noise, night, auto_edges=True):
    blur = ImageFilter.GaussianBlur
    y = tile.convert("L")
    guide = y.filter(blur(1.05))
    edge = ImageChops.subtract(guide.filter(ImageFilter.MaxFilter(3)),
                               guide.filter(ImageFilter.MinFilter(3)))
    # Suppress small fluctuations in flat shadows, leaving structured edges alone.
    shade = guide.point([round(255*(1-smoothstep((n-50)/130))) for n in range(256)])
    flat = edge.point([round(255*(1-smoothstep((n-4)/16))) for n in range(256)])
    mask = ImageChops.multiply(flat,shade)
    cleaned = tile
    if noise or color_noise:
        fraction = min(.82,amount * (.41+.13*min(noise,4)) * (1 if night else .7))
        mix = mask.point([round(fraction*n) for n in range(256)])
        # Smooth chroma on a wider support while returning the original luminance.
        if tile.mode=="RGB" and color_noise:
            soft = tile.filter(blur(1.55))
            delta = ImageChops.subtract(y,soft.convert("L"),offset=128)
            chroma = add_luma(soft,delta)
            color_mix = mask.point([round(min(.91,amount*(.60+.11*color_noise))*n) for n in range(256)])
            chroma_mask = ImageChops.multiply(color_mix, ImageChops.difference(tile,soft).convert("L").point(
                [round(255*(1-smoothstep((v-16)/22))) for v in range(256)]))
            cleaned = Image.composite(chroma,tile,chroma_mask)
        delta = ImageChops.subtract(guide,y,offset=128).point(
            [128+round(.78*max(-13,min(13,v-128))) for v in range(256)])
        if noise:
            cleaned = Image.composite(add_luma(cleaned,delta),cleaned,mix)
    if not auto_edges:
        return cleaned
    # Two scales, with shadow/bright protection and a strict bound on the correction.
    y = cleaned.convert("L")
    fine = ImageChops.subtract(y,y.filter(blur(1.05)),offset=128)
    broad = ImageChops.subtract(guide,guide.filter(blur(3.6)),offset=128)
    floor = min(5,1+noise*.65)
    def bounded_detail(v):
        d = v-128
        return 128+round(math.copysign(min(8,max(0,abs(d)-floor)*.70),d))
    narrow = fine.point([bounded_detail(i) for i in range(256)])
    wide = broad.point([128+round(max(-5,min(5,(i-128)*.26))) for i in range(256)])
    cap = round(10*amount)
    delta = ImageChops.add(narrow,wide,offset=-128).point(
        [128+max(-cap,min(cap,round(amount*(v-128)))) for v in range(256)])
    # Feather low-contrast regions and suppress ringing at very hard boundaries.
    edges = edge.point([round(255*smoothstep((v-4-noise*.65)/13)*
                              (1-smoothstep((v-51)/72))) for v in range(256)])
    tones = y.point([round(255*smoothstep((v-10)/52)*(1-smoothstep((v-193)/54)))
                      for v in range(256)])
    # No extrema beyond the local range of the cleaned luminance.
    low = y.filter(ImageFilter.MinFilter(3))
    high = y.filter(ImageFilter.MaxFilter(3))
    clipped = ImageChops.darker(high, ImageChops.lighter(low,ImageChops.add(y,delta,offset=-128)))
    enhanced = add_luma(cleaned,ImageChops.subtract(clipped,y,offset=128))
    return Image.composite(enhanced,cleaned,ImageChops.multiply(tones,edges))


def refine_detail(image, before, stats, mode, request, auto_noise=True, auto_edges=True):
    if request=="off":
        return image,{"profile":"off"}
    night = request=="night" or low_light(stats)
    noise,color_noise = detail_estimate(before)
    if min(image.size)<12 or (request=="auto" and stats["p98"]-stats["p2"]<9):
        return image,{"profile":"off","reason":"small_or_low_signal","residual_p75":noise}
    if not auto_noise:
        noise,color_noise=0,0
    amount = {"conservador":.60,"equilibrado":.94,"intenso":1.18}[mode]
    if not night:
        amount *= .70
    result = Image.new(image.mode,image.size)
    # Process with a margin larger than the spatial support to avoid tile boundaries.
    step,pad = 768,32
    for y in range(0,image.height,step):
        for x in range(0,image.width,step):
            r,b = min(image.width,x+step),min(image.height,y+step)
            x0,y0 = max(0,x-pad),max(0,y-pad)
            box = (x0,y0,min(image.width,r+pad),min(image.height,b+pad))
            piece = detail_tile(image.crop(box),amount,noise,color_noise,night,auto_edges)
            result.paste(piece.crop((x-x0,y-y0,r-x0,b-y0)),(x,y))
    return result,{"profile":"night" if night else "standard","residual_p75":noise,
                   "strength":round(amount,3),"denoise_enabled":bool(noise or color_noise),"automatic_edges":auto_edges,
                   "chroma_residual_p75":color_noise,
                   "sharpen_max_delta":round(10*amount) if auto_edges else 0}



def deblock(image, amount):
    """Reduce weak discontinuities along the aligned 8x8 grid, avoiding hard edges."""
    from PIL import ImageDraw
    if not amount or min(image.size)<16:
        return image
    y=image.convert('L')
    mask=Image.new('L',image.size,0)
    draw=ImageDraw.Draw(mask)
    for x in range(8,image.width,8):
        draw.rectangle((x-1,0,x,image.height-1),fill=round(205*amount))
    for j in range(8,image.height,8):
        draw.rectangle((0,j-1,image.width-1,j),fill=round(205*amount))
    span=ImageChops.subtract(y.filter(ImageFilter.MaxFilter(3)),y.filter(ImageFilter.MinFilter(3)))
    weak=span.point([round(255*(1-smoothstep((v-8)/18))) for v in range(256)])
    return Image.composite(image.filter(ImageFilter.GaussianBlur(.85)),image,
                           ImageChops.multiply(mask,weak))

def recover_edges(im,amount):
    from recuperacao_desfoque import recover_edges as run
    return run(im,amount)
