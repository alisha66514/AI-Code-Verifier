FROM python:3.10-slim
RUN pip install --no-cache-dir pytest==8.3.5
RUN useradd --create-home --uid 1000 runner
USER runner
WORKDIR /work