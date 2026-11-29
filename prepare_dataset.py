"""Synthetic benchmark, grouped by domain; no real CVs or personal data."""
import json
from pathlib import Path
DOMAINS=[('data','Python SQL Spark Airflow'),('web','HTML CSS JavaScript React'),('réseau','Linux Cisco TCP/IP Windows Server'),('BI','Excel Power BI DAX Reporting'),('backend','Java Spring PostgreSQL REST'),('IA','PyTorch NLP BERT TensorFlow'),('cloud','AWS Docker Kubernetes Terraform'),('mobile','Kotlin Android Flutter Dart'),('ERP','Odoo Python XML PostgreSQL'),('sécurité','SIEM Firewall Audit Cryptographie')]
def main():
 root=Path('training_data'); root.mkdir(exist_ok=True)
 for split,domains in [('train',DOMAINS[:6]),('validation',DOMAINS[6:8]),('test',DOMAINS[8:])]:
  rows=[]; corpus=[]
  for i,(domain,skills) in enumerate(domains):
   other=domains[(i+1)%len(domains)][1]
   for j in range(12):
    offer=f'Offre {domain} : compétences recherchées {skills}. Mission {j+1}.'
    for label,cvskills in [(1,skills),(0,other)]:
     cv=f'CV : projet {j+1}, compétences {cvskills}.'
     rows.append({'text':cv+' [SEP] '+offer,'label':label})
    corpus.append({'text':offer})
  for prefix,data in [('pairs',rows),('cpt',corpus)]:
   (root/f'{prefix}_{split}.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in data),encoding='utf8')
if __name__=='__main__': main()
