# Xəttat API: self-contained CPU image. The int8 ONNX model (4 MB) is inside, no checkpoints or GPU needed.
#   docker build -t xettat .
#   docker run -p 8000:8000 xettat
#   curl -X POST localhost:8000/restore -H 'Content-Type: application/json' -d '{"text": "seher"}'
#   API docs: http://localhost:8000/docs
FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app/src:/app MODEL_DIR=/app/model THREADS=1
WORKDIR /app
COPY serve/requirements.txt serve/requirements.txt
RUN pip install -r serve/requirements.txt
COPY src ./src
COPY serve ./serve
COPY web/model/meta.json web/model/vocab.json web/model/model.int8.onnx ./model/
RUN useradd --create-home --uid 10001 xettat && python -c "import xettat.onnx_restorer"
USER xettat
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
CMD ["uvicorn", "serve.app:app", "--host", "0.0.0.0", "--port", "8000"]
