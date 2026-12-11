#!/usr/bin/env python3
"""Update existing vertical SVG bars/points from versioned tables, without redrawing the page."""
import argparse
import json
import math
import re
from pathlib import Path
import sys

from chart import numeric, map_value
from common import check_evidence, digest, load_json, parse_svg, read_table, save_json, svg_ids
from edit_svg import apply_patch


def update_chart(source, spec_path, out):
    source, spec_path, out = Path(source).resolve(), Path(spec_path).resolve(), Path(out)
    spec = load_json(spec_path)
    report, sources, evidence = check_evidence(spec, spec_path.parent)
    if report['errors']:
        raise ValueError('; '.join(report['errors']))
    if not spec.get('case_id') or spec.get('expected_sha256') != digest(source):
        raise ValueError('case_id and matching expected_sha256 of the inspected original SVG are required')
    refs = spec.get('update_evidence', [])
    if not refs or any(r not in evidence for r in refs):
        raise ValueError('update_evidence must identify the actual requested update and its data')
    axis = spec['y_axis']
    bounds = [numeric(v) for v in axis['domain']]
    coords = [numeric(v) for v in axis['coordinates']]
    if len(bounds) != 2 or bounds[0] >= bounds[1] or len(coords) != 2 or coords[0] == coords[1]:
        raise ValueError('y_axis needs increasing domain and two distinct corresponding local SVG coordinates')
    if 'unit' not in axis or not axis.get('evidence') or any(r not in evidence for r in axis['evidence']):
        raise ValueError('Axis unit and source-linked calibration evidence are required')
    # Keep an existing linear scale. Changing a domain also requires axes/ticks and a different explicit edit.
    ym = lambda v: map_value(v, (*bounds, 'linear'), coords[0], coords[1]-coords[0])
    data, old_data = spec['data'], spec['original_data']
    def table(binding):
        src = sources[binding['source']]
        columns, rows = read_table(src['resolved_path'], binding.get('delimiter'))
        needed = [binding['key_column'], binding['value_column']]
        needed += [binding[k] for k in ('unit_column', 'error_column') if binding.get(k)]
        if any(k not in columns for k in needed):
            raise ValueError('Unknown bound table column')
        keys = [r[binding['key_column']] for r in rows]
        if any(not k for k in keys) or len(set(keys)) != len(keys):
            raise ValueError('Chart update needs unique nonempty source keys')
        if binding.get('unit_column') and any(r[binding['unit_column']] != axis['unit'] for r in rows):
            raise ValueError('Table units differ from the unchanged axis')
        return {k: (i+1, r) for i, (k, r) in enumerate(zip(keys, rows))}
    current, previous = table(data), table(old_data)
    root = parse_svg(source).getroot()
    ids = svg_ids(root)
    parents = {child: parent for parent in root.iter() for child in parent}
    operations, mappings, used = [], [], set()
    def attribute(ident, name, value):
        if ident not in ids:
            raise ValueError('Unknown original object: '+ident)
        operations.append({'op':'set_attribute', 'target':ident, 'name':name,
            'expected':ids[ident].get(name), 'value':str(value), 'reason':'Update geometry from the versioned source row', 'evidence':refs})
    items = spec.get('items', [])
    if not items:
        raise ValueError('Bind at least one actual original mark')
    for item in items:
        key, ident = item['key'], item['mark']
        if key in used or key not in current or key not in previous or ident not in ids:
            raise ValueError('Update keys/marks must exist uniquely in both tables and the original SVG')
        used.add(key)
        rownum, row = current[key]
        oldrownum, oldrow = previous[key]
        old_value, value = numeric(oldrow[old_data['value_column']]), numeric(row[data['value_column']])
        if not bounds[0] <= value <= bounds[1] or not bounds[0] <= old_value <= bounds[1]:
            raise ValueError('Value exceeds the unchanged scale; explicitly revise all axes/ticks first')
        mark = ids[ident]
        if mark.get('transform'):
            raise ValueError('A transformed mark needs an explicit native patch or calibrated working copy')
        tag = mark.tag.split('}')[-1]
        tolerance = .02  # Local SVG coordinate units; no pixel-to-data guess is made.
        if tag == 'rect':
            if not bounds[0] <= 0 <= bounds[1]:
                raise ValueError('Vertical bars require an unchanged zero baseline')
            expected = {'y':min(ym(old_value), ym(0)), 'height':abs(ym(old_value)-ym(0))}
            if any(abs(numeric(mark.get(k))-v)>tolerance for k,v in expected.items()):
                raise ValueError('Original bar geometry disagrees with the original table/calibration: '+ident)
            attribute(ident, 'y', min(ym(value), ym(0)))
            attribute(ident, 'height', abs(ym(value)-ym(0)))
            x = numeric(mark.get('x')) + numeric(mark.get('width'))/2
        elif tag == 'circle':
            if abs(numeric(mark.get('cy'))-ym(old_value))>tolerance:
                raise ValueError('Original point disagrees with the original table/calibration: '+ident)
            attribute(ident, 'cy', ym(value))
            x = numeric(mark.get('cx'))
        else:
            raise ValueError('This helper supports vertical rect bars/circle points only; use explicit native patches for other shapes')
        attribute(ident, 'data-value', row[data['value_column']])
        for row_attribute in ('data-source-row','data-row'):
            if row_attribute in mark.attrib:
                attribute(ident, row_attribute, rownum)
        attribute(ident, 'data-evidence', ' '.join(refs))
        lo = hi = value
        if item.get('error'):
            if not data.get('error_column') or not old_data.get('error_column') or not spec.get('error_definition'):
                raise ValueError('Error paths need the old/new error columns and a source-checked error_definition')
            err, olderr = numeric(row[data['error_column']]), numeric(oldrow[old_data['error_column']])
            if min(err, olderr)<0:
                raise ValueError('Error extent cannot be negative')
            lo, hi = value-err, value+err
            if lo<bounds[0] or hi>bounds[1]:
                raise ValueError('Updated error bars exceed the unchanged scale')
            error_id = item['error']
            if error_id not in ids or ids[error_id].tag.split('}')[-1] != 'path' or parents.get(ids[error_id]) is not parents.get(mark):
                raise ValueError('Error path and mark must share the same original parent/local coordinate system')
            if ids[error_id].get('d') != item.get('expected_error_path'):
                raise ValueError('Inspect and pin the original error path before changing it')
            cap = numeric(item.get('cap_width', 2.2))
            if cap<=0:
                raise ValueError('Positive error-cap width required')
            original_path = ids[error_id].get('d','')
            if re.findall('[A-Za-z]', re.sub(r'[eE][+-]?\d+', '', original_path)) != ['M','V','M','h','M','h']:
                raise ValueError('Unsupported error path grammar; use an explicit native patch')
            numbers = [float(s) for s in re.findall(r'[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?', original_path)]
            expected_numbers = [x,ym(old_value-olderr),ym(old_value+olderr),x-cap/2,ym(old_value-olderr),cap,x-cap/2,ym(old_value+olderr),cap]
            if ids[error_id].get('transform') or len(numbers)!=9 or any(abs(a-b)>tolerance for a,b in zip(numbers,expected_numbers)):
                raise ValueError('Original error geometry disagrees with the original source/calibration')
            attribute(error_id, 'd', f'M{x},{ym(lo)} V{ym(hi)} M{x-cap/2},{ym(lo)} h{cap} M{x-cap/2},{ym(hi)} h{cap}')
            attribute(error_id, 'data-evidence', ' '.join(refs))
            if 'data-source-sd' in ids[error_id].attrib:
                if data['error_column'].lower() != 'sd':
                    raise ValueError('Original SD-specific metadata requires an explicit patch when error semantics change')
                attribute(error_id, 'data-source-sd', row[data['error_column']])
        elif data.get('error_column') or old_data.get('error_column'):
            raise ValueError('An error column is declared but this mark has no bound error path')
        label = item.get('value_label')
        if label:
            if label not in ids or list(ids[label]) or (ids[label].text or '') != oldrow[old_data['value_column']]:
                raise ValueError('Value label must be an original leaf containing the exact old value; patch rounded/spanned labels explicitly')
            operations.append({'op':'set_text', 'target':label, 'expected':oldrow[old_data['value_column']],
                'text':row[data['value_column']], 'reason':'Keep the numeric label consistent with its mark', 'evidence':refs})
            attribute(label, 'data-evidence', ' '.join(refs))
            # Preserve label layout unless it shares the mark coordinate system and a new position was requested.
            if 'label_offset' in item:
                if parents.get(ids[label]) is not parents.get(mark):
                    raise ValueError('Moving a value label requires the same parent coordinate system as its mark')
                attribute(label, 'y', ym(hi if value>=0 else lo)+numeric(item['label_offset']))
        mappings.append({'key':key, 'original_row':oldrownum, 'new_row':rownum,
            'original_cells':oldrow, 'new_cells':row, 'svg_mark':ident,
            'old_value':old_value, 'new_value':value, 'new_y':ym(value), 'new_interval':[lo,hi]})
    omitted = set(current)-used
    exclusions = data.get('exclude', {})
    if omitted != set(exclusions) or any(not isinstance(v,str) or not v.strip() for v in exclusions.values()):
        raise ValueError('Bind each new source row or explicitly document its exclusion')
    # Explicit label/legend/conclusion edits can accompany the geometry update.
    protected = {item[k] for item in items for k in ('mark','error','value_label') if item.get(k)}
    for operation in spec.get('additional_operations', []):
        if operation.get('target') in protected or operation.get('selector'):
            raise ValueError('Keep data-bound marks/errors/value labels under the verified update; use additional_operations for separate named labels/legends')
        target = ids.get(operation.get('target'))
        if target is not None and any(n.get('id') in protected for n in target.iter()):
            raise ValueError('An additional edit cannot change an ancestor of data-bound objects')
    operations += spec.get('additional_operations', [])
    patch = {k:spec[k] for k in ('case_id','expected_sha256','sources','evidence')}
    patch['operations'] = operations
    result = apply_patch(source, patch, spec_path.parent, out, int(spec.get('dpi',300)))
    save_json(out/'data-update.json', {'case_id':spec['case_id'], 'sources':report['sources'],
        'axis':axis, 'mappings':mappings, 'exclusions':exclusions,
        'scope':'Local-coordinate, source-preserving linear-scale update; scientific interpretation and actual previews need review'})
    save_json(out/'update-spec.json', spec)
    return result


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',required=True)
    parser.add_argument('--spec',required=True)
    parser.add_argument('--out',required=True)
    args=parser.parse_args()
    try:
        result=update_chart(args.source,args.spec,args.out)
        print(json.dumps(result,ensure_ascii=False))
        sys.exit(0 if result['status']=='ok' else 3)
    except Exception as exc:
        save_json(Path(args.out)/'failure.json',{'status':'failed','error':str(exc)})
        print(json.dumps({'status':'failed','error':str(exc)},ensure_ascii=False))
        sys.exit(2)
