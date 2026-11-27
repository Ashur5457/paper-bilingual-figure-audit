#!/usr/bin/env python3
import argparse,json,re
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import Table
p=argparse.ArgumentParser();p.add_argument('docx');p.add_argument('--out',required=True);p.add_argument('--assets',required=True);p.add_argument('--role',choices=['ms','si'],default='ms');a=p.parse_args()
d=Document(a.docx);out=Path(a.out).resolve();out.parent.mkdir(parents=True,exist_ok=True); assets=Path(a.assets).resolve();assets.mkdir(parents=True,exist_ok=True)
sections=[]; tables=[]; figures=[]; warnings=[]; sec={'id':a.role+'-0','title_en':'','title_zh':'','blocks':[]};sections.append(sec)
pattern=r'\b(?:Fig(?:ure)?\.?\s*|Table\s+)(?:S\s*)?\d+[a-z]?\b'
for n,el in enumerate(d.element.body):
    if el.tag==qn('w:p'):
        para=Paragraph(el,d); en=para.text; style=para.style.name if para.style else ''; bid=f'{a.role}-p{n}'
        if en.strip() and style.startswith('Heading'):
            sec={'id':bid,'title_en':en,'title_zh':'','blocks':[]};sections.append(sec)
        elif en.strip():
            sec['blocks'].append({'id':bid,'type':'paragraph','en':en,'zh':'','refs':re.findall(pattern,en)})
        if el.xpath('.//m:oMath') or el.xpath('.//m:oMathPara'): warnings.append(f'{bid}: inspect original Office Math; text extraction may be incomplete')
        for b in el.xpath('.//a:blip'):
            rid=b.get(qn('r:embed'))
            if rid and rid in d.part.related_parts:
                part=d.part.related_parts[rid]; path=assets/f'{a.role}-{n}-{len(figures)+1}{Path(str(part.partname)).suffix}';path.write_bytes(part.blob)
                figures.append({'id':f'candidate-{a.role}-{len(figures)+1}','group':'si' if a.role=='si' else 'main','image':str(path),'caption_en':'','caption_zh':'','source':f'{Path(a.docx).name}, block {n}','verified':False})
            else: warnings.append(f'{bid}: unembedded or unavailable image')
    elif el.tag==qn('w:tbl'):
        t=Table(el,d);tables.append({'id':f'candidate-table-{a.role}-{len(tables)+1}','title_en':'','title_zh':'','headers_en':[],'rows':[[c.text for c in r.cells] for r in t.rows]});warnings.append(f'Table at block {n}: confirm caption, merged cells, headers and numbering')
    elif el.tag!=qn('w:sectPr'): warnings.append(f'Inspect nonstandard body node {n}: {el.tag}')
if d.element.xpath('.//w:ins') or d.element.xpath('.//w:del'): warnings.append('Tracked revisions present; inspect separately')
if d.element.xpath('.//w:txbxContent'): warnings.append('Text boxes present; inspect separately')
result={'meta':{'title':Path(a.docx).stem,'source':str(Path(a.docx).resolve()),'si_scope':'Unverified','audit_notes':warnings},'sections':sections,'figures':figures,'tables':tables,'references':[]};out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(f'{out}: {sum(len(s["blocks"]) for s in sections)} text blocks, {len(figures)} image candidates, {len(tables)} table candidates; verify manually')
