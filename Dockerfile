# Two targets: `dev` (tests included; Compose mounts the source over it) and `prod`.
FROM python:3.12-slim AS base

WORKDIR /code
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# uid 1000 is usually the host user's too, so files written through the dev bind
# mount are not root's.
RUN useradd --uid 1000 --create-home app

FROM base AS dev

COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt

COPY main ./main
USER app

CMD ["uvicorn", "main.app:app", "--host", "0.0.0.0", "--port", "8000", "--reload", "--reload-dir", "main"]

# Last on purpose: a build without --target gets the production image.
FROM base AS prod

COPY main ./main
USER app

CMD ["uvicorn", "main.app:app", "--host", "0.0.0.0", "--port", "8000"]
