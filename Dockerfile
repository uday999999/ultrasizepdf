FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

# Install Pango/HarfBuzz (for fast, low-RAM WeasyPrint PDF rendering) + Noto Indic fonts for all 22 Indian languages
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpango-1.0-0 \
    libpangoft2-1.0-0 \
    libharfbuzz0b \
    libffi-dev \
    libcairo2 \
    fonts-noto-core \
    fonts-noto-ui-core \
    fonts-noto-extra \
    fonts-noto-cjk \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pyproject.toml ./
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir \
    fastapi>=0.115.0 \
    "uvicorn[standard]>=0.32.0" \
    python-multipart>=0.0.12 \
    pypdf>=5.0.0 \
    google-genai>=3.8.0 \
    markdown>=3.7 \
    python-docx>=1.1.2 \
    pillow>=11.0.0 \
    pypdfium2>=4.30.0 \
    openpyxl>=3.1.5 \
    weasyprint>=62.0

COPY app.py pipeline.py pages.py payments.py seo_pages.py guides.py ledger.py ./
COPY static ./static

EXPOSE 8000

CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}"]
