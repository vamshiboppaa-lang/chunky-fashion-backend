from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from models import OrderStatus


# ---------- Product ----------

class ProductBase(BaseModel):
    name: str
    description: str = ""
    price: float
    size: str = ""
    color: str = ""
    image_url: str = ""
    stock_quantity: int = 0


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    size: Optional[str] = None
    color: Optional[str] = None
    image_url: Optional[str] = None
    stock_quantity: Optional[int] = None
    is_active: Optional[int] = None


class ProductOut(ProductBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    is_active: int
    created_at: datetime


# ---------- Cart ----------

class CartAddItem(BaseModel):
    customer_id: str
    product_id: int
    quantity: int = 1


class CartItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    product_id: int
    quantity: int
    product: ProductOut


class CartOut(BaseModel):
    customer_id: str
    items: List[CartItemOut]
    total_amount: float


# ---------- Orders ----------

class CheckoutRequest(BaseModel):
    customer_id: str
    customer_name: str
    customer_phone: str
    shipping_address: str


class OrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    product_id: int
    quantity: int
    price_at_purchase: float


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    customer_id: str
    customer_name: str
    customer_phone: str
    shipping_address: str
    total_amount: float
    status: OrderStatus
    payment_reference: str
    created_at: datetime
    items: List[OrderItemOut]


# ---------- Payments ----------

class PaymentRequest(BaseModel):
    order_id: int
    payment_method: str = "card"  # "card", "upi", "cod" etc.


class PaymentResponse(BaseModel):
    order_id: int
    status: str
    payment_reference: str
    message: str
