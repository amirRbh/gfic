FROM python:3.12-slim
WORKDIR /app
COPY backend/ backend/
COPY research/ research/
COPY scripts/ scripts/
RUN pip install --no-cache-dir -e backend
WORKDIR /app/backend
CMD ["uvicorn", "gfic.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
