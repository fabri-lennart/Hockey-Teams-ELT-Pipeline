# Base image
FROM python:3.11-slim

# Working directory inside the container
WORKDIR /app

# Install uv for dependency management
RUN pip install uv

# Copy dependency files and sync (cached unless they change)
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen

# Install the Playwright browser (slow, cached before app code)
RUN uv run playwright install --with-deps chromium

# Copy application code last so code changes don't bust the cache
COPY main.py .

# Run the pipeline
CMD ["uv", "run", "python", "main.py"]
