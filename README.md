# Digital Twin

Production-ready MVP boilerplate for an AI system that will simulate a person's personality and memories from uploaded documents.

Business logic is intentionally not implemented yet. This repository establishes the application architecture, service boundaries, configuration, and local runtime.

## Stack

- Frontend: Next.js 15, TypeScript, TailwindCSS, shadcn/ui-style components
- Backend: FastAPI, Python 3.12
- Database: PostgreSQL
- Vector database: ChromaDB
- Embeddings: `sentence-transformers/all-MiniLM-L6-v2`
- LLM provider: OpenRouter API

## Structure

```text
frontend/
backend/
docker-compose.yml
```

## Getting Started

1. Copy environment files:

```bash
cp frontend/.env.example frontend/.env.local
cp backend/.env.example backend/.env
```

2. Start the stack:

```bash
docker compose up --build
```

3. Open:

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs
- ChromaDB: http://localhost:8001

## Notes

- Authentication is not implemented yet, but backend dependencies and frontend auth boundaries are prepared.
- Domain logic is represented by services and repositories with placeholders.
- Database migrations are not added yet; SQLAlchemy models are scaffolded for future migrations.

## Document Upload

The backend exposes `POST /api/v1/documents/upload` for multipart uploads of `txt`, `pdf`, and `docx` files.

Uploaded files are stored under `/data/uploads/{user_id}/`, document metadata is written to PostgreSQL, extracted text is chunked, embeddings are generated with `sentence-transformers/all-MiniLM-L6-v2`, and chunks are stored in ChromaDB with document and user metadata.
