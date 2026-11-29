from advanced import lexical,retrieve,tokenize
from engine import analyze

def test_bow(): assert lexical('Python SQL','Python SQL') > .99

def test_retrieval(): assert retrieve(['SQL'])[0]['source']=='Guide local / SQL'

def test_tokens(): assert 'c++' in tokenize('C++ Python')

def test_integration():
 r=analyze('Python','Python SQL',False); assert 'bow' in r and 'word2vec' in r and 'SQL' in r['tips'][0]
