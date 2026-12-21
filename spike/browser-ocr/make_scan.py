
"""Synthetic scanned page for the browser OCR spike (pdf2xlsx #1): ruled 4x8 income statement,
rotated 0.6 deg, salt noise, slight blur, A4 at 200 dpi. Writes scan-fin.png, scan-fin-deskewed.png, truth.json."""
import json, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import pdf2xlsx
from PIL import Image, ImageDraw, ImageFont, ImageFilter
random.seed(7)
font = ImageFont.truetype('/System/Library/Fonts/AppleSDGothicNeo.ttc', 30)
rows = [["계정과목","2024년","2025년","증감"],
        ["매출액","1,234,500","1,456,200","221,700"],
        ["매출원가","845,300","962,100","116,800"],
        ["매출총이익","389,200","494,100","104,900"],
        ["판매비와관리비","210,400","233,900","23,500"],
        ["영업이익","178,800","260,200","81,400"],
        ["법인세비용","35,760","52,040","16,280"],
        ["당기순이익","143,040","208,160","65,120"]]
W,H = 1654, 2339  # A4 @200dpi
img = Image.new('L',(W,H),255); d = ImageDraw.Draw(img)
d.text((150,150),"요약 손익계산서 (단위: 천원)",font=font,fill=0)
xs=[150,560,880,1200,1500]; y0=260; rh=70
for i,r in enumerate(rows):
    for j,t in enumerate(r):
        tw = d.textlength(t,font=font)
        x = xs[j]+15 if j==0 else xs[j+1]-15-tw
        d.text((x,y0+i*rh+18),t,font=font,fill=0)
for i in range(len(rows)+1): d.line([(xs[0],y0+i*rh),(xs[-1],y0+i*rh)],fill=0,width=3)
for x in xs: d.line([(x,y0),(x,y0+len(rows)*rh)],fill=0,width=3)
img = img.rotate(0.6, resample=Image.BICUBIC, fillcolor=255)
px = img.load()
for _ in range(25000):
    x,y=random.randrange(W),random.randrange(H); px[x,y]=random.choice([120,180,200])
img = img.filter(ImageFilter.GaussianBlur(0.6))
img.save(HERE / 'scan-fin.png')
json.dump(rows, open(HERE / 'truth.json','w'), ensure_ascii=False)
pdf2xlsx.deskew(img.convert('RGB'))[0].save(HERE / 'scan-fin-deskewed.png')
print(img.size)
