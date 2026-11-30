FROM python:3.12-alpine
WORKDIR /app
COPY exporter.py .
USER 65534:65534
EXPOSE 9100
CMD ["python", "-u", "exporter.py"]
