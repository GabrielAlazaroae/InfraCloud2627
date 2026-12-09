FROM python:3.12-slim
WORKDIR /app
# eerst enkel requirements.txt: de pip-laag blijft in de cache zolang de dependencies niet wijzigen
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# daarna pas de code: een codewijziging bouwt enkel deze laag opnieuw
COPY . .
EXPOSE 5555
# seed.py maakt login.db met de demo-gebruikers; daarna start de app
CMD ["sh", "-c", "python seed.py && python flask_app_login.py"]
