# Étape 1 : Utiliser une image de base Python 3.10
FROM python:3.10-bullseye

# Étape 2 : Installer les dépendances système nécessaires
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    gnupg \
    ca-certificates \
    apt-transport-https \
    lsb-release \
    gnupg2 \
    && rm -rf /var/lib/apt/lists/*

# Étape 3 : Ajouter le certificat Zscaler, l’utiliser puis le supprimer
COPY zscaler.pem /tmp/zscaler.pem
RUN cp /tmp/zscaler.pem /usr/local/share/ca-certificates/ZscalerRootCertificate.crt && \
    chmod 644 /usr/local/share/ca-certificates/ZscalerRootCertificate.crt && \
    update-ca-certificates && \
    rm /tmp/zscaler.pem

# Étape 4 : Ajouter les clés GPG de Microsoft et les sources de paquet
RUN curl -sSL https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor -o /etc/apt/trusted.gpg.d/microsoft.gpg && \
    curl -sSL https://packages.microsoft.com/config/debian/11/prod.list -o /etc/apt/sources.list.d/mssql-release.list

# Étape 5 : Mettre à jour les sources et installer msodbcsql18
RUN apt-get update && ACCEPT_EULA=Y apt-get install -y msodbcsql17

# Étape 6 : Installer les dépendances Python pour ton application
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Étape 7 : Copier le code de l'application
COPY .. /app
WORKDIR /app

# Étape 8 : Exposer le port de l'application
EXPOSE 8000

# Étape 9 : Démarrer l'application FastAPI avec Uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]