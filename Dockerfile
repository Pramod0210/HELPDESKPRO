FROM python:3.11-slim

WORKDIR /app

# 1. Copy everything FIRST 
COPY . .

# 2. Install dependencies + your project
RUN pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
