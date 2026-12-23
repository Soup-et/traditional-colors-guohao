#!/usr/bin/env python3
"""Screen title co-occurrences in the pinned MBE test file; no color extraction."""
import argparse, csv, hashlib, json, pathlib, re

NAMES = {'CN01':'天青','CN02':'竹青','CN03':'黛蓝','CN04':'月白','CN05':'胭脂','CN06':'朱砂'}
PATTERNS = {
 'phone_case': r'手机壳|手机保护壳|苹果保护壳|手机套|手机保护套|保护壳',
 'hanfu': r'汉服|马面裙|襦裙|褙子|道袍|飞机袖|宋制|明制',
 'milk_tea_packaging': r'奶茶|乳茶|茶饮|茶颜悦色|喜茶|霸王茶姬|奈雪',
}
EXPECTED_SHA256 = '18ec65a74ff568bbaea628bc39c93d5d63e41e786826ed55c985194877f85981'
def main():
 p=argparse.ArgumentParser();p.add_argument('input',type=pathlib.Path);p.add_argument('--output',type=pathlib.Path,default=pathlib.Path(__file__).parent/'mbe_title_screen.csv');args=p.parse_args()
 h=hashlib.sha256()
 with args.input.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 if h.hexdigest()!=EXPECTED_SHA256:raise SystemExit('SHA-256 does not match pinned file; verify input version.')
 with args.input.open(encoding='utf-8') as f:rows=json.load(f)
 with args.output.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['color_name_id','color_name','category_screen','doc_title_name_hits_all','doc_title_and_category_hits','interpretation'])
  for cid,name in NAMES.items():
   for cat,pattern in PATTERNS.items():
    hits=[r for r in rows if name in (r.get('doc_title') or '')]
    matched=sum(bool(re.search(pattern,r.get('doc_title') or '')) for r in hits)
    w.writerow([cid,name,cat,len(hits),matched,'title co-occurrence only; not accepted cases'])
 print(f'{len(rows)} rows screened; wrote {args.output}')
if __name__=='__main__':main()
