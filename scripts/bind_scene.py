#!/usr/bin/env python3
"""Bind an authored scientific SVG to its actual evidence, preserve it and export.

Checks source coverage and delivery structure, not biological truth or aesthetics.
This route supports scientific spatial scenes without imposing a box layout.
"""
import argparse
import copy
import json
import re
from pathlib import Path
import shutil
import sys
from common import check_evidence, clear_failure, digest, export_svg, load_json, parse_svg, save_json, svg_ids, svg_locations, svg_size_mm

ROLES = {'question', 'method', 'result', 'conclusion'}
DRAWABLE = {'path', 'rect', 'circle', 'ellipse', 'polygon', 'polyline', 'line', 'text', 'tspan', 'textPath', 'image', 'use'}
NON_DISPLAY = {'defs', 'metadata', 'title', 'desc', 'style', 'clipPath', 'mask', 'marker', 'pattern', 'symbol'}


def bind_scene(source_svg, spec_path, out, formats=('pdf', 'png')):
    source_svg, spec_path, out = Path(source_svg).resolve(), Path(spec_path).resolve(), Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    spec = load_json(spec_path)
    report, sources, evidence = check_evidence(spec, spec_path.parent)
    errors, warnings = report['errors'], report['warnings']
    if not spec.get('case_id'):
        errors.append('case_id is required')
    tree = parse_svg(source_svg)
    root = tree.getroot()
    ids, locations = svg_ids(root), svg_locations(root)
    width, height, size_basis = svg_size_mm(root)
    mappings, roles = [], {}
    raster = []
    hidden_objects = []

    def walk(node, inherited_evidence=(), inherited_role=None, decorative=False, hidden=False):
        if not isinstance(node.tag, str):
            return
        tag = node.tag.split('}')[-1]
        if tag in NON_DISPLAY:
            return
        style = dict(re.findall(r'([\w-]+)\s*:\s*([^;]+)', node.get('style', '')))
        display = style.get('display', node.get('display', '')).strip()
        visibility = style.get('visibility', node.get('visibility', '')).strip()
        opacity = style.get('opacity', node.get('opacity', '1')).strip()
        hidden = hidden or display == 'none' or visibility in ('hidden', 'collapse') or opacity in ('0', '0.0', '0%')
        if 'data-evidence' in node.attrib:
            refs = tuple(node.get('data-evidence', '').split())
            if not refs or any(e not in evidence for e in refs):
                errors.append(f'{node.get("id", locations[node])}: unknown or empty data-evidence')
            decorative = False
        else:
            refs = inherited_evidence
        if 'data-presentation' in node.attrib:
            decorative = node.get('data-presentation') == 'true'
            if decorative and not node.get('data-purpose', '').strip():
                errors.append(f'{node.get("id", locations[node])}: presentation-only element needs data-purpose')
        role = node.get('data-role', inherited_role)
        if 'data-role' in node.attrib:
            if role not in ROLES:
                errors.append(f'Unknown narrative role {role!r}')
            else:
                roles.setdefault(role, []).append(node.get('id', locations[node]))
        # A qualifier in a nested span can have different evidence from its label.
        own_text = (node.text or '') + ''.join(child.tail or '' for child in node)
        is_text = tag in ('text', 'tspan', 'textPath')
        if tag in DRAWABLE and (not is_text or own_text.strip()):
            key = node.get('id', locations[node])
            if not refs and not decorative:
                errors.append(f'{key}: scientific object has no evidence; bind it or mark a real presentation-only purpose')
            mapping = {'id': key, 'selector': locations[node], 'tag': tag,
                       'evidence': list(refs), 'role': role, 'presentation_only': decorative, 'hidden': hidden}
            if hidden:
                hidden_objects.append(key)
            if decorative:
                mapping['purpose'] = node.get('data-purpose', 'inherited presentation group')
            if is_text:
                mapping['text'] = ' '.join(own_text.split())
            if tag == 'image':
                raster.append(key)
            mappings.append(mapping)
        for child in node:
            walk(child, refs, role, decorative, hidden)

    walk(root)
    required = spec.get('required_roles', sorted(ROLES))
    if not isinstance(required, list) or any(r not in ROLES for r in required):
        errors.append('required_roles must be a list of narrative role names')
    else:
        actual_roles = {m['role'] for m in mappings if m['evidence'] and not m['presentation_only'] and not m['hidden']}
        missing = sorted(set(required)-actual_roles)
        if missing:
            errors.append('Narrative roles without evidence-bound visible content: '+', '.join(missing))
    if not any(m['tag'] in ('text', 'tspan', 'textPath') and not m['presentation_only'] for m in mappings):
        warnings.append('No evidence-bound editable text found; do not equate outlined/raster text with editable labels')
    if raster:
        warnings.append('Raster base/assets remain pixels: '+', '.join(raster))
    report.update(case_id=spec.get('case_id'), source_svg_sha256=digest(source_svg),
                  source_spec_sha256=digest(spec_path), elements=mappings, narrative_roles=roles,
                  dimensions_mm=[width, height], size_basis=size_basis, raster_objects=raster,
                  hidden_objects=hidden_objects,
                  visibility_scope='Inline display/visibility/opacity only; stylesheets, clipping, paint, occlusion and geometry require actual preview review',
                  scientific_review='pending', visual_review='pending')
    if errors:
        report['status'] = 'failed'
        save_json(out/'provenance.json', report)
        raise ValueError('; '.join(errors))
    target = out/'graphical-abstract.svg'
    if source_svg != target:
        shutil.copyfile(source_svg, target)
    saved = copy.deepcopy(spec)
    for source in saved.get('sources', []):
        source['path'] = str((spec_path.parent/source['path']).resolve())
    save_json(out/'source-facts.json', saved)
    report['status'] = 'source_coverage_checked_pending_review'
    save_json(out/'provenance.json', report)
    save_json(out/'changes.json', {'case_id': spec['case_id'], 'action': 'bind and export authored scientific scene',
        'input_svg_sha256': digest(source_svg), 'output_svg_sha256': digest(target),
        'source_svg_preserved_exactly': True, 'human_confirmation': 'not obtained'})
    exports = export_svg(target, out, int(spec.get('dpi', 300)), formats) if formats else {'status': 'not_requested'}
    save_json(out/'export-checks.json', exports)
    clear_failure(out)
    return {'status': 'built_pending_review' if exports['status'] in ('ok', 'not_requested') else 'partial',
            'svg': str(target), 'source_bound_objects': sum(not m['presentation_only'] for m in mappings),
            'warnings': warnings}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--svg', required=True)
    parser.add_argument('--spec', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--formats', default='pdf,png')
    args = parser.parse_args()
    try:
        formats = tuple(filter(None, args.formats.split(',')))
        if any(f not in ('pdf', 'png', 'tiff', 'eps') for f in formats):
            raise ValueError('Unsupported format')
        result = bind_scene(args.svg, args.spec, args.out, formats)
        print(json.dumps(result, ensure_ascii=False))
        sys.exit(0 if result['status'] == 'built_pending_review' else 3)
    except Exception as exc:
        save_json(Path(args.out)/'failure.json', {'status': 'failed', 'error': str(exc)})
        print(json.dumps({'status': 'failed', 'error': str(exc)}, ensure_ascii=False))
        sys.exit(2)
