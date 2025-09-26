FROM python:3.11-slim

WORKDIR .

COPY requirements.txt .
RUN pip install -r requirements.txt
# RUN pip install --no-cache-dir -r requirements.txt

COPY app/ app/
COPY data/ data/

EXPOSE ${API_PORT}

CMD ["sh", "-c", "uvicorn app.main:app --reload --host 0.0.0.0 --port ${API_PORT}"]
#CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${API_PORT}"]
