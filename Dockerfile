FROM python:3.14-slim@sha256:22eafb370920ad8b429e0aec3fff433e0669968519f5d60469d83729c138b28b AS api
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
WORKDIR /app
COPY services/api/requirements-lock.txt /tmp/requirements-lock.txt
RUN apt-get update && apt-get upgrade -y --no-install-recommends \
    && apt-get purge -y python3-setuptools python3-msgpack python3-urllib3 python3-jaraco.context python3-wheel \
    && rm -rf /var/lib/apt/lists/* \
    && python -m pip uninstall -y setuptools msgpack urllib3 \
    && python -m pip install --no-cache-dir -r /tmp/requirements-lock.txt \
    && python -m pip check \
    && if [ -d /usr/lib/python3/dist-packages ]; then find /usr/lib/python3/dist-packages -mindepth 1 -maxdepth 1 -type d \( -iname 'setuptools*' -o -iname 'pkg_resources*' -o -iname 'msgpack*' -o -iname 'urllib3*' -o -iname 'wheel*' -o -iname 'jaraco.context*' \) -exec rm -rf {} +; rm -rf /usr/lib/python3/dist-packages/jaraco/context; fi \
    && rm -rf /usr/local/lib/python3.14/site-packages/pip /usr/local/lib/python3.14/site-packages/pip-*.dist-info /usr/local/lib/python3.14/ensurepip/_bundled/setuptools-*.whl /usr/local/lib/python3.14/ensurepip/_bundled/pip-*.whl /usr/local/bin/pip /usr/local/bin/pip3 /usr/local/bin/pip3.14 \
    && python -c "import importlib.metadata as m, importlib.util; expected={'setuptools':'78.1.1','msgpack':'1.2.3','urllib3':'2.8.0','jaraco.context':'6.1.0','wheel':'0.46.2'}; assert all(m.version(k)==v for k,v in expected.items()), 'pinned runtime package verification failed'; assert importlib.util.find_spec('pip') is None, 'pip should not be in the runtime image'" \
    && useradd --uid 10001 --create-home --user-group ain \
    && mkdir -p /app/.local && chown 10001:10001 /app/.local
ARG RELEASE_REVISION=working-tree
LABEL org.opencontainers.image.revision=$RELEASE_REVISION
ENV AIN_RELEASE_REVISION=$RELEASE_REVISION
COPY services services
COPY agents agents
COPY rag rag
COPY optimization optimization
COPY pipelines pipelines
COPY ml ml
COPY infra infra
COPY docs docs
RUN mkdir -p /observer /intake-status
USER 10001:10001
EXPOSE 8002
CMD ["python","-m","uvicorn","services.api.main:app","--host","0.0.0.0","--port","8002","--workers","1","--log-config","infra/request-logging.json","--no-access-log"]

FROM node:24-alpine@sha256:da569d43a16b0fb87cfd57abdbf55e8bf7175a19683ebca4328bbddb68061a4c AS web
WORKDIR /app
RUN apk upgrade --no-cache \
    && addgroup -g 10001 ain && adduser -D -u 10001 -G ain ain \
    && rm -rf /usr/local/lib/node_modules/npm /usr/local/bin/npm /usr/local/bin/npx
ARG RELEASE_REVISION=working-tree
LABEL org.opencontainers.image.revision=$RELEASE_REVISION
COPY apps/web apps/web
COPY scripts/dev.mjs scripts/api-proxy.mjs scripts/api-transport.mjs scripts/runtime-config.mjs scripts/local-https.mjs scripts/security-headers.mjs scripts/check-environment.mjs scripts/
USER 10001:10001
EXPOSE 8080
CMD ["node","scripts/dev.mjs"]
