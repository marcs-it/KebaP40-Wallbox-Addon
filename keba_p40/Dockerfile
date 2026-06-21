ARG BUILD_FROM=ghcr.io/home-assistant/amd64-addon-base:latest
FROM $BUILD_FROM

WORKDIR /app

# Python installieren
RUN apk add --no-cache python3 py3-pip

# Python requirements installieren
COPY requirements.txt .
RUN pip3 install --no-cache-dir --break-system-packages -r requirements.txt

# Python Code kopieren
COPY python/ /app/

# Startscript
COPY run.sh /run.sh
RUN chmod a+x /run.sh

CMD [ "/run.sh" ]
