ARG BUILD_FROM=ghcr.io/hassio-addons/base-python:3.12
FROM $BUILD_FROM

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY python/ /app/

COPY run.sh /run.sh
RUN chmod a+x /run.sh

CMD [ "/run.sh" ]
