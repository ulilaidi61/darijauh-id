from PIL import Image
import os, sys

src = "/root/.hermes/cache/documents/native-inputs/70273bfebbbcc623793f7859acf9fa46b2884632d40b0af4f74dd266f0306b55/img_bf381fd9c764.png"
out = "/root/sites/blog/assets"
os.makedirs(out, exist_ok=True)
im = Image.open(src).convert("RGBA")
print("src:", im.size)

# logo header: thumbnail 320 wide, preserve aspect
logo = im.copy()
logo.thumbnail((320, 320), Image.LANCZOS)
logo.save(f"{out}/logo.png", optimize=True)

def square_pad(img, size):
    s = max(img.size)
    sq = Image.new("RGBA", (s, s), (0,0,0,0))
    sq.paste(img, ((s-img.width)//2, (s-img.height)//2))
    return sq.resize((size, size), Image.LANCZOS)

sq = square_pad(im, 512)
sq.save(f"{out}/icon-512.png", optimize=True)
sq.resize((180,180), Image.LANCZOS).save(f"{out}/apple-touch-icon.png", optimize=True)
sq.resize((32,32), Image.LANCZOS).save(f"{out}/favicon-32.png", optimize=True)
sq.resize((16,16), Image.LANCZOS).save(f"{out}/favicon-16.png", optimize=True)

# proper .ico with multiple sizes
ico_sizes = [(16,16),(32,32),(48,48),(64,64)]
sq_256 = square_pad(im, 256)
sq_256.save(f"{out}/favicon.ico", format="ICO", sizes=ico_sizes)

# og:image 1200x630 with logo centered on transparent bg (final save as RGB for fb compat)
og = Image.new("RGBA", (1200, 630), (255,255,255,255))
oglogo = im.copy()
oglogo.thumbnail((700, 560), Image.LANCZOS)
og.paste(oglogo, ((1200-oglogo.width)//2, (630-oglogo.height)//2), oglogo)
og.convert("RGB").save(f"{out}/og-image.png", optimize=True)

for f in sorted(os.listdir(out)):
    p = f"{out}/{f}"
    i = Image.open(p)
    print(f"  {f:24} {str(i.size):14} {os.path.getsize(p)//1024}KB")
