#!/usr/bin/env python3
"""Synthetic interface demonstration; writes generated outputs only to --out."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from common import digest, save_json
from abstract import build_abstract


def make_specs(out):
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    here = Path(__file__).resolve().parent
    lines = (here/'source.txt').read_text(encoding='utf-8').splitlines()
    sources = [{'id': 'text', 'path': str(here/'source.txt'), 'version': 'synthetic-v1', 'sha256': digest(here/'source.txt')},
               {'id': 'table', 'path': str(here/'data.csv'), 'version': 'synthetic-v1', 'sha256': digest(here/'data.csv')}]
    evidence = [{'id': f'e{i+1}', 'source': 'text', 'locator': {'kind': 'lines', 'start': i+1}, 'excerpt': line}
                for i, line in enumerate(lines)]
    base = {'case_id': 'synthetic-membrane-demo', 'sources': sources, 'evidence': evidence}
    diagram = dict(base, canvas={'width_mm': 112, 'height_mm': 60, 'font_pt': 9, 'dpi': 300, 'font_family': 'DejaVu Sans'},
        nodes=[{'id': 'feed', 'label': 'Tracer\nfeed', 'x': 4, 'y': 19, 'w': 25, 'h': 20, 'evidence': ['e3'], 'color': '#E1F0F7'},
               {'id': 'membrane', 'label': 'Membrane', 'x': 44, 'y': 19, 'w': 26, 'h': 20, 'evidence': ['e3'], 'color': '#E8F3EE'},
               {'id': 'permeate', 'label': 'Collected\npermeate', 'x': 85, 'y': 19, 'w': 25, 'h': 20, 'evidence': ['e3'], 'color': '#F9ECE2'}],
        claims=[{'id': 'c1', 'subject': 'feed', 'predicate': 'flow', 'object': 'membrane', 'evidence': ['e3']},
                {'id': 'c2', 'subject': 'membrane', 'predicate': 'flow', 'object': 'permeate', 'evidence': ['e3']}],
        edges=[{'id': 'feed-flow', 'claim': 'c1'}, {'id': 'out-flow', 'claim': 'c2'}],
        legend={'x': 6, 'y': 51}, notes=[{'x': 6, 'y': 9, 'text': 'Matched comparison at 10 min', 'font_pt': 8, 'evidence': ['e3']},
                                      {'x': 36, 'y': 51, 'text': 'Schematic; not to scale', 'font_pt': 7, 'presentation_only': True}])
    chart = dict(base, kind='bar', data={'source': 'table', 'key_column': 'id'},
        x={'column': 'condition', 'label': 'Condition', 'unit': ''},
        y={'column': 'mean', 'label': 'Tracer in permeate', 'unit': 'mg/L', 'unit_column': 'unit'},
        error={'minus_column': 'sd', 'label': 'Mean and SD; n = 3 per condition', 'evidence': ['e4']},
        canvas={'width_mm': 112, 'height_mm': 69, 'font_pt': 9, 'dpi': 300})
    spec = dict(base, title={'text': 'Coated membranes: lower tracer in collected permeate', 'evidence': ['e5', 'e6']},
        canvas={'width_mm': 260, 'height_mm': 170, 'font_pt': 9.5, 'dpi': 300}, story={
          'question': {'text': 'Does coating lower tracer passage at a fixed collection time?', 'evidence': ['e2']},
          'method': {'text': 'Compare coated and control membranes under the same 10 min collection protocol.', 'evidence': ['e3'],
                     'visual': {'kind': 'diagram', 'path': 'diagram.json'}},
          'result': {'text': 'Reported concentration is lower for the coated condition.', 'evidence': ['e4', 'e5'],
                     'visual': {'kind': 'chart', 'path': 'chart.json'}},
          'conclusion': {'text': 'Lower measured tracer at 10 min; these data do not establish durability or a molecular mechanism. SYNTHETIC EXAMPLE.', 'evidence': ['e1', 'e6']}})
    for name, value in [('diagram', diagram), ('chart', chart), ('abstract', spec)]:
        save_json(out/(name+'.json'), value)
    return out/'abstract.json'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    path = make_specs(Path(args.out)/'specs')
    result = build_abstract(path, Path(args.out)/'artifacts')
    print(json.dumps(result, indent=2))
    sys.exit(0 if result['status'] == 'built_pending_review' else 3)
