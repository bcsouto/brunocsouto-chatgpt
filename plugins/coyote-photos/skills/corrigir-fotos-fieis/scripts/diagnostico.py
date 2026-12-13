import math
from PIL import ImageStat

def smoothstep(value):
    x = max(0., min(1., value))
    return x * x * (3 - 2 * x)


def percentile(hist, quantile):
    limit = max(1, math.ceil(sum(hist) * quantile))
    count = 0
    for i, n in enumerate(hist):
        count += n
        if count >= limit:
            return i
    return 255


def analyze(image):
    hist = image.convert("L").histogram()
    total = sum(hist)
    return {**{f"p{n}": percentile(hist, n / 100) for n in (2, 10, 50, 90, 98)},
            "shadow_share": round(sum(hist[:76])/total, 5),
            "bright_share": round(sum(hist[203:])/total, 5)}


def low_light(stats):
    return stats["p50"] < 108 or stats["shadow_share"] >= .37



def neutral_balance(image, box, strength):
    """Measure a user-selected diffuse neutral patch. Reject implausible whites."""
    if image.mode != "RGB":
        raise ValueError("White balance requires RGB")
    patch = image.crop(box)
    stats = ImageStat.Stat(patch)
    med = stats.median
    if (min(patch.size)<4 or min(med)<45 or max(med)>239 or
        max(stats.stddev)>32 or max(med)/min(med)>1.34):
        raise ValueError("Select a larger, neutral, evenly lit patch without clipping")
    mean = sum(med)/3
    # Preserve black and white. Correction is strongest in midtones.
    gains = [max(-.08,min(.08,(mean/v-1)*strength)) for v in med]
    lut = [round(v+g*v*(1-v/255)*1.8) for g in gains for v in range(256)]
    return image.point(lut),dict(sample=box,median=med,curve=gains)
