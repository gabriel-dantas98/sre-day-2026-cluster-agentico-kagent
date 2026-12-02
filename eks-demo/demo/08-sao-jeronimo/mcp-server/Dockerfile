FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY server.py .
ENV RUNBOOK_CORPUS=/corpus
EXPOSE 8000
# FastMCP streamable-http defaults to 8000
CMD ["python", "server.py"]
