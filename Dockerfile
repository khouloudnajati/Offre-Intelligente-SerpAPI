FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && python -m spacy download fr_core_news_md
COPY . .
EXPOSE 8501
CMD ["streamlit","run","app.py","--server.address=0.0.0.0"]
