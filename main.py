from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
import models  # noqa: F401  (import so SQLAlchemy registers the tables)
from routers import products, cart, orders, payments

# Creates chunky_fashion.db and all tables automatically on first run
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Chunky Fashion API",
    description="Backend for the Chunky Fashion clothing store: cart, checkout, payments, and admin product management.",
    version="1.0.0",
)

# Allow your frontend (web app, mobile app, etc.) to call this API.
# Tighten allow_origins to your real domain before going live.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(payments.router)


@app.get("/")
def root():
    return {"message": "Chunky Fashion API is running. Visit /docs for interactive API docs."}
