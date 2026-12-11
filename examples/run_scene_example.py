"""Synthetic object-based interface example; never an official case answer."""
from pathlib import Path
import csv
import json
import sys
import xml.etree.ElementTree as ET
import argparse

skill=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(skill/'scripts'))
from common import SVG, INK, digest, save_json
from bind_scene import bind_scene
from figure import element, text_element

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out',required=True)
args=parser.parse_args()
out=Path(args.out).resolve()
out.mkdir(parents=True,exist_ok=True)
source=skill/'examples/source.txt'
table=skill/'examples/data.csv'
rows=list(csv.DictReader(table.open(encoding='utf-8')))
width,height=220,112
ink,blue,grey='#172C3E','#0072B2','#89939E'
svg=ET.Element(f'{{{SVG}}}svg',{'width':f'{width}mm','height':f'{height}mm','viewBox':f'0 0 {width} {height}',
                             'font-family':'DejaVu Sans','role':'img'})
element(svg,'title',text='Lower tracer measured with a coated membrane')
element(svg,'desc',text='Synthetic example. Matched control/coated membrane flow schematics, measured means and supplied SD. Shapes are schematic and not to scale.')
element(svg,'rect',{'id':'page-background','width':width,'height':height,'fill':'white','data-presentation':'true','data-purpose':'page background'})
defs=element(svg,'defs')
arrow=element(defs,'marker',{'id':'flow-arrow','viewBox':'0 -1.4 3.2 2.8','markerWidth':3.2,'markerHeight':2.8,
                           'refX':3.2,'refY':0,'orient':'auto','markerUnits':'userSpaceOnUse'})
element(arrow,'path',{'d':'M0,-1.2 L3.2,0 L0,1.2 Z','fill':ink})

def layer(name,evidence):
    return element(svg,'g',{'id':name,f'{{{INK}}}groupmode':'layer',f'{{{INK}}}label':name,'data-evidence':evidence,'data-role':name})
def text(parent,ident,x,y,value,pt=10.5,anchor='start',color=ink):
    return text_element(parent,ident,x,y,value,pt,anchor,color)
def line(parent,ident,x1,y1,x2,y2,color=ink,arrowhead=False,stroke=.45):
    return element(parent,'path',{'id':ident,'d':f'M{x1},{y1} L{x2},{y2}','stroke':color,'stroke-width':stroke,
                                  'fill':'none',**({'marker-end':'url(#flow-arrow)'} if arrowhead else {})})

header=layer('question','e2')
text(header,'headline',8,10,'Lower tracer measured with a coated membrane',14).set('data-evidence','e5 e6')
text(header,'question-text',8,19,'Does coating change tracer passage at 10 min?',10.5)
line(header,'header-rule',8,24,212,24,'#D9E2EA',stroke=.3)

method=layer('method','e3')
text(method,'method-heading',8,33,'01  Matched membrane tests',11.5,color=blue)
text(method,'feed-label',25,42,'Feed',10.5,'middle')
text(method,'outlet-label',91,42,'Permeate',10.5,'middle')
for i,row in enumerate(rows):
    cy=53+i*24
    key=row['id']
    lane=element(method,'g',{'id':key+'-experiment','data-evidence':'e3','data-condition':row['condition']})
    # These shapes encode roles only, not an undocumented apparatus or pore geometry.
    element(lane,'circle',{'id':key+'-feed','cx':25,'cy':cy,'r':4.3,'fill':'#EDF5F9','stroke':'#7D9BAD','stroke-width':.4})
    line(lane,key+'-in-flow',31,cy,52,cy,arrowhead=True)
    element(lane,'rect',{'id':key+'-membrane','x':55,'y':cy-7,'width':5,'height':14,'fill':grey})
    if key=='coated':
        element(lane,'rect',{'id':'coating-layer','x':53,'y':cy-7,'width':2,'height':14,'fill':blue})
    line(lane,key+'-out-flow',63,cy,84,cy,arrowhead=True)
    element(lane,'circle',{'id':key+'-permeate','cx':91,'cy':cy,'r':4.3,'fill':'#EDF5F9','stroke':'#7D9BAD','stroke-width':.4})
    text(lane,key+'-label',57.5,cy+12,row['condition'],11,'middle')
element(method,'rect',{'x':8,'y':94,'width':3,'height':2.5,'fill':grey})
text(method,'membrane-key',13,96.3,'Membrane',8.5)
element(method,'rect',{'x':38,'y':94,'width':3,'height':2.5,'fill':blue})
text(method,'coating-key',43,96.3,'Coating',8.5)
text(method,'scale-note',8,101.4,'Flow schematics; not to scale',8.5,color='#526471')

result=layer('result','e4 e5')
text(result,'result-heading',119,33,'02  Measured tracer at 10 min',11.5,color=blue)
text(result,'unit-label',119,42,'Concentration (mg/L)',10.5)
left,right,top,bottom=128,210,48,87
for tick in (0,.5,1):
    yy=bottom-(bottom-top)*tick
    line(result,'grid-'+str(tick),left,yy,right,yy,'#D9E2EA',stroke=.25)
    text(result,'tick-'+str(tick),left-3,yy+1,f'{tick:g}',9,'end')
line(result,'baseline',left,bottom,right,bottom,stroke=.35)
mappings=[]
for i,row in enumerate(rows):
    mean,sd=float(row['mean']),float(row['sd'])
    x=147+i*40
    y=bottom-(bottom-top)*mean
    low=bottom-(bottom-top)*(mean-sd)
    high=bottom-(bottom-top)*(mean+sd)
    color=grey if row['id']=='control' else blue
    element(result,'rect',{'id':'bar-'+row['id'],'x':x-8,'y':y,'width':16,'height':bottom-y,'fill':color,
                           'data-row':i+1,'data-value':row['mean'],'data-unit':row['unit']})
    element(result,'path',{'id':'sd-'+row['id'],'d':f'M{x},{low} V{high} M{x-1.8},{low} h3.6 M{x-1.8},{high} h3.6',
                          'stroke':ink,'stroke-width':.45,'fill':'none','data-source-sd':row['sd']})
    text(result,'mean-'+row['id'],x,high-2.5,row['mean'],13,'middle')
    text(result,'condition-'+row['id'],x,bottom+5,row['condition'],11,'middle')
    mappings.append({'svg_id':'bar-'+row['id'],'source':'data.csv','row':i+1,'source_cells':row,
                     'x_mm':x,'y_mm':y,'height_mm':bottom-y,'sd_low_mm':low,'sd_high_mm':high})
text(result,'error-caption',168,100,'Mean and SD; n = 3 per condition',9.5,'middle')

conclusion=layer('conclusion','e1 e6')
line(conclusion,'footer-rule',8,104,212,104,'#D9E2EA',stroke=.3)
text(conclusion,'limit',8,109,'Durability and molecular mechanism are not established by these data.',8.5)
text(conclusion,'synthetic-label',212,109,'SYNTHETIC EXAMPLE',8,'end',blue)
path=out/'graphical-abstract-revised.svg'
ET.ElementTree(svg).write(path,encoding='utf-8',xml_declaration=True)
lines=source.read_text(encoding='utf-8').splitlines()
facts={'case_id':'synthetic-membrane-demo','dpi':300,
       'sources':[{'id':'text','path':str(source),'version':'synthetic-v1','sha256':digest(source)},
                  {'id':'table','path':str(table),'version':'synthetic-v1','sha256':digest(table)}],
       'evidence':[{'id':f'e{i+1}','source':'text','locator':{'kind':'lines','start':i+1},'excerpt':line}
                   for i,line in enumerate(lines)]}
save_json(out/'source-facts.json',facts)
save_json(out/'table-mappings.json',{'source_sha256':digest(table),'mappings':mappings})
result=bind_scene(path,out/'source-facts.json',out/'artifacts')
print(json.dumps(result,indent=2))
