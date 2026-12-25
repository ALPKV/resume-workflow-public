#!/usr/bin/env python3
"""Select verified experience from a local catalog and build a print-ready résumé."""
from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
GROUPS = ('projects', 'experience')
ID = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*\Z')
CSS = '''
*{box-sizing:border-box} html{color-scheme:light} body{margin:0;background:#e9e8e2;color:#151723;font:15px/1.45 system-ui,sans-serif}
main{max-width:830px;margin:36px auto;padding:32px 48px 40px;background:#fff;box-shadow:0 8px 32px #17182a17;border-top:5px solid #3434a8}
header{padding-bottom:14px;border-bottom:1px solid #c9cbdb;margin-bottom:17px} h1{font-size:35px;letter-spacing:-.04em;margin:0;color:#141527}
header p{color:#484c66;margin:3px 0} h2{color:#292a89;font-size:12px;text-transform:uppercase;letter-spacing:.14em;margin:19px 0 7px}
article{break-inside:avoid;margin:0 0 9px} .row{display:flex;gap:8px 20px;align-items:baseline;justify-content:space-between;flex-wrap:wrap}
h3{font-size:15px;margin:0} article p{margin:1px 0;color:#383b4e} .dates{font-size:12px;color:#555970;white-space:nowrap} a{color:#28298f;text-underline-offset:2px}
.detail{font-size:13px} ul{margin:0;padding-left:18px} li{margin-bottom:3px} @media(max-width:600px){main{margin:0;padding:22px 18px}h1{font-size:30px}}
@page{size:letter;margin:0.45in 0.67in} @media print{body{background:#fff;font-size:10pt;line-height:1.25}main{max-width:none;margin:0;padding:10px 0 0;box-shadow:none;border-top-width:3px}h1{font-size:25pt}h2{margin:13px 0 5px}h3{font-size:10.8pt}article{margin-bottom:6px}header{padding-bottom:9px;margin-bottom:10px}.detail,.dates{font-size:9pt}}
'''


def text(value, label, cap=350):
    if not isinstance(value, str) or not value.strip() or len(value) > cap:
        raise ValueError(f'{label} must be a nonempty string up to {cap} characters')
    return value.strip()


def texts(value, label):
    if not isinstance(value, list):
        raise ValueError(f'{label} must be a list')
    return [text(v, label, 100) for v in value]


def read_catalog(path):
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict):
        raise ValueError('catalog must be a JSON object')
    result = {k: text(data.get(k), k) for k in ('name', 'headline', 'education')}
    seen = set()
    for group in GROUPS:
        result[group] = []
        if not isinstance(data.get(group), list):
            raise ValueError(f'{group} must be a list')
        for row in data[group]:
            if not isinstance(row, dict):
                raise ValueError(f'{group} entries must be objects')
            key = row.get('id')
            if not isinstance(key, str) or not ID.fullmatch(key) or key in seen:
                raise ValueError('IDs must be unique lowercase slugs')
            seen.add(key)
            clean = {'id': key, 'title': text(row.get('title'), f'{key}: title', 125),
                     'summary': text(row.get('summary'), f'{key}: summary', 500),
                     'tags': texts(row.get('tags'), f'{key}: tags')}
            if 'dates' in row:
                clean['dates'] = text(row['dates'], f'{key}: dates', 60)
            if 'url' in row:
                link = text(row['url'], f'{key}: URL', 250)
                parts = urlsplit(link)
                if parts.scheme != 'https' or not parts.hostname or parts.username or parts.password or any(c.isspace() for c in link):
                    raise ValueError(f'{key}: use an HTTPS link without embedded credentials')
                clean['url'] = link
            result[group].append(clean)
    result['recognition'] = texts(data.get('recognition', []), 'recognition')
    return result


def choose(data, ids):
    known = {row['id'] for g in GROUPS for row in data[g]}
    if not ids or len(set(ids)) != len(ids) or set(ids) - known:
        raise ValueError('give distinct known IDs; use list to see valid IDs')
    return {**data, **{g: [row for key in ids for row in data[g] if row['id'] == key] for g in GROUPS}}


def render(data, include_recognition=False):
    e = escape
    sections = []
    for group in GROUPS:
        if not data[group]:
            continue
        rows = []
        for row in data[group]:
            title = e(row['title'])
            if row.get('url'):
                title = f'<a href="{e(row["url"])}">{title}</a>'
            dates = f'<span class="dates">{e(row["dates"])}</span>' if row.get('dates') else ''
            rows.append(f'<article><div class="row"><h3>{title}</h3>{dates}</div><p>{e(row["summary"])}</p></article>')
        sections.append(f'<section><h2>{group.title()}</h2>{"".join(rows)}</section>')
    if include_recognition and data['recognition']:
        items = ''.join(f'<li>{e(x)}</li>' for x in data['recognition'])
        sections.append(f'<section><h2>Recognition &amp; certifications</h2><ul>{items}</ul></section>')
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(data['name'])} | Résumé</title><style>{CSS}</style><main><header><h1>{e(data['name'])}</h1><p>{e(data['headline'])}</p><p class="detail">{e(data['education'])}</p></header>{''.join(sections)}</main></html>'''


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, default=ROOT / 'catalog.json')
    sub = parser.add_subparsers(dest='cmd', required=True)
    ls = sub.add_parser('list', help='find and review selectable evidence')
    ls.add_argument('--tag', help='filter by an exact, case-insensitive tag')
    build = sub.add_parser('build', help='write HTML with only the selected entries')
    build.add_argument('--select', nargs='+', required=True, metavar='ID')
    build.add_argument('--recognition', action='store_true')
    build.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        data = read_catalog(args.catalog)
        if args.cmd == 'list':
            for group in GROUPS:
                print(group.title())
                for row in data[group]:
                    if not args.tag or args.tag.casefold() in (t.casefold() for t in row['tags']):
                        print(f"  {row['id']:<16} {row['title']}")
        else:
            if args.output.suffix.lower() != '.html':
                raise ValueError('output must end in .html')
            if args.output.exists():
                raise ValueError(f'{args.output} already exists; choose a new filename')
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open('x', encoding='utf-8') as file:
                file.write(render(choose(data, args.select), args.recognition))
            print(f'Wrote {args.output}. Preview it and check the page count before sharing.')
    except (ValueError, OSError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
