from transformers import AutoTokenizer
for model in ['google-bert/bert-base-multilingual-cased','openai-community/gpt2']:
 t=AutoTokenizer.from_pretrained(model); text='Stage Data Engineering : Python et SQL'; print(model,t.tokenize(text),t(text)['input_ids'])
