from engine import extract,analyze,pdf_text
import fitz
def test_skills(): assert {'Python','SQL','NLP'} <= set(extract('Python SQL TALN')['skills'])
def test_matching():
 r=analyze('Python SQL','Python SQL Docker',False); assert r['found']==['Python','SQL']; assert r['missing']==['Docker']; assert 0<=r['score']<=100
 def_unused=0
def test_pdf():
 d=fitz.open(); p=d.new_page(); p.insert_text((30,30),'Python SQL'); assert 'Python SQL' in pdf_text(d.tobytes())
def test_unknown(): assert analyze('Python','Description générale',False)['coverage'] is None
