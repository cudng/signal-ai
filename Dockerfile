FROM python:3.12-slim

WORKDIR /app

# Install the package + its dependencies from pyproject.toml (single source of truth).
COPY pyproject.toml ./
COPY signalai ./signalai
RUN pip install --no-cache-dir .

# Input CSV and outputs/ are provided via mounted volumes at runtime.
# Secrets (GEMINI_API_KEY, Telegram) come from --env-file/-e, never baked into the image.
ENTRYPOINT ["python", "-m", "signalai"]
CMD ["run"]
