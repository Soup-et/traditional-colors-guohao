#!/usr/bin/env python3
"""Original-resolution ROI color extraction. Inputs must be reviewed separately."""
import argparse
import colorsys
import csv
import hashlib
import io
import json
import math
import platform
from pathlib import Path

import numpy as np
import PIL
from PIL import Image, ImageCms, ImageOps
import scipy
import sklearn
from sklearn.cluster import KMeans
from threadpoolctl import threadpool_limits
import yaml

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def rgb_to_lab(rgb):
    v = np.asarray(rgb, dtype=np.float64) / 255
    v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    matrix = np.array([[.4124564,.3575761,.1804375],
                       [.2126729,.7151522,.0721750],
                       [.0193339,.1191920,.9503041]])
    xyz = (v @ matrix.T) / np.array([.95047,1.,1.08883])
    d = 6/29
    f = np.where(xyz > d**3, np.cbrt(xyz), xyz/(3*d*d)+4/29)
    return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),
                     200*(f[...,1]-f[...,2])], axis=-1)

def lab_to_rgb(lab):
    l,a,b = map(float,lab)
    fy=(l+16)/116; fx=fy+a/500; fz=fy-b/200
    d=6/29
    xyz=np.array([v**3 if v>d else 3*d*d*(v-4/29) for v in (fx,fy,fz)]) * [.95047,1.,1.08883]
    lin=np.array([[3.2404542,-1.5371385,-.4985314],[-.9692660,1.8760108,.0415560],[.0556434,-.2040259,1.0572252]]) @ xyz
    rgb=np.where(lin<=.0031308,12.92*lin,1.055*np.maximum(lin,0)**(1/2.4)-.055)
    return tuple(np.floor(np.clip(rgb,0,1)*255+.5).astype(int)), bool(np.any((rgb<0)|(rgb>1)))

def delta_e00(p,q):
    l1,a1,b1=map(float,p); l2,a2,b2=map(float,q)
    c=(math.hypot(a1,b1)+math.hypot(a2,b2))/2
    g=.5*(1-math.sqrt(c**7/(c**7+25**7)))
    a1*=1+g; a2*=1+g
    c1=math.hypot(a1,b1); c2=math.hypot(a2,b2)
    h1=math.degrees(math.atan2(b1,a1))%360 if c1 else 0
    h2=math.degrees(math.atan2(b2,a2))%360 if c2 else 0
    dl=l2-l1; dc=c2-c1; dh=h2-h1
    if c1*c2==0: dh=0
    elif dh>180: dh-=360
    elif dh< -180: dh+=360
    dH=2*math.sqrt(c1*c2)*math.sin(math.radians(dh/2))
    l=(l1+l2)/2; c=(c1+c2)/2
    if c1*c2==0: h=h1+h2
    elif abs(h1-h2)<=180: h=(h1+h2)/2
    elif h1+h2<360: h=(h1+h2+360)/2
    else: h=(h1+h2-360)/2
    cos=lambda x: math.cos(math.radians(x))
    t=1-.17*cos(h-30)+.24*cos(2*h)+.32*cos(3*h+6)-.20*cos(4*h-63)
    sl=1+.015*(l-50)**2/math.sqrt(20+(l-50)**2)
    sc=1+.045*c; sh=1+.015*c*t
    rt=-2*math.sqrt(c**7/(c**7+25**7))*math.sin(math.radians(60*math.exp(-((h-275)/25)**2)))
    return math.sqrt(max(0,(dl/sl)**2+(dc/sc)**2+(dH/sh)**2+rt*(dc/sc)*(dH/sh)))

def extract(image_path, mask_path, config):
    with Image.open(image_path) as raw:
        im=ImageOps.exif_transpose(raw)
        icc=im.info.get('icc_profile')
        alpha=np.asarray(im.convert('RGBA'))[...,3]
        if icc:
            src=ImageCms.ImageCmsProfile(io.BytesIO(icc))
            mode=im.mode if im.mode in ('RGB','CMYK','LAB','L') else 'RGB'
            rgb=ImageCms.profileToProfile(im.convert(mode),src,ImageCms.createProfile('sRGB'),outputMode='RGB')
        else:
            rgb=im.convert('RGB')
        pixels=np.asarray(rgb)
    with Image.open(mask_path) as m:
        mask=np.asarray(m.convert('L'))>0
    if mask.shape != pixels.shape[:2]:
        raise ValueError('mask must match EXIF-transposed image dimensions')
    mask=mask & (alpha>0)
    values=pixels[mask]
    params=config['measurement']['clustering']['baseline']
    k=int(params['k'])
    if len(values)<k or len(np.unique(values,axis=0))<k:
        raise ValueError('ROI has fewer than k distinct colors')
    lab=rgb_to_lab(values)
    with threadpool_limits(limits=1):
        model=KMeans(n_clusters=k,init=params['init'],n_init=params['n_init'],
                     max_iter=params['max_iter'],tol=params['tol'],
                     random_state=params['random_seed']).fit(lab)
    counts=np.bincount(model.labels_,minlength=k)
    ordered=sorted(range(k),key=lambda i:(-int(counts[i]),*model.cluster_centers_[i]))
    clusters=[]
    for rank,i in enumerate(ordered,1):
        center=model.cluster_centers_[i]
        rgb8,clipped=lab_to_rgb(center)
        hsv=colorsys.rgb_to_hsv(*(int(v)/255 for v in rgb8))
        clusters.append(dict(rank=rank,lab=center.tolist(),
            hex_srgb='#'+''.join(f'{v:02X}' for v in rgb8),
            rgb=list(map(int,rgb8)),hsv=[hsv[0]*360,hsv[1],hsv[2]],
            chroma=float(math.hypot(center[1],center[2])),
            pixel_count=int(counts[i]),proportion=float(counts[i]/len(values)),
            srgb_gamut_clipped=clipped))
    return dict(valid_pixels=len(values),icc_present=bool(icc),
                color_space_handling='ICC to sRGB' if icc else 'sRGB assumption',
                clusters=clusters)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--image',required=True);p.add_argument('--mask',required=True)
    p.add_argument('--config',default='config.yaml');p.add_argument('--output',required=True)
    p.add_argument('--run-role',choices=['baseline','robustness','sensitivity','pilot_test'],default='pilot_test')
    args=p.parse_args()
    config=yaml.safe_load(Path(args.config).read_text())
    result=extract(args.image,args.mask,config)
    result.update(image_sha256=sha(args.image),mask_sha256=sha(args.mask),
        config_sha256=sha(args.config),code_sha256=sha(__file__),
        protocol_version=config['protocol']['version'],run_role=args.run_role,
        versions=dict(python=platform.python_version(),numpy=np.__version__,pillow=PIL.__version__,
                      scipy=scipy.__version__,sklearn=sklearn.__version__,yaml=yaml.__version__))
    out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    (out/'clusters.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+chr(10))
    with (out/'clusters.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['rank','hex_srgb','rgb','hsv','chroma','pixel_count','proportion','srgb_gamut_clipped','L','a','b'])
        w.writeheader()
        for c in result['clusters']:
            row={k:v for k,v in c.items() if k!='lab'}
            row.update(zip(('L','a','b'),c['lab']));w.writerow(row)
    print(f'{out}: {result["valid_pixels"]} pixels, {len(result["clusters"])} clusters')

if __name__=='__main__':
    main()
