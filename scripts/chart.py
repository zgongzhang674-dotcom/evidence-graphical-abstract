#!/usr/bin/env python3
"""Render source-bound CSV/TSV observations as editable SVG, without statistics."""
from __future__ import annotations
import argparse
import copy
import json
import math
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from common import SVG, INK, check_evidence, digest, export_svg, load_json, read_table, save_json
from figure import element, text_element, text_width

PALETTE = ['#0072B2', '#D55E00', '#009E73', '#CC79A7', '#6B6176', '#665200']
MARKERS = ['circle', 'square', 'triangle', 'diamond']


def numeric(value):
    if isinstance(value, bool):
        raise ValueError('Boolean is not a measured number')
    n = float(value)
    if not math.isfinite(n):
        raise ValueError('Missing/NaN/infinite values must be resolved or explicitly excluded')
    return n


def domain(values, axis, zero=False):
    scale = axis.get('scale', 'linear')
    if scale not in ('linear', 'log10'):
        raise ValueError('Supported axis scales: linear, log10')
    lo, hi = min(values), max(values)
    if scale == 'log10' and lo <= 0:
        raise ValueError('Log axis requires strictly positive values, including error bounds')
    if 'domain' in axis:
        bounds = list(map(numeric, axis['domain']))
        if len(bounds) != 2 or bounds[0] >= bounds[1]:
            raise ValueError('Axis domain must be [minimum, maximum]')
        if bounds[0] > lo or bounds[1] < hi:
            raise ValueError('Axis domain would silently clip observations/error bars')
        lo, hi = bounds
    else:
        if zero:
            lo, hi = min(0, lo), max(0, hi)
        if scale == 'log10':
            lo, hi = 10 ** math.floor(math.log10(lo)), 10 ** math.ceil(math.log10(hi))
            if lo == hi:
                lo, hi = lo / 10, hi * 10
        else:
            pad = (hi - lo) * .12 if hi != lo else max(abs(lo) * .12, 1)
            lo = lo - pad if lo < 0 or not zero else lo
            hi = hi + pad if hi > 0 or not zero else hi
    if zero and not lo <= 0 <= hi:
        raise ValueError('Bars must include their zero baseline; use a point chart for truncated scales')
    if scale == 'log10' and lo <= 0:
        raise ValueError('Log domain must be positive')
    return lo, hi, scale


def ticks(bounds):
    lo, hi, scale = bounds
    if scale == 'log10':
        n = math.ceil(math.log10(lo))
        vals = []
        while 10 ** n <= hi * (1 + 1e-10) and len(vals) < 9:
            vals.append(10 ** n)
            n += max(1, math.ceil((math.log10(hi) - math.log10(lo)) / 7))
        return vals or [lo, hi]
    raw = (hi - lo) / 4
    magnitude = 10 ** math.floor(math.log10(raw))
    step = next(v for v in (1, 2, 2.5, 5, 10) if v * magnitude >= raw) * magnitude
    start = math.ceil(lo / step) * step
    return [start + i * step for i in range(10) if start + i * step <= hi + step * 1e-9]


def map_value(value, bounds, start, length):
    lo, hi, scale = bounds
    if scale == 'log10':
        lo, hi, value = math.log10(lo), math.log10(hi), math.log10(value)
    return start + (value - lo) / (hi - lo) * length


def marker(parent, x, y, style, ident, attrs=None):
    args = dict({'id': ident, 'fill': style['color'], 'stroke': '#FFFFFF', 'stroke-width': .35}, **(attrs or {}))
    r = 1.2
    if style['marker'] == 'circle':
        return element(parent, 'circle', dict(args, cx=x, cy=y, r=r))
    if style['marker'] == 'square':
        return element(parent, 'rect', dict(args, x=x-r, y=y-r, width=2*r, height=2*r))
    points = (f'{x},{y-r*1.4} {x+r*1.3},{y+r} {x-r*1.3},{y+r}' if style['marker'] == 'triangle'
              else f'{x},{y-r*1.4} {x+r*1.4},{y} {x},{y+r*1.4} {x-r*1.4},{y}')
    return element(parent, 'polygon', dict(args, points=points))


def build_chart(spec, base, out, formats=('pdf', 'png')):
    spec, out = copy.deepcopy(spec), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    report, sources, evidence = check_evidence(spec, base)
    if report['errors']:
        raise ValueError('; '.join(report['errors']))
    if not spec.get('case_id'):
        raise ValueError('case_id is required')
    refs = spec.get('evidence', [])
    if not refs:
        raise ValueError('Chart needs evidence for its scientific context and units')
    binding = spec['data']
    src = sources[binding['source']]
    columns, rows = read_table(src['resolved_path'], binding.get('delimiter'))
    xaxis, yaxis = spec['x'], spec['y']
    for axis in (xaxis, yaxis):
        if not axis.get('label') or 'unit' not in axis or axis['column'] not in columns:
            raise ValueError('Each axis needs a source column, a label and an explicit unit (empty for categories/dimensionless)')
    kind = spec.get('kind', 'bar')
    if kind not in ('bar', 'line', 'scatter'):
        raise ValueError('Supported charts: bar, line, scatter')
    if kind == 'bar' and yaxis.get('scale', 'linear') != 'linear':
        raise ValueError('Log bars have no zero baseline; use scatter/line')
    key_column = binding.get('key_column')
    if key_column not in columns:
        raise ValueError('data.key_column must identify a source column')
    keys = [r[key_column] for r in rows]
    if any(not k for k in keys) or len(set(keys)) != len(keys):
        raise ValueError('Every source row needs a nonempty unique key')
    selected = binding.get('keys')
    if selected is not None and (len(set(selected)) != len(selected) or any(k not in keys for k in selected)):
        raise ValueError('Selected data keys are duplicated or absent')
    exclusions = binding.get('exclude', {})
    if any(k not in keys or not isinstance(v, str) or not v.strip() for k, v in exclusions.items()):
        raise ValueError('Excluded keys need an existing row and a reason')
    if selected is not None:
        omitted = set(keys) - set(selected)
        if omitted != set(exclusions):
            raise ValueError('Document every excluded row; do not silently cherry-pick data')
    series_col = spec.get('series_column')
    if series_col and series_col not in columns:
        raise ValueError('Unknown series_column')
    errorspec = spec.get('error')
    if errorspec and (not errorspec.get('label') or not errorspec.get('evidence') or
                      any(e not in evidence for e in errorspec['evidence'])):
        raise ValueError('Error bars need their exact meaning/coverage and source evidence')
    points = []
    for rownum, row in enumerate(rows, 1):
        key = row[key_column]
        if key in exclusions or selected is not None and key not in selected:
            continue
        y = numeric(row[yaxis['column']])
        p = {'key': key, 'row': rownum, 'x_raw': row[xaxis['column']], 'y_raw': row[yaxis['column']],
             'x': row[xaxis['column']] if kind == 'bar' else numeric(row[xaxis['column']]),
             'y': y, 'series': row[series_col] if series_col else 'Observations', 'cells': dict(row)}
        for axis in (xaxis, yaxis):
            if axis.get('unit_column') and row[axis['unit_column']] != axis['unit']:
                raise ValueError('Mixed/mismatched source units; perform documented conversion before plotting')
        if errorspec:
            if 'minus_column' in errorspec:
                minus = numeric(row[errorspec['minus_column']])
                plus = numeric(row[errorspec.get('plus_column', errorspec['minus_column'])])
                if min(minus, plus) < 0:
                    raise ValueError('Error extents must be nonnegative')
                p.update(lower=y-minus, upper=y+plus)
            else:
                p.update(lower=numeric(row[errorspec['lower_column']]), upper=numeric(row[errorspec['upper_column']]))
            if not p['lower'] <= y <= p['upper']:
                raise ValueError('Error interval must enclose its observation')
        points.append(p)
    if not points:
        raise ValueError('No observations remain')
    names = list(dict.fromkeys(p['series'] for p in points))
    styles = spec.get('styles') or {n: {'color': PALETTE[i % len(PALETTE)], 'marker': MARKERS[i % 4]} for i, n in enumerate(names)}
    if set(styles) != set(names):
        raise ValueError('Legend/styles must match the actually plotted series exactly')
    for name, style in styles.items():
        style.setdefault('marker', MARKERS[names.index(name) % 4])
        if not re.fullmatch(r'#[a-fA-F0-9]{6}', style.get('color', '')) or style['marker'] not in MARKERS:
            raise ValueError('Styles need #RRGGBB color and circle/square/triangle/diamond marker')
    c = spec.get('canvas', {})
    width, height, pt = numeric(c.get('width_mm', 112)), numeric(c.get('height_mm', 72)), numeric(c.get('font_pt', 9))
    if width < 65 or height < 50 or pt < 6:
        raise ValueError('Chart is too small; enlarge it instead of shrinking labels')
    yvalues = [p[k] for p in points for k in ('y', 'lower', 'upper') if k in p]
    ydom = domain(yvalues, yaxis, zero=kind == 'bar')
    xdom = None if kind == 'bar' else domain([p['x'] for p in points], xaxis)
    ytick = ticks(ydom)
    left = max(18, max(text_width(f'{v:g}', pt-1) for v in ytick) + 9)
    top, bottom = 8., height - (20 if kind == 'bar' else 17)
    right = width - 5
    if len(names) > 1:
        top = 14.
    if bottom - top < 20 or right-left < 30:
        raise ValueError('Insufficient chart plot area')
    root = ET.Element(f'{{{SVG}}}svg', {'width': f'{width}mm', 'height': f'{height}mm',
            'viewBox': f'0 0 {width} {height}', 'font-family': c.get('font_family', 'DejaVu Sans'), 'role': 'img'})
    element(root, 'title', text=spec.get('title', yaxis['label']))
    element(root, 'rect', {'width': width, 'height': height, 'fill': '#FFFFFF'})
    def layer(ident):
        return element(root, 'g', {'id': ident, f'{{{INK}}}groupmode': 'layer', f'{{{INK}}}label': ident})
    axes, marks, labels, legend = [layer(n) for n in ('axes', 'data-marks', 'data-labels', 'legend')]
    ym = lambda v: map_value(v, ydom, bottom, top-bottom)
    xm = lambda v: map_value(v, xdom, left, right-left)
    for i, value in enumerate(ytick):
        yp = ym(value)
        element(axes, 'path', {'id': f'y-grid-{i}', 'd': f'M{left},{yp} H{right}', 'stroke': '#D9E0E6', 'stroke-width': .18})
        text_element(axes, f'y-tick-{i}', left-2, yp+.9, f'{value:g}', pt-1, 'end')
    element(axes, 'path', {'id': 'axis-lines', 'd': f'M{left},{top} V{bottom} H{right}', 'fill': 'none', 'stroke': '#334155', 'stroke-width': .3})
    if kind != 'bar':
        for i, value in enumerate(ticks(xdom)):
            xp = xm(value)
            element(axes, 'path', {'d': f'M{xp},{bottom} v1', 'stroke': '#334155', 'stroke-width': .3})
            text_element(axes, f'x-tick-{i}', xp, bottom+4.2, f'{value:g}', pt-1, 'middle')
    def axis_label(axis):
        label = axis['label'] + (f" ({axis['unit']})" if axis['unit'] else '')
        return label + (' [log10]' if axis.get('scale') == 'log10' else '')
    xlabel, ylabel = axis_label(xaxis), axis_label(yaxis)
    if text_width(xlabel, pt) > width-8 or text_width(ylabel, pt) > height-8:
        raise ValueError('Axis label too long for this panel; enlarge or use an unambiguous short label')
    text_element(axes, 'x-label', (left+right)/2, height-7, xlabel, pt, 'middle')
    yl = text_element(axes, 'y-label', 4, (top+bottom)/2, ylabel, pt, 'middle')
    yl.set('transform', f'rotate(-90 4 {(top+bottom)/2})')
    if kind == 'bar' and not ydom[0] == 0:
        element(axes, 'path', {'id': 'zero-baseline', 'd': f'M{left},{ym(0)} H{right}', 'stroke': '#334155', 'stroke-width': .4})
    for i, p in enumerate(points):
        xp = left + (i+.5)*(right-left)/len(points) if kind == 'bar' else xm(p['x'])
        yp = ym(p['y'])
        p.update(svg_element=f'datum-{i+1}', x_mm=xp, y_mm=yp)
        attrs = {'data-source-row': p['row'], 'data-source-key': p['key'], 'data-value': p['y_raw']}
        style = styles[p['series']]
        if kind == 'bar':
            bw = (right-left)/len(points)*.58
            if bw < 1.5:
                raise ValueError('Too many bars for this canvas')
            element(marks, 'rect', dict(attrs, id=p['svg_element'], x=xp-bw/2, y=min(yp, ym(0)),
                    width=bw, height=abs(yp-ym(0)), fill=style['color']))
            label = p['x_raw']
            if text_width(label, pt-1) > (right-left)/len(points)-1:
                raise ValueError('Category labels overlap; enlarge panel or shorten labels without changing identity')
            text_element(labels, f'category-{i}', xp, bottom+4.2, label, pt-1, 'middle')
        else:
            marker(marks, xp, yp, style, p['svg_element'], attrs)
        if errorspec:
            lower, upper = ym(p['lower']), ym(p['upper'])
            p.update(lower_mm=lower, upper_mm=upper)
            element(marks, 'path', {'id': f'error-{i+1}', 'd': f'M{xp},{lower} V{upper} M{xp-1.1},{lower} h2.2 M{xp-1.1},{upper} h2.2',
                    'fill': 'none', 'stroke': '#172C3E', 'stroke-width': .35})
        if spec.get('value_labels', kind == 'bar'):
            labely = (ym(p.get('upper', p['y']))-2 if p['y'] >= 0 else ym(p.get('lower', p['y']))+4)
            if labely < 3 or labely > bottom-1 and p['y'] < 0:
                report['warnings'].append('Value label near axis: inspect rendered chart')
            text_element(labels, f'value-{i+1}', xp, labely, p['y_raw'], pt-1, 'middle')
    if kind == 'line':
        for i, name in enumerate(names):
            ps = sorted([p for p in points if p['series'] == name], key=lambda p: p['x'])
            if len({p['x'] for p in ps}) != len(ps):
                raise ValueError('Duplicate x within a line series; do not silently aggregate replicates')
            if len(ps) < 2:
                report['warnings'].append('A line series has only one observation; shown as a point')
            d = 'M' + ' L'.join(f"{p['x_mm']},{p['y_mm']}" for p in ps)
            path = element(marks, 'path', {'id': f'series-{i}', 'd': d, 'fill': 'none', 'stroke': styles[name]['color'], 'stroke-width': .5})
            marks.remove(path)
            marks.insert(0, path)
    if len(names) > 1:
        xx = left
        for i, name in enumerate(names):
            needed = text_width(name, pt-1) + 10
            if xx + needed > right+2:
                raise ValueError('Legend does not fit; enlarge canvas or shorten series labels')
            marker(legend, xx+1, 5, styles[name], f'legend-symbol-{i}')
            text_element(legend, f'legend-label-{i}', xx+4, 6, name, pt-1)
            xx += needed
    if errorspec:
        if text_width(errorspec['label'], pt-1) > width-6:
            raise ValueError('Error-bar explanation too long for canvas')
        text_element(legend, 'error-definition', width/2, height-1.8, errorspec['label'], pt-1, 'middle')
    svg = out/'chart.svg'
    ET.ElementTree(root).write(svg, encoding='utf-8', xml_declaration=True)
    saved = copy.deepcopy(spec)
    for source in saved['sources']:
        source['path'] = str((Path(base)/source['path']).resolve())
    save_json(out/'chart.source.json', saved)
    report.update(case_id=spec['case_id'], points=points, exclusions=exclusions, styles=styles,
                  x_domain=xdom, y_domain=ydom, status='mechanical_checks_passed',
                  scientific_review='pending; source correctness and statistical meaning require review')
    save_json(out/'chart-provenance.json', report)
    if formats:
        exported = export_svg(svg, out, int(c.get('dpi', 300)), formats)
        save_json(out/'export-checks.json', exported)
    else:
        exported = {'status': 'not_requested'}
    return svg, report, exported


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--spec', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--formats', default='pdf,png')
    args = p.parse_args()
    try:
        path = Path(args.spec).resolve()
        formats = tuple(filter(None, args.formats.split(',')))
        if any(f not in ('pdf', 'png', 'tiff', 'eps') for f in formats):
            raise ValueError('Unknown export format')
        svg, report, export = build_chart(load_json(path), path.parent, args.out, formats)
        print(json.dumps({'svg': str(svg), 'export_status': export['status'], 'warnings': report['warnings']}))
        return 0 if export['status'] in ('ok', 'not_requested') else 3
    except Exception as exc:
        save_json(Path(args.out)/'failure.json', {'status': 'failed', 'error': str(exc)})
        print(json.dumps({'status': 'failed', 'error': str(exc)}))
        return 2


if __name__ == '__main__':
    sys.exit(main())
