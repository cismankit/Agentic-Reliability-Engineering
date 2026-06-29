FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY are/ are/
COPY shared/ shared/
COPY data/ data/
COPY fixtures/ fixtures/
COPY logs/ logs/
COPY stage0_bare_loop/ stage0_bare_loop/
COPY stage1_guardrails/ stage1_guardrails/
COPY task/ task/

EXPOSE 8080

CMD ["python", "-m", "are.mcp_remote"]
