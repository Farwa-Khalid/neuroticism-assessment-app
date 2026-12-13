# ============ Stage 1: build the React frontend ============
# A temporary image with Node.js. Thrown away after the build.
FROM node:24-slim AS frontend
WORKDIR /frontend

# Packages first (cached), then the code. Same idea as Phase 1.
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# ============ Stage 2: the final image (Python backend) ============
FROM python:3.12-slim
WORKDIR /app

COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu \
 && pip install --no-cache-dir -r backend/requirements.txt

# Copy only what the running app needs (not the whole project).
COPY backend/ backend/
COPY model/ model/

# Take ONLY the built files from stage 1.
COPY --from=frontend /frontend/dist /app/frontend/dist

# Tell the backend where the frontend is (read by the code you added).
ENV FRONTEND_DIST=/app/frontend/dist

WORKDIR /app/backend
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]