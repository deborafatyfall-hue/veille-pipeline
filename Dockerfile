FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=Europe/Paris

WORKDIR /app

COPY collect.py db.py drafts.py feeds.txt run_pipeline.sh ./
RUN chmod +x ./run_pipeline.sh

CMD ["./run_pipeline.sh"]
