"""Synthetic source-preserving update and raw-observation examples; no official answers."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(SKILL/'scripts'))
from common import digest, load_json, parse_svg, save_json, svg_ids
from update_chart import update_chart
from chart import build_chart

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out',required=True)
args=parser.parse_args()
out=Path(args.out).resolve(); out.mkdir(parents=True,exist_ok=True)
subprocess.run([sys.executable,'-B',str(SKILL/'examples/run_scene_example.py'),'--out',str(out/'before')],check=True)
original=out/'before/artifacts/graphical-abstract.svg'
old=SKILL/'examples/data.csv'
new=out/'updated-data.csv'
new.write_text('id,condition,mean,sd,unit,n\ncontrol,Control,0.60,0.08,mg/L,3\ncoated,Coated,0.20,0.03,mg/L,3\n',encoding='utf-8')
request=out/'update-request.txt'
request.write_text('SYNTHETIC EXAMPLE. Replace the two reported means and SDs using updated-data.csv; preserve all unrelated objects.\nThe unchanged concentration axis is 0 to 1 mg/L at local SVG y=87 to y=48; mean and SD, n=3 per condition.\n',encoding='utf-8')
ids=svg_ids(parse_svg(original).getroot())
spec={'case_id':'synthetic-local-chart-update','expected_sha256':digest(original),'dpi':300,
      'sources':[{'id':i,'path':str(p),'sha256':digest(p)} for i,p in [('old',old),('new',new),('request',request)]],
      'evidence':[{'id':'request','source':'request','locator':{'kind':'lines','start':1},'excerpt':'Replace the two reported means and SDs'},
                  {'id':'axis','source':'request','locator':{'kind':'lines','start':2},'excerpt':'0 to 1 mg/L'},
                  {'id':'new-value','source':'new','locator':{'kind':'table','row':1,'column':'mean'},'excerpt':'0.60'}],
      'update_evidence':['request','new-value'],
      'y_axis':{'domain':[0,1],'coordinates':[87,48],'unit':'mg/L','evidence':['axis']},
      'original_data':{'source':'old','key_column':'id','value_column':'mean','error_column':'sd','unit_column':'unit'},
      'data':{'source':'new','key_column':'id','value_column':'mean','error_column':'sd','unit_column':'unit'},
      'error_definition':'Reported mean and SD; n=3 per condition',
      'items':[{'key':k,'mark':'bar-'+k,'error':'sd-'+k,'expected_error_path':ids['sd-'+k].get('d'),
                'cap_width':3.6,'value_label':'mean-'+k,'label_offset':-2.5} for k in ['control','coated']]}
save_json(out/'update.json',spec)
result=update_chart(original,out/'update.json',out/'after')
shutil.copyfile(out/'before/source-facts.json',out/'after/original-source-facts.json')
save_json(out/'after/example-scope.json',{'synthetic':True,'conclusion_check':'Coated is still lower; original nonnumeric headline remains supported. No other objects need changing.'})

raw=out/'paired-observations.csv'
raw.write_text('id,subject,condition,value,unit\np1a,P1,Before,0.80,mg/L\np2a,P2,Before,0.50,mg/L\np3a,P3,Before,0.50,mg/L\np4a,P4,Before,0.70,mg/L\np1b,P1,After,0.40,mg/L\np2b,P2,After,0.55,mg/L\np3b,P3,After,0.30,mg/L\np4b,P4,After,0.45,mg/L\n',encoding='utf-8')
notes=out/'paired-notes.txt'
notes.write_text('SYNTHETIC paired measurements in mg/L; the same subject ID identifies the before and after observations. Four subjects have two measurements each. Each row is an observation.\n',encoding='utf-8')
chart={'case_id':'synthetic-raw-paired-observations','kind':'dot','pair_column':'subject','pair_evidence':['design'],
       'sources':[{'id':i,'path':str(p),'sha256':digest(p)} for i,p in [('data',raw),('notes',notes)]],
       'evidence':[{'id':'design','source':'notes','locator':{'kind':'lines','start':1},'excerpt':'same subject ID'}],
       'data':{'source':'data','key_column':'id'},
       'x':{'column':'condition','label':'Matched observations','unit':''},
       'y':{'column':'value','label':'Concentration','unit':'mg/L','unit_column':'unit','domain':[0,1]},
       'caption':{'text':'n = 4 pairs; line = same subject','evidence':['design']},
       'canvas':{'width_mm':112,'height_mm':78,'font_pt':10.5,'dpi':300}}
save_json(out/'paired-chart.json',chart)
build_chart(chart,out,out/'paired')
print('Synthetic data examples built. Review before/after and paired/chart.pdf and PNG before delivery.')
