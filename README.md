# Multi-Tenant SaaS Platform with External Integrations

## Overview
A backend system built with FastAPI that supports multi-tenant SaaS features and robust external API integration.

## Features
- Multi-tenant data isolation (database-level)
- JWT-based authentication with role management
- RESTful API endpoints for user and organization operations
- Audit logging for all data modifications
- API rate limiting and input validation
- Webhook processing and async event handling
- External API calls with error handling (mocked)
- Data synchronization and integration health monitoring

## Setup
1. **Clone the repository**
2. **Create and activate a virtual environment:**
   ```bash
   python3.12 -m venv venv
   source venv/bin/activate
   ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Create a `.env` file** (see example below):
   ```env
   DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/saas_db
   SECRET_KEY=your_jwt_secret
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```
5. **Run the application:**
   ```bash
   uvicorn app.main:app --reload
   ```

## API Usage Examples

### Auth
- **Register:** `POST /auth/register`
- **Login:** `POST /auth/login`

### User CRUD
- **List Users:** `GET /users/`
- **Create User:** `POST /users/`
- **Get User:** `GET /users/{user_id}`
- **Update User:** `PUT /users/{user_id}`
- **Delete User:** `DELETE /users/{user_id}`

### Organization CRUD
- **List Orgs:** `GET /organizations/`
- **Create Org:** `POST /organizations/`
- **Get Org:** `GET /organizations/{org_id}`
- **Update Org:** `PUT /organizations/{org_id}`
- **Delete Org:** `DELETE /organizations/{org_id}`

### Integrations
- **Get External User:** `GET /integrations/user-service/{user_id}`
- **Get Payment Subscription:** `GET /integrations/payment-service/{customer_id}`
- **Sync Data:** `POST /integrations/sync/{service}`
- **Integration Health:** `GET /integrations/health`

### Webhooks
- **User Service Webhook:** `POST /webhooks/user-service`
- **Payment Service Webhook:** `POST /webhooks/payment-service`

### Health
- **API Health:** `GET /health`

## Testing

1. **Install pytest:**
   ```bash
   pip install pytest httpx
   ```
2. **Run tests:**
   ```bash
   pytest
   ```

Tests are located in the `tests/` directory and cover authentication, CRUD, integrations, and webhooks.

## Project Structure
```
app/
  main.py
  models/
  api/
  core/
  services/
  db/
  utils/
``` 