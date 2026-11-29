"""Offline experiments on user-supplied JSONL; never train on imported CVs automatically."""
import argparse,json
from pathlib import Path

def main():
 p=argparse.ArgumentParser(); p.add_argument('--mode',choices=['cpt','fine-tuning','lora','linear-probing'],required=True); p.add_argument('--train',required=True); p.add_argument('--validation',required=True); p.add_argument('--test',required=True); p.add_argument('--model',default='google-bert/bert-base-multilingual-cased'); p.add_argument('--output',required=True); p.add_argument('--epochs',type=int,default=2); a=p.parse_args()
 import torch
 from transformers import AutoTokenizer,AutoModelForMaskedLM,AutoModelForSequenceClassification,Trainer,TrainingArguments,DataCollatorForLanguageModeling,DataCollatorWithPadding
 from sklearn.metrics import accuracy_score,f1_score
 from peft import LoraConfig,get_peft_model,TaskType
 tok=AutoTokenizer.from_pretrained(a.model); mlm=a.mode=='cpt'
 def read(path): return [json.loads(x) for x in Path(path).read_text(encoding='utf8').splitlines() if x.strip()]
 splits=[read(x) for x in [a.train,a.validation,a.test]]
 keys=[{r['text'].strip().casefold() for r in rows} for rows in splits]
 if any(not rows for rows in splits) or any(keys[i]&keys[j] for i,j in [(0,1),(0,2),(1,2)]): raise ValueError('Splits vides ou textes dupliqués entre splits')
 class Data(torch.utils.data.Dataset):
  def __init__(self,rows): self.rows=rows
  def __len__(self): return len(self.rows)
  def __getitem__(self,i):
   r=self.rows[i]; x=tok(r['text'],truncation=True,max_length=256)
   if not mlm: x['labels']=int(r['label'])
   return x
 model=AutoModelForMaskedLM.from_pretrained(a.model) if mlm else AutoModelForSequenceClassification.from_pretrained(a.model,num_labels=2)
 if a.mode=='linear-probing':
  for param in model.base_model.parameters(): param.requires_grad=False
 if a.mode=='lora': model=get_peft_model(model,LoraConfig(task_type=TaskType.SEQ_CLS,r=8,lora_alpha=16,lora_dropout=.05,target_modules=['query','value']))
 collator=DataCollatorForLanguageModeling(tok,mlm_probability=.15) if mlm else DataCollatorWithPadding(tok)
 def metrics(pred):
  y=pred.predictions.argmax(-1); return {'accuracy':accuracy_score(pred.label_ids,y),'f1_macro':f1_score(pred.label_ids,y,average='macro',zero_division=0)}
 args=TrainingArguments(output_dir=a.output,num_train_epochs=a.epochs,per_device_train_batch_size=4,per_device_eval_batch_size=4,learning_rate=2e-5 if a.mode in ['cpt','fine-tuning'] else 2e-4,seed=42,report_to='none',eval_strategy='epoch',save_strategy='epoch',load_best_model_at_end=True)
 trainer=Trainer(model=model,args=args,train_dataset=Data(splits[0]),eval_dataset=Data(splits[1]),data_collator=collator,compute_metrics=None if mlm else metrics)
 trainer.train(); trainer.save_model(a.output); tok.save_pretrained(a.output); result=trainer.evaluate(Data(splits[2]),metric_key_prefix='test'); result.update(trainer.evaluate(Data(splits[1]),metric_key_prefix='validation')); result['trainable_parameters']=sum(x.numel() for x in model.parameters() if x.requires_grad); Path(a.output,'metrics.json').write_text(json.dumps(result,indent=2)); print(result)
if __name__=='__main__': main()
