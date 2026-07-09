# MedIntel AI CRM - Deployment Guide

This document defines the containerization architecture using Docker and Docker Compose.

## Container Layout

```mermaid
graph TD
    Nginx[Nginx Reverse Proxy] --> Frontend[React Container]
    Nginx --> Backend[FastAPI Container]
    Backend --> DB[(PostgreSQL Container)]
```

## Docker Compose Setup

A standard production/staging build spins up:
1. **Frontend**: Static production build of React served via Nginx.
2. **Backend**: FastAPI app served via Uvicorn.
3. **Database**: PostgreSQL with persistent volume mounts.

## Environment Variables Configuration

Copy `.env.example` to `.env` inside the relevant directories and populate:
- `DATABASE_URL`
- `GROQ_API_KEY`
- `SECRET_KEY`
