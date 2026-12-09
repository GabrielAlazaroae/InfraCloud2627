FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
EXPOSE 5555
# seed.py maakt login.db met de demo-gebruikers; daarna start de app
CMD ["sh", "-c", "python seed.py && python flask_app_login.py"]
