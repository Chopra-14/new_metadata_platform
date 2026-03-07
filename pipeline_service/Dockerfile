FROM python:3.11

WORKDIR /app

# copy pipeline code
COPY . .

# # copy dataset folder
# COPY ../data /data

RUN pip install --no-cache-dir pandas requests

CMD ["python", "run_pipeline.py"]