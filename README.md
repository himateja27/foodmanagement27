# FoodHub Full-Stack Ordering Application

FoodHub preserves the existing responsive React experience and adds a layered Django REST backend, SQLite persistence, JWT authentication, transactional cart/order APIs, and a Gemini-powered agent with local SQLite vector retrieval.

## Architecture

```text
frontend/
  src/
    components/ai/       Floating assistant UI
    pages/               Home, auth, details, cart, checkout
    context/             Auth and cart contexts
    services/            Axios, food, cart, order, AI services
    hooks/               Frontend hooks
    styles/
backend/
  config/                Django settings and root routes
  accounts/              User, JWT, profile, validators, auth services
  products/              Food API, filtering service, seed command
  cart/                  Protected SQLite cart and totals service
  orders/                Transactional order API and purchase snapshots
  ai_agent/              Gemini service, controlled tools, RAG, vector store
  restaurants/           Restaurant ownership, staff, menu operations
  common/                Pagination and API exception layers
```

Each domain separates models, serializers, services, views, and URLs. React consumes services instead of accessing Django models or trusting frontend prices.

## Prerequisites

- Python 3.10+
- Node.js 20+
- npm 10+
- SQLite 3 (normally bundled with Python)
- A Google Gemini API key for live AI responses

## Backend Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` with local values:

```dotenv
DJANGO_SECRET_KEY=a-long-random-secret
DEBUG=true
FRONTEND_URL=http://localhost:5173
REDIS_URL=
GEMINI_API_KEY=your-gemini-key
GEMINI_MODEL=gemini-3.1-flash-lite
```

Obtain `GEMINI_API_KEY` from Google AI Studio, keep it only in `backend/.env`, and never put it in `VITE_*` variables. Supported Gemini model names can be selected with `GEMINI_MODEL` without changing business logic.

Initialize the database:

```bash
python manage.py migrate
python manage.py seed_foods
python manage.py createsuperuser
python manage.py migrate
python manage.py seed_foods
# Development convenience:
python manage.py runserver
# ASGI/WebSocket server:
daphne -b 0.0.0.0 -p 8000 config.asgi:application
```

The seed command is idempotent and rebuilds the `VectorDocument` SQLite index. The API runs at `http://localhost:8000`.

## Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Set `VITE_API_URL=http://localhost:8000/api` and `VITE_WS_URL=ws://localhost:8000` when using non-default endpoints. Vite runs at `http://localhost:5173`.

## Realtime / WebSockets

Daphne serves both HTTP and WebSockets. Configured private endpoints are:

```text
/ws/orders/<order_id>/
/ws/delivery/<order_id>/
/ws/notifications/
/ws/support/<conversation_id>/
```

React connects through the reusable `useWebSocket` hook. The hook validates JSON, deduplicates event IDs, reconnects with bounded exponential backoff, and closes sockets when components unmount. No JWT is placed in a WebSocket URL. The server authenticates the HttpOnly refresh cookie, validates `Origin`, verifies user/order/conversation ownership, and rejects terminal order tracking sessions.

Important events are persisted as `Notification` records. WebSockets deliver immediate updates, while the REST endpoint restores notifications for offline users or reconnects.

With an empty `REDIS_URL`, local development uses Django's in-memory channel layer. Production and multi-process development should use:

```dotenv
REDIS_URL=redis://localhost:6379/0
```

On macOS, install and start Redis with:

```bash
brew install redis
brew services start redis
redis-cli ping
```

The project configures `channels-redis` automatically when `REDIS_URL` is set. This environment did not provide a Redis daemon, so Redis-backed multi-process communication is configured and dependency-tested but was not live-tested here.

## JWT and Session Strategy

- Access tokens last 15 minutes and remain in frontend memory.
- Refresh tokens last 7 days and rotate on refresh.
- The refresh token is sent as an HttpOnly, SameSite cookie; it is never exposed to React storage.
- The refresh cookie is `Secure` when `DEBUG=false` and CORS uses `credentials: true`.
- Logout blacklists the refresh token and deletes the cookie.
- Passwords are Django-hashed and are never stored in LocalStorage.
- `session/restore/` quietly restores a session; `token/refresh/` remains the explicit refresh API.

For production, use HTTPS, a strong `DJANGO_SECRET_KEY`, `DEBUG=false`, and a deployment-specific allowed origin/host configuration.

## API Endpoints

```text
POST   /api/auth/register/
POST   /api/auth/login/
POST   /api/auth/session/restore/
POST   /api/auth/token/refresh/
POST   /api/auth/logout/
GET    /api/auth/profile/
PATCH  /api/auth/profile/

GET    /api/foods/
GET    /api/foods/<id>/
GET    /api/foods/categories/
GET    /api/foods/search/
GET    /api/foods/vegetarian/
GET    /api/foods/non-vegetarian/

GET    /api/cart/
POST   /api/cart/add/
PATCH  /api/cart/update/<item_id>/
DELETE /api/cart/remove/<item_id>/
DELETE /api/cart/clear/

POST   /api/orders/create/
GET    /api/orders/
GET    /api/orders/<id>/
GET    /api/orders/<id>/status/
POST   /api/orders/<id>/transition/

GET/POST  /api/restaurants/
GET       /api/restaurants/manage/
GET/POST  /api/restaurants/<id>/menu/
PATCH     /api/restaurants/<id>/menu/<food_id>/

POST   /api/ai/chat/
GET    /api/ai/conversations/<id>/
```

Food queries support `search`, `category`, `type`/`food_type`, `min_price`, `max_price`, `min_rating`, `sort`, pagination, and available-item filtering.

## Roles, Restaurants, and Orders

Users have one backend-controlled role: `CUSTOMER`, `RESTAURANT_OWNER`, `RESTAURANT_STAFF`, `DELIVERY_PARTNER`, or `ADMIN`. Public registration always creates a customer; role elevation is handled through trusted administration, never a client registration field.

Every food and order belongs to a restaurant. Restaurant operators may manage only restaurants where they are the owner or an explicit staff member. The cart now enforces one restaurant per fulfillment order and rejects mixed kitchens. Existing catalogue data was migrated to `FoodHub Kitchen` using a historical data migration.

Restaurant staff can move orders only through valid transitions: placed/confirmed to accepted or rejected, accepted to preparing, and preparing to ready for pickup. Delivery transitions require a real assignment and are intentionally not enabled in this phase.

The React navigation now includes Restaurants, customer-only My Orders, and Kitchen Dashboard for restaurant owners/staff. Order creation, menu toggles, accept/reject, and preparation actions use Django APIs with backend permissions.

## Validation and Orders

Django revalidates all submitted registration, profile, cart, and checkout values. Registration passwords require at least eight characters, uppercase, lowercase, a number, and a special character. Mobile numbers require exactly ten digits and pincodes exactly six digits.

Order creation locks cart lines in a database transaction, rechecks availability and database prices, saves purchase-time `OrderItem` prices, calculates delivery and totals in Django, creates the order, and then clears the user's cart. React sends no trusted price or total.

## Gemini RAG Agent

The agent uses the official `google-genai` SDK and explicit Gemini function declarations. Available controlled tools are:

- `search_food`
- `recommend_food`
- `get_food_details`
- `add_to_cart`
- `get_cart_summary`
- `get_order_status`
- `get_order_history`

Menu records are indexed as normalized embeddings in SQLite `VectorDocument` rows. RAG retrieval supplies relevant food context to Gemini, while all model arguments are validated and dispatched through Django ORM service functions. Gemini cannot execute SQL or supply a user ID. Personal tools use `request.user` and deny cross-user access.

`add_to_cart` prepares a pending action only. The conversation persists that action and the frontend presents explicit Confirm/Cancel controls. The cart is mutated only after a second authenticated request confirms the pending action. The agent never processes real payments.

AI requests are limited by message length, daily conversation limits, request throttling, a four-tool-loop ceiling, and a 30-second Gemini timeout. Provider failures return a controlled API error rather than a fake success response.

## Tests

```bash
cd backend
.venv/bin/python manage.py test accounts products cart orders ai_agent -v 2
.venv/bin/python manage.py check
DEBUG=false SECURE_SSL_REDIRECT=true .venv/bin/python manage.py check --deploy

cd ../frontend
npm run lint
npm run build
```

Backend tests cover strict registration, duplicate rejection, role exposure, login, protected profile access, refresh, logout blacklisting, catalog search/filtering, restaurant ownership, menu authorization, one-restaurant cart enforcement, order transitions, authoritative totals, order creation/history/status, empty-cart rejection, AI history, vector RAG retrieval, tool schema, confirmation-gated cart actions, real Channels handshakes, cookie authentication, origin rejection, private order ownership, terminal order rejection, notification delivery, message validation, and disconnect cleanup.

Gemini orchestration is unit-tested with a controlled mock. A live successful Gemini response additionally requires a valid, active `GEMINI_API_KEY`; the backend never fabricates an AI answer when the provider is missing or unavailable.
