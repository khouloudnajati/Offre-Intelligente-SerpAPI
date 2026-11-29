"""Run all experiments, select on validation only, export a local inference model."""
import subprocess,sys,json,shutil
from pathlib import Path
from prepare_dataset import main as prepare

def main():
 prepare(); root=Path('models'); root.mkdir(exist_ok=True)
 def run(mode,prefix,model):
  out=root/mode
  subprocess.run([sys.executable,'train_models.py','--mode',mode,'--model',str(model),'--output',str(out),*sum(([f'--{s}',f'training_data/{prefix}_{s}.jsonl'] for s in ['train','validation','test']),[])],check=True)
  return json.loads((out/'metrics.json').read_text())
 results={'cpt':run('cpt','cpt','google-bert/bert-base-multilingual-cased')}
 for mode in ['fine-tuning','lora','linear-probing']: results[mode]=run(mode,'pairs',root/'cpt')
 best=max(['fine-tuning','lora','linear-probing'],key=lambda m:results[m]['validation_f1_macro'])
 from transformers import AutoModelForSequenceClassification,AutoTokenizer
 if best=='lora':
  from peft import AutoPeftModelForSequenceClassification
  model=AutoPeftModelForSequenceClassification.from_pretrained(root/best).merge_and_unload()
 else: model=AutoModelForSequenceClassification.from_pretrained(root/best)
 model.save_pretrained(root/'selected'); AutoTokenizer.from_pretrained(root/best).save_pretrained(root/'selected')
 (root/'comparison.json').write_text(json.dumps({'selected':best,'synthetic':True,'results':results},indent=2))
if __name__=='__main__': main()
