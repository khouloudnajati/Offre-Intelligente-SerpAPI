"""Optional local model; no network access at inference."""
from pathlib import Path
from functools import lru_cache
@lru_cache
def load():
 from transformers import AutoTokenizer,AutoModelForSequenceClassification
 path=Path(__file__).parent/'models'/'selected'
 return AutoTokenizer.from_pretrained(path,local_files_only=True),AutoModelForSequenceClassification.from_pretrained(path,local_files_only=True).eval()
def predict(cv,offer):
 if not (Path(__file__).parent/'models'/'selected'/'config.json').exists(): return None
 import torch
 tok,model=load()
 with torch.no_grad():
  return float(model(**tok(cv+' [SEP] '+offer,return_tensors='pt',truncation=True,max_length=256)).logits.softmax(-1)[0,1])
