FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app app
USER nobody
# The admin and journal endpoints are unauthenticated: local demo only.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
