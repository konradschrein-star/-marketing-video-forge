"""python sheet.py <out.jpg> <stem>... : stack frames_<stem>.jpg rows (run frames.sh first)."""
import sys
from pathlib import Path
from PIL import Image
o = Path(__file__).parent / "out"
ims = [Image.open(o / f"frames_{s}.jpg") for s in sys.argv[2:]]
w = max(i.width for i in ims)
s = Image.new("RGB", (w, sum(i.height for i in ims)))
y = 0
for i in ims:
    s.paste(i, (0, y)); y += i.height
s.save(o / sys.argv[1])
