FROM python:3.11-slim

WORKDIR /smena/
COPY src/requirements.txt .

RUN pip install --upgrade pip
RUN pip install -r requirements.txt --no-cache-dir

COPY /src/ .

EXPOSE 8000

CMD alembic -c db/alembic.ini revision --autogenerate -m 'init' ; alembic -c db/alembic.ini upgrade head ; python main.py