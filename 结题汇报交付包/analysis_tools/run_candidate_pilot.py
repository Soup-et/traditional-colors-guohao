#!/usr/bin/env python3
"""Technical-only smoke test on two pending candidate images; no core inclusion."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
from color_pipeline import extract, sha, delta_e00
import yaml

root=Path(__file__).resolve().parents[1]
config=yaml.safe_load((root/'config.yaml').read_text())
out=root/'data/pilot_technical'
out.mkdir(exist_ok=True)
specs=[
 ('phone_zhu','phone_zhu.jpg',(145,190,162,360),
  '红色手机壳左侧局部；页面为朱砂红，款式和命名仍待核验。'),
 ('hanfu_yue','hanfu_yue.webp',(540,720,620,840),
  '衣料局部；页面正文称月白，标题称白色，图片款式对应仍待核验。')
]
report=[]
for key,name,box,note in specs:
    image=root/'data/candidates'/name
    with Image.open(image) as im:
        size=ImageOps.exif_transpose(im).size
    x0,y0,x1,y1=box
    if x1>size[0] or y1>size[1]: raise ValueError('ROI outside image')
    mask=Image.new('L',size,0)
    ImageDraw.Draw(mask).rectangle((x0,y0,x1-1,y1-1),fill=255)
    maskpath=out/(key+'_mask.png'); mask.save(maskpath)
    a=extract(image,maskpath,config)
    b=extract(image,maskpath,config)
    d=delta_e00(a['clusters'][0]['lab'],b['clusters'][0]['lab'])
    assert d<=.05
    report.append(dict(candidate=key,status='technical_only_pending',bbox_xyxy_exclusive=list(box),
        image_sha256=sha(image),mask_sha256=sha(maskpath),
        repeat_primary_deltaE00=d,notes=note))
(out/'pilot_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+chr(10))
