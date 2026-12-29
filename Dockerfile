FROM python:3.12-slim
WORKDIR /service
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ app/
# The embedding model is put in the image, so the container starts without a download
RUN python -c "from app.model import load_embedding_model; load_embedding_model()"
COPY data/dataset.csv data/dataset.csv
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
