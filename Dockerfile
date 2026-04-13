FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . .

# Build vector store at image build time
RUN python -c "from app.ingestion.vectorstore import build_vectorstore; build_vectorstore(force=True)"

# Disable Streamlit file watcher to avoid torchvision import noise from
# transformers vision modules that sentence-transformers pulls in transitively.
ENV STREAMLIT_SERVER_FILE_WATCHER_TYPE=none

EXPOSE 8501

CMD ["streamlit", "run", "app/ui/streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]
