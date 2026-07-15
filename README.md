# Chunky Fashion — Backend API

A backend for your clothing store: shopping cart, checkout, payments, and an
admin panel for managing products. Built with **Python + FastAPI**, runs
locally on your laptop, no extra services required.

## 1. Setup (one-time)

You need Python 3.9+ installed. Then, from this folder:

```bash
# create a virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate

# install dependencies
pip install -r requirements.txt
```

## 2. Run the server

```bash
uvicorn main:app --reload
```

The API is now running at **http://127.0.0.1:8000**

A database file `chunky_fashion.db` (SQLite) is created automatically the
first time you run it — no database setup needed.

## 3. Explore & test the API

Open **http://127.0.0.1:8000/docs** in your browser. FastAPI auto-generates
an interactive page where you can try every endpoint right from the browser.

## 4. Admin access

Managing products and viewing all orders requires an admin key sent as a
header: `X-Admin-Key: change-this-secret-key`

**Change this before going live** — either edit `ADMIN_API_KEY` in
`config.py`, or set an environment variable:

```bash
export CHUNKY_ADMIN_KEY="something-only-you-know"
```

## 5. Typical flow

1. Admin adds products → `POST /admin/products` (needs admin key)
2. Customer browses → `GET /products`
3. Customer adds to cart → `POST /cart/add`
4. Customer views cart → `GET /cart/{customer_id}`
5. Customer checks out → `POST /orders/checkout` (creates an Order, reserves stock)
6. Customer pays → `POST /payments/pay` (marks order as PAID)
7. Admin updates shipping status → `PUT /orders/{order_id}/status`

`customer_id` can be anything that uniquely identifies a shopper for now —
a device ID, email, or phone number. You can wire up real user accounts
with passwords later if you want.

## 6. Payments — important note

`routers/payments.py` currently uses a **mock payment gateway** that always
succeeds, so you can build and test your whole app before signing up for a
real payment provider. The file has comments showing exactly how to swap in
**Stripe** or **Razorpay** when you're ready to accept real money.

## 7. Connecting your frontend

Whatever you build the storefront in (React, plain HTML, a mobile app),
just call this API's URL, e.g. `fetch("http://127.0.0.1:8000/products")`.
CORS is already open (`allow_origins=["*"]`) so this works during
development — restrict it to your real domain before deploying.

## 8. Project structure

```
chunky_fashion_backend/
├── main.py              # app entrypoint, wires everything together
├── database.py          # SQLite connection setup
├── models.py             # database tables (Product, CartItem, Order, OrderItem)
├── schemas.py            # request/response data shapes
├── config.py              # admin key auth
├── routers/
│   ├── products.py       # browse products + admin product CRUD
│   ├── cart.py            # add/update/remove cart items
│   ├── orders.py          # checkout, order history, order status
│   └── payments.py        # mock payment processing
└── requirements.txt
```

## 9. Next steps as you grow

- Swap SQLite for PostgreSQL when you outgrow a single file (just change
  `SQLALCHEMY_DATABASE_URL` in `database.py`).
- Replace the mock payment gateway with Stripe/Razorpay.
- Add real customer accounts with passwords if you want logins instead of
  a freeform `customer_id`.
- Deploy to a host like Render, Railway, or a VPS when ready to go live.
