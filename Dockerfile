FROM python:3.12-alpine

WORKDIR /app
COPY app.py ./

ENV PORT=3022
ENV SERVICE_NAME=test-python-application
ENV LOG_FILE_PATH=/app/logs/test-python-application.log

EXPOSE 3022

CMD ["python", "app.py"]
