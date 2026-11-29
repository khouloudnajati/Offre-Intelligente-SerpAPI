"""Local lexical baselines, Word2Vec and retrieval; no CV persistence."""
from functools import lru_cache
from pathlib import Path
import re, numpy as np
from sklearn.feature_extraction.text import CountVectorizer,TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from catalog import OFFERS
from advice import PLAN, improvement
ROOT=Path(__file__).resolve().parent

def tokenize(text):
 return re.findall(r'[\w]+(?:[+#]+)?',text.casefold())

def lexical(a,b,kind='bow'):
 try:
  cls=CountVectorizer if kind=='bow' else TfidfVectorizer
  v=cls(tokenizer=tokenize,token_pattern=None).fit_transform([a,b]); return float(cosine_similarity(v)[0,1])
 except ValueError: return 0.

@lru_cache(maxsize=1)
def word_model():
 from gensim.models import Word2Vec
 corpus=[tokenize(o['desc']) for o in OFFERS]+[tokenize(k+' '+ ' '.join(v)) for k,v in PLAN.items()]
 return Word2Vec(corpus,vector_size=48,window=4,min_count=1,sg=1,workers=1,seed=42,epochs=40)

def word_similarity(a,b):
 try:
  m=word_model().wv
  def vec(t):
   vs=[m[w] for w in tokenize(t) if w in m]; return np.mean(vs,axis=0) if vs else None
  x,y=vec(a),vec(b)
  return float(cosine_similarity([x],[y])[0,0]) if x is not None and y is not None else None
 except ImportError: return None

@lru_cache(maxsize=1)
def knowledge():
 docs=[(k,k+' : '+v[0]+'. Exercice : '+v[1]+'.') for k,v in PLAN.items()]
 vectorizer=TfidfVectorizer(tokenizer=tokenize,token_pattern=None); matrix=vectorizer.fit_transform([v for _,v in docs]); return docs,vectorizer,matrix

def retrieve(skills):
 docs,v,m=knowledge(); result=[]
 for skill in skills:
  scores=cosine_similarity(v.transform([skill]),m)[0]; i=int(scores.argmax())
  if docs[i][0].casefold()==skill.casefold() and scores[i]>0: result.append({'source':'Guide local / '+docs[i][0],'text':docs[i][1]})
  else:
   a,b=improvement(skill); result.append({'source':'Conseil générique (hors index)','text':skill+' : '+a+'. '+b})
 return result
