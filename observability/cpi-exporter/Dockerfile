FROM python:3.12-slim
RUN pip install --no-cache-dir prometheus-client==0.21.1
COPY exporter.py /srv/exporter.py
USER nobody
CMD ["python", "/srv/exporter.py"]
