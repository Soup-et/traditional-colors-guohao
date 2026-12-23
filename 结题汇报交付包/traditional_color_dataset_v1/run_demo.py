#!/usr/bin/env python3
"""Reproduce technical-only ROI extraction for the four pending candidate images."""
import csv, json, subprocess, sys
from pathlib import Path

root=Path(__file__).resolve().parent
with (root/'asset_manifest.csv').open(encoding='utf8',newline='') as f:
    assets=list(csv.DictReader(f))
combined=[]
for a in assets:
    out=root/'technical'/'runs'/a['candidate_key']
    subprocess.run([sys.executable,str(root/'technical/color_pipeline.py'),
        '--image',str(root/a['image_path']),'--mask',str(root/a['mask_path']),
        '--config',str(root/'technical/config.yaml'),'--output',str(out)],check=True)
    result=json.loads((out/'clusters.json').read_text())
    for c in result['clusters']:
        combined.append(dict(candidate_key=a['candidate_key'],color_name_id=a['color_name_id'],
            category=a['category'],rank=c['rank'],hex_srgb=c['hex_srgb'],
            L=c['lab'][0],a=c['lab'][1],b=c['lab'][2],C=c['chroma'],
            proportion=c['proportion'],pixel_count=c['pixel_count'],
            valid_pixels=result['valid_pixels'],source_url=a['source_url'],
            status='technical_only_pending'))
with (root/'technical_clusters.csv').open('w',encoding='utf8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=combined[0]);w.writeheader();w.writerows(combined)
