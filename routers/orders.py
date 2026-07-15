from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from config import require_admin

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("/checkout", response_model=schemas.OrderOut)
def checkout(req: schemas.CheckoutRequest, db: Session = Depends(get_db)):
    """
    Turns everything in a customer's cart into a real Order (status = pending_payment).
    Call the /payments/pay endpoint next to actually mark it paid.
    """
    cart_items = (
        db.query(models.CartItem)
        .filter(models.CartItem.customer_id == req.customer_id)
        .all()
    )
    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    # Validate stock for every item before creating the order
    for ci in cart_items:
        if ci.product.stock_quantity < ci.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Not enough stock for '{ci.product.name}'",
            )

    total = sum(ci.product.price * ci.quantity for ci in cart_items)

    order = models.Order(
        customer_id=req.customer_id,
        customer_name=req.customer_name,
        customer_phone=req.customer_phone,
        shipping_address=req.shipping_address,
        total_amount=total,
        status=models.OrderStatus.PENDING_PAYMENT,
    )
    db.add(order)
    db.flush()  # get order.id before commit

    for ci in cart_items:
        db.add(
            models.OrderItem(
                order_id=order.id,
                product_id=ci.product_id,
                quantity=ci.quantity,
                price_at_purchase=ci.product.price,
            )
        )
        # reserve stock immediately so two customers can't oversell the same item
        ci.product.stock_quantity -= ci.quantity

    # empty the cart now that it's become an order
    db.query(models.CartItem).filter(models.CartItem.customer_id == req.customer_id).delete()

    db.commit()
    db.refresh(order)
    return order


@router.get("/{order_id}", response_model=schemas.OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.get("/customer/{customer_id}", response_model=List[schemas.OrderOut])
def get_customer_orders(customer_id: str, db: Session = Depends(get_db)):
    return db.query(models.Order).filter(models.Order.customer_id == customer_id).all()


@router.get("/", response_model=List[schemas.OrderOut], dependencies=[Depends(require_admin)])
def list_all_orders(db: Session = Depends(get_db)):
    """Admin dashboard: see every order in the store."""
    return db.query(models.Order).order_by(models.Order.created_at.desc()).all()


@router.put(
    "/{order_id}/status",
    response_model=schemas.OrderOut,
    dependencies=[Depends(require_admin)],
)
def update_order_status(order_id: int, status: models.OrderStatus, db: Session = Depends(get_db)):
    """Admin updates order status, e.g. moving it to 'shipped' or 'delivered'."""
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    order.status = status
    db.commit()
    db.refresh(order)
    return order
