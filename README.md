# Seat Booking API

A backend API built with **FastAPI**, **PostgreSQL**, **SQLAlchemy**, and **JWT authentication** that handles concurrent seat bookings safely without double bookings.

**Live Demo (Swagger Docs):** https://seat-booking-backend-7u6i.onrender.com/docs

## Features
- User registration and login with `bcrypt` password hashing and JWT bearer tokens
- Protected seat booking and owner-only cancellation
- Concurrency-safe booking using atomic PostgreSQL updates (verified with 20 parallel requests)
- Fully Dockerized with Docker Compose (`app` + `db`)

## Tech Stack
- **Backend:** FastAPI, SQLAlchemy, Pydantic
- **Database:** PostgreSQL
- **Auth:** `bcrypt`, `PyJWT` (`OAuth2PasswordBearer`)
- **Testing:** `pytest`, `httpx` / `TestClient`, `ThreadPoolExecutor`
- **DevOps:** Docker, Docker Compose

## Quick Start (Docker Compose)

1. **Clone the repository**
   ```bash
   git clone https://github.com/yashraj014/seat-booking-backend.git
   cd seat-booking-backend
