FROM gcr.io/kctf-docker/challenge@sha256:d884e54146b71baf91603d5b73e563eaffc5a42d494b1e32341a5f76363060fb as prod_env

RUN truncate -s0 /tmp/preseed.cfg && \
       (echo "tzdata tzdata/Areas select Europe" >> /tmp/preseed.cfg) && \
       (echo "tzdata tzdata/Zones/Europe select Kazan" >> /tmp/preseed.cfg) && \
       debconf-set-selections /tmp/preseed.cfg && \
       rm -f /etc/timezone /etc/localtime

RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive DEBCONF_NONINTERACTIVE_SEEN=true \
       apt-get install -yq --no-install-recommends \
       curl ca-certificates socat gnupg lsb-release tzdata \
    && curl -fsSL https://deb.nodesource.com/setup_lts.x | bash - \
    && apt-get install -yq --no-install-recommends nodejs

RUN wget https://repo.mongodb.org/apt/ubuntu/dists/focal/mongodb-org/5.0/multiverse/binary-amd64/mongodb-org-server_5.0.8_amd64.deb \
    && wget https://repo.mongodb.org/apt/ubuntu/dists/focal/mongodb-org/5.0/multiverse/binary-amd64/mongodb-org-shell_5.0.8_amd64.deb

RUN dpkg -i ./mongodb-org-server_5.0.8_amd64.deb \
    && dpkg -i ./mongodb-org-shell_5.0.8_amd64.deb \
    && apt-get install -f \
    && mkdir -p /data/db

RUN rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/* \
    && rm -f ./mongodb-org-*.deb

FROM node:16-bullseye as deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm set progress=false && npm config set depth 0 \
    && npm install

FROM node:lts-alpine as builder
WORKDIR /app
COPY . .
COPY --from=deps /app/node_modules ./node_modules
RUN npm run build-linux

FROM prod_env
WORKDIR /app

COPY --from=builder /app/build ./build
COPY --from=builder /app/.env ./.env
COPY --from=builder /app/package.json ./package.json
COPY --from=builder /app/node_modules ./node_modules

CMD kctf_setup && cd /app \
    && (mongod > /dev/null 2> /dev/null &) \
    && (kctf_drop_privs node /app/build/index.js &) \
    && (kctf_drop_privs node /app/build/telegrambot.js)