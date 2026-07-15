from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db

router = APIRouter(prefix="/cart", tags=["Cart"])


@router.post("/add", response_model=schemas.CartItemOut)
def add_to_cart(item: schemas.CartAddItem, db: Session = Depends(get_db)):
    product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
    if not product or not product.is_active:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.stock_quantity < item.quantity:
        raise HTTPException(status_code=400, detail="Not enough stock available")

    # If this product is already in the customer's cart, just bump the quantity
    existing = (
        db.query(models.CartItem)
        .filter(
            models.CartItem.customer_id == item.customer_id,
            models.CartItem.product_id == item.product_id,
        )
        .first()
    )
    if existing:
        existing.quantity += item.quantity
        db.commit()
        db.refresh(existing)
        return existing

    cart_item = models.CartItem(**item.model_dump())
    db.add(cart_item)
    db.commit()
    db.refresh(cart_item)
    return cart_item


@router.get("/{customer_id}", response_model=schemas.CartOut)
def view_cart(customer_id: str, db: Session = Depends(get_db)):
    items = db.query(models.CartItem).filter(models.CartItem.customer_id == customer_id).all()
    total = sum(i.product.price * i.quantity for i in items)
    return {"customer_id": customer_id, "items": items, "total_amount": total}


@router.put("/item/{cart_item_id}", response_model=schemas.CartItemOut)
def update_cart_item_quantity(cart_item_id: int, quantity: int, db: Session = Depends(get_db)):
    cart_item = db.query(models.CartItem).filter(models.CartItem.id == cart_item_id).first()
    if not cart_item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    if quantity <= 0:
        db.delete(cart_item)
        db.commit()
        raise HTTPException(status_code=200, detail="Item removed (quantity was 0 or less)")
    cart_item.quantity = quantity
    db.commit()
    db.refresh(cart_item)
    return cart_item


@router.delete("/item/{cart_item_id}")
def remove_cart_item(cart_item_id: int, db: Session = Depends(get_db)):
    cart_item = db.query(models.CartItem).filter(models.CartItem.id == cart_item_id).first()
    if not cart_item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    db.delete(cart_item)
    db.commit()
    return {"message": "Item removed from cart"}


@router.delete("/{customer_id}/clear")
def clear_cart(customer_id: str, db: Session = Depends(get_db)):
    db.query(models.CartItem).filter(models.CartItem.customer_id == customer_id).delete()
    db.commit()
    return {"message": "Cart cleared"}
