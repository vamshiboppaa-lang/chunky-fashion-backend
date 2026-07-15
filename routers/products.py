from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from config import require_admin

router = APIRouter(tags=["Products"])


# ---------- Public: anyone browsing the store can call these ----------

@router.get("/products", response_model=List[schemas.ProductOut])
def list_products(db: Session = Depends(get_db)):
    """Returns all active products - use this to populate your storefront."""
    return db.query(models.Product).filter(models.Product.is_active == 1).all()


@router.get("/products/{product_id}", response_model=schemas.ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


# ---------- Admin only: managing the catalog ----------

@router.post(
    "/admin/products",
    response_model=schemas.ProductOut,
    dependencies=[Depends(require_admin)],
)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    db_product = models.Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


@router.put(
    "/admin/products/{product_id}",
    response_model=schemas.ProductOut,
    dependencies=[Depends(require_admin)],
)
def update_product(
    product_id: int, updates: schemas.ProductUpdate, db: Session = Depends(get_db)
):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)
    return product


@router.delete("/admin/products/{product_id}", dependencies=[Depends(require_admin)])
def delete_product(product_id: int, db: Session = Depends(get_db)):
    """Soft-delete: hides the product instead of removing order history that references it."""
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    product.is_active = 0
    db.commit()
    return {"message": f"Product {product_id} deactivated"}


@router.get(
    "/admin/products",
    response_model=List[schemas.ProductOut],
    dependencies=[Depends(require_admin)],
)
def admin_list_all_products(db: Session = Depends(get_db)):
    """Same as /products but includes deactivated ones too - for the admin dashboard."""
    return db.query(models.Product).all()
