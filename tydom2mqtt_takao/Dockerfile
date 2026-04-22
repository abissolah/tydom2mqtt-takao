ARG BUILD_FROM=ghcr.io/home-assistant/amd64-base:3.20
FROM ${BUILD_FROM}

WORKDIR /app

COPY tydom2mqtt_takao/run.sh /run.sh
COPY app/ /app/

RUN apk add --no-cache python3 py3-pip \
    && chmod +x /run.sh \
    && pip3 install --no-cache-dir -r /app/requirements.txt

CMD ["/run.sh"]
