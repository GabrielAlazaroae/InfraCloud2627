FROM python:3.12-slim
WORKDIR /app
# sqlite3-client in de image, zodat login.db in de container bekeken kan worden
RUN apt-get update && apt-get install -y --no-install-recommends sqlite3 \
    && rm -rf /var/lib/apt/lists/*
# eerst enkel requirements.txt: de pip-laag blijft in de cache zolang de dependencies niet wijzigen
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# daarna pas de code: een codewijziging bouwt enkel deze laag opnieuw
COPY . .
# de database staat in /data: een volume dat meerdere containers kunnen delen
ENV DB_PATH=/data/login.db
RUN mkdir -p /data
VOLUME /data
EXPOSE 5555
# seed.py maakt login.db met de demo-gebruikers; daarna start de app
CMD ["sh", "-c", "python seed.py && python flask_app_login.py"]
