# Esqueleto. Não publique nem aplique até completar agent.py e piná-lo por digest.
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY agent.py .
# O harness byo exige command no manifesto; este ENTRYPOINT é o fallback da imagem.
ENTRYPOINT ["python", "-m", "agent"]
