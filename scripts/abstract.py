#!/usr/bin/env python3
"""Compose one source-linked, editable graphical abstract; no external model API."""
from __future__ import annotations
import argparse
import copy
import json
import math
from pathlib import Path
import re
import shutil
import sys
import unicodedata
import xml.etree.ElementTree as ET
from common import SVG, INK, check_evidence, clear_failure, digest, export_svg, load_json, parse_svg, save_json, svg_ids, svg_size_mm
from figure import element, text_element, text_width, validate, write_svg
from chart import build_chart

ROLES = ('question', 'method', 'result', 'conclusion')
HEADINGS = {'question': 'RESEARCH QUESTION', 'method': 'METHOD', 'result': 'CORE RESULT', 'conclusion': 'CONCLUSION'}


def wrap(text, width, pt):
    """Wrap at spaces for Latin text, at characters for CJK; never silently clip."""
    lines = []
    for paragraph in str(text).split('\n'):
        tokens = re.findall(r'[\u2e80-\u9fff]|[^\s\u2e80-\u9fff]+\s*', paragraph)
        line = ''
        for token in tokens:
            if text_width(token.strip(), pt) > width:
                raise ValueError('An unbreakable label exceeds its text region')
            if line and text_width(line + token, pt) > width:
                lines.append(line.rstrip())
                line = token.lstrip()
            else:
                line += token
        lines.append(line.rstrip())
    return lines or ['']


def paragraph(parent, ident, x, y, width, text, pt, max_height, color='#172C3E'):
    lines = wrap(text, width, pt)
    step = pt * 25.4 / 72 * 1.27
    if len(lines) * step > max_height:
        raise ValueError(f'{ident}: text overflows; shorten the message or enlarge the region')
    node = text_element(parent, ident, x, y, None, pt, color=color)
    for i, line in enumerate(lines):
        element(node, 'tspan', {'id': f'{ident}-line-{i+1}', 'x': x, 'y': y+i*step}, line)
    return len(lines)*step


def embed(root, source, prefix, x, y, width, height):
    subtree = copy.deepcopy(parse_svg(source).getroot())
    ids = svg_ids(subtree)
    renames = {key: prefix + '-' + key for key in ids}
    sw, sh, _ = svg_size_mm(subtree)
    scale = min(width/sw, height/sh)
    actual_w, actual_h = sw*scale, sh*scale
    subtree.attrib.update(x=str(x+(width-actual_w)/2), y=str(y+(height-actual_h)/2),
                          width=str(actual_w), height=str(actual_h), preserveAspectRatio='xMidYMid meet')
    if not subtree.get('viewBox'):
        subtree.set('viewBox', f'0 0 {sw*96/25.4} {sh*96/25.4}')
    for node in subtree.iter():
        if node.get('id'):
            node.set('id', renames[node.get('id')])
        for key, value in list(node.attrib.items()):
            if key == 'id':
                continue
            value = re.sub(r'url\(\s*[\'"]?#([^\s)\'"]+)[\'"]?\s*\)',
                           lambda m: 'url(#'+renames.get(m[1], m[1])+')', value)
            if key.split('}')[-1] == 'href' and value.startswith('#'):
                value = '#' + renames.get(value[1:], value[1:])
            if key in ('aria-labelledby', 'aria-describedby'):
                value = ' '.join(renames.get(v, v) for v in value.split())
            node.set(key, value)
        if isinstance(node.tag, str) and node.tag.split('}')[-1] == 'style' and node.text:
            for old, new in sorted(renames.items(), key=lambda pair: -len(pair[0])):
                node.text = re.sub(r'#'+re.escape(old)+r'(?![\w.-])', '#'+new, node.text)
    root.append(subtree)
    return {'source_svg_sha256': digest(source), 'scale': scale, 'renamed_ids': renames,
            'actual_box_mm': [x+(width-actual_w)/2, y+(height-actual_h)/2, actual_w, actual_h]}


def build_abstract(spec_path, out, formats=('pdf', 'png')):
    spec_path, out = Path(spec_path).resolve(), Path(out)
    spec = load_json(spec_path)
    out.mkdir(parents=True, exist_ok=True)
    report, sources, evidence = check_evidence(spec, spec_path.parent)
    if report['errors']:
        save_json(out/'validation.json', report)
        raise ValueError('; '.join(report['errors']))
    if not spec.get('case_id'):
        raise ValueError('case_id required')
    regions = spec['story']
    if not isinstance(regions, dict) or set(regions) != set(ROLES):
        raise ValueError('story must contain question, method, result and conclusion exactly')
    title = spec['title']
    if not isinstance(title, dict) or not title.get('text') or not title.get('evidence'):
        raise ValueError('Title must have text and source evidence')
    if any(e not in evidence for e in title['evidence']):
        raise ValueError('Unknown title evidence')
    c = spec.get('canvas', {})
    width, height, pt = float(c.get('width_mm', 260)), float(c.get('height_mm', 170)), float(c.get('font_pt', 9.5))
    if not all(math.isfinite(v) for v in (width, height, pt)) or width < 150 or height < 105 or pt < 7:
        raise ValueError('Canvas/body text too small for the default layout; use an explicit custom SVG')
    margin, gap = 7., 8.
    main_y, main_h = 44., height-80
    boxes = {'question': [margin, 18, width-2*margin, 20],
             'method': [margin, main_y, (width-2*margin-gap)/2, main_h],
             'result': [width/2+gap/2, main_y, (width-2*margin-gap)/2, main_h],
             'conclusion': [margin, height-30, width-2*margin, 23]}
    for role, region in regions.items():
        if region.get('box_mm'):
            boxes[role] = list(map(float, region['box_mm']))
    for i, (role, box) in enumerate(boxes.items()):
        if len(box) != 4 or not all(math.isfinite(v) for v in box):
            raise ValueError('box_mm must be finite x,y,w,h')
        x, y, w, h = box
        if min(x, y) < 0 or min(w, h) <= 0 or x+w > width or y+h > height:
            raise ValueError(f'{role}: region outside canvas')
        for other in list(boxes)[i+1:]:
            a, b, d, e = boxes[other]
            if x < a+d and x+w > a and y < b+e and y+h > b:
                raise ValueError(f'{role} overlaps {other}')
    root = ET.Element(f'{{{SVG}}}svg', {'width': f'{width}mm', 'height': f'{height}mm',
            'viewBox': f'0 0 {width} {height}', 'font-family': c.get('font_family', 'DejaVu Sans'),
            'role': 'img', 'aria-labelledby': 'ga-title ga-description'})
    element(root, 'title', {'id': 'ga-title'}, title['text'])
    element(root, 'desc', {'id': 'ga-description'}, 'Research question, method, core result and bounded conclusion. Source mappings accompany this editable SVG.')
    element(root, 'rect', {'width': width, 'height': height, 'fill': '#FFFFFF'})
    heading = element(root, 'g', {'id': 'title-layer', f'{{{INK}}}groupmode': 'layer', f'{{{INK}}}label': 'Title'})
    paragraph(heading, 'visible-title', margin, 10, width-2*margin, title['text'], pt+3, 11)
    mappings = [{'id': 'visible-title', 'evidence': title['evidence']}]
    parts, partial = [], []
    saved = copy.deepcopy(spec)
    for i, role in enumerate(ROLES):
        region = regions[role]
        refs = region.get('evidence', [])
        status = region.get('status', 'supported')
        if status not in ('supported', 'uncertain', 'missing'):
            raise ValueError('Region status must be supported, uncertain or missing')
        if status != 'missing' and (not refs or any(ref not in evidence for ref in refs)):
            raise ValueError(f'{role}: needs valid source evidence')
        if status != 'supported' and not region.get('limitation'):
            raise ValueError(f'{role}: state the concrete missing/uncertain information')
        if status != 'supported':
            partial.append({'role': role, 'status': status, 'limitation': region['limitation']})
        x, y, w, h = boxes[role]
        g = element(root, 'g', {'id': role, f'{{{INK}}}groupmode': 'layer', f'{{{INK}}}label': role,
                              'data-evidence': ' '.join(refs), 'data-status': status})
        fill = '#F0F7FA' if role == 'conclusion' else '#F7F9FC'
        element(g, 'rect', {'x': x, 'y': y, 'width': w, 'height': h, 'rx': 2,
                            'fill': fill, 'stroke': '#D9E2EA', 'stroke-width': .25})
        label = region.get('heading', HEADINGS[role])
        text_element(g, role+'-heading', x+4, y+5.5, f'{i+1:02d}  {label}', pt-1, color='#00668C')
        summary = region.get('text', '')
        if status != 'supported':
            summary += (' ' if summary else '') + '['+status+': '+region['limitation']+']'
        visual = region.get('visual')
        max_text = h-10 if not visual else h*.32-5
        used = paragraph(g, role+'-summary', x+4, y+11, w-8, summary, pt, max_text)
        mappings.append({'id': role, 'evidence': refs, 'status': status, 'text': summary})
        if visual:
            path = (spec_path.parent/visual['path']).resolve()
            saved['story'][role]['visual']['path'] = str(path)
            part_dir = out/'parts'/role
            part_dir.mkdir(parents=True, exist_ok=True)
            kind = visual['kind']
            try:
                if kind == 'chart':
                    sub_spec = load_json(path)
                    if sub_spec.get('case_id') != spec['case_id']:
                        raise ValueError('Nested chart case_id differs')
                    svg, checked, _ = build_chart(sub_spec, path.parent, part_dir, ())
                    report['warnings'].extend(checked['warnings'])
                    part_record = {'data_mapping': str((part_dir/'chart-provenance.json').relative_to(out))}
                elif kind == 'diagram':
                    sub_spec, checked = validate(load_json(path), path.parent)
                    if sub_spec.get('case_id') != spec['case_id']:
                        raise ValueError('Nested diagram case_id differs')
                    save_json(part_dir/'validation.json', checked)
                    if checked['errors']:
                        raise ValueError('; '.join(checked['errors']))
                    svg = part_dir/'diagram.svg'
                    write_svg(sub_spec, checked, svg)
                    for src in sub_spec.get('sources', []):
                        src['path'] = str((path.parent/src['path']).resolve())
                    save_json(part_dir/'diagram.source.json', sub_spec)
                    report['warnings'].extend(checked['warnings'])
                    part_record = {'source_mapping': str((part_dir/'validation.json').relative_to(out))}
                elif kind == 'svg':
                    if not visual.get('sha256') or digest(path) != visual['sha256']:
                        raise ValueError('Imported SVG must be inspected and pinned with its actual sha256')
                    svg = part_dir/'original.svg'
                    shutil.copyfile(path, svg)
                    part_record = {'original_preserved': True, 'original_source': str(path)}
                else:
                    raise ValueError('visual.kind must be diagram, chart or svg')
                iy = y+13+used
                mapping = embed(g, svg, role, x+3, iy, w-6, y+h-iy-3)
                if mapping['scale'] < .75:
                    report['warnings'].append(role+': embedded panel scaled below 75%; inspect final-size text')
                parts.append(dict(role=role, source=str(path), source_sha256=digest(path),
                                  output=str(svg.relative_to(out)), **part_record, **mapping))
            except Exception as exc:
                problem = {'role': role, 'status': 'failed', 'limitation': str(exc)}
                partial.append(problem)
                paragraph(g, role+'-failure', x+4, y+15+used, w-8,
                          'Visual unavailable: '+str(exc), pt-1, h-used-19, color='#9A3412')
                save_json(part_dir/'failure.json', problem)
    for src in saved.get('sources', []):
        src['path'] = str((spec_path.parent/src['path']).resolve())
    target = out/'graphical-abstract.svg'
    ET.ElementTree(root).write(target, encoding='utf-8', xml_declaration=True)
    svg_ids(parse_svg(target).getroot())
    save_json(out/'graphical-abstract.source.json', saved)
    report.update(case_id=spec['case_id'], spec_sha256=digest(spec_path), elements=mappings, parts=parts,
                  uncertainty=partial, scientific_review='pending', visual_review='pending',
                  status='partial' if partial else 'mechanical_checks_passed')
    save_json(out/'provenance.json', report)
    save_json(out/'changes.json', {'case_id': spec['case_id'], 'action': 'source-bound composition',
        'source_spec_sha256': digest(spec_path), 'output_svg_sha256': digest(target),
        'human_confirmation': 'not obtained; record only if actually provided'})
    exports = export_svg(target, out, int(c.get('dpi', 300)), formats) if formats else {'status': 'not_requested'}
    save_json(out/'export-checks.json', exports)
    clear_failure(out)
    return {'status': 'partial' if partial or exports['status'] not in ('ok', 'not_requested') else 'built_pending_review',
            'svg': str(target), 'warnings': report['warnings'], 'uncertainty': partial}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--spec', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--formats', default='pdf,png')
    args = parser.parse_args()
    try:
        formats = tuple(filter(None, args.formats.split(',')))
        if any(f not in ('pdf', 'png', 'tiff', 'eps') for f in formats):
            raise ValueError('Unsupported export format')
        result = build_abstract(args.spec, args.out, formats)
        print(json.dumps(result, ensure_ascii=False))
        return 0 if result['status'] == 'built_pending_review' else 3
    except Exception as exc:
        save_json(Path(args.out)/'failure.json', {'status': 'failed', 'error': str(exc)})
        print(json.dumps({'status': 'failed', 'error': str(exc)}, ensure_ascii=False))
        return 2


if __name__ == '__main__':
    sys.exit(main())
