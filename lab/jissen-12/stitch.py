import sys
from PIL import Image
# usage: stitch.py out.png W H left.png right.png [padcolor]
out,W,H,l,r=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5]
pad=sys.argv[6] if len(sys.argv)>6 else None
L=Image.open(l).convert('RGB'); R=Image.open(r).convert('RGB'); lw=L.width
im=Image.new('RGB',(W,H),pad or 'black')
hh=min(H,L.height); im.paste(L.crop((0,0,lw,hh)),(0,0)); im.paste(R.crop((0,0,W-lw,hh)),(lw,0))
if hh<H: print('WARN short by',H-hh,'px (padded)')
im.save(out); print(out, im.size)
