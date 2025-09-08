# -------------------
# Stage 1: Backend
# -------------------
FROM python:3.11-slim AS backend

WORKDIR /app/backend

# Install Python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source
COPY backend /app/backend

# -------------------
# Stage 2: Frontend
# -------------------
FROM node:20 AS frontend

WORKDIR /app/frontend

# Install frontend deps
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install --legacy-peer-deps

# Copy frontend source
COPY frontend /app/frontend

# -------------------
# Stage 3: Final
# -------------------
FROM python:3.11-slim

WORKDIR /app

# Copy backend from stage 1
COPY --from=backend /app/backend /app/backend

# Copy frontend from stage 2
COPY --from=frontend /app/frontend /app/frontend

# Install dependencies again (backend)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Expose backend (8000) & frontend (3000)
EXPOSE 8000 3000

# Default command: run backend & frontend
CMD ["sh", "-c", "uvicorn backend.api.main:app --host 0.0.0.0 --port 8000 & node frontend/server.js"]
