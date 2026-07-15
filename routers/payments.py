import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db

router = APIRouter(prefix="/payments", tags=["Payments"])

"""
IMPORTANT - read before going live:

This is a MOCK payment processor. It always "succeeds" so you can build
and test your whole checkout flow without needing a real payment gateway
account yet.

When you're ready to accept real money, replace the body of `pay()` below
with a call to a real gateway, e.g.:

  - Stripe (international):  pip install stripe
        import stripe
        stripe.api_key = "sk_live_..."
        intent = stripe.PaymentIntent.create(amount=int(order.total_amount*100), currency="usd")

  - Razorpay (India):  pip install razorpay
        import razorpay
        client = razorpay.Client(auth=("key_id", "key_secret"))
        payment = client.order.create({"amount": int(order.total_amount*100), "currency": "INR"})

Either way, keep the same pattern: only mark the Order as PAID after the
gateway confirms success (via its response, or better, via its webhook).
"""


@router.post("/pay", response_model=schemas.PaymentResponse)
def pay(req: schemas.PaymentRequest, db: Session = Depends(get_db)):
    order = db.query(models.Order).filter(models.Order.id == req.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if order.status != models.OrderStatus.PENDING_PAYMENT:
        raise HTTPException(
            status_code=400,
            detail=f"Order is already '{order.status.value}', cannot pay again",
        )

    # --- mock gateway call ---
    fake_payment_reference = f"MOCK-{uuid.uuid4().hex[:10].upper()}"
    payment_succeeded = True  # swap this block for a real gateway call later
    # --- end mock gateway call ---

    if not payment_succeeded:
        raise HTTPException(status_code=402, detail="Payment failed")

    order.status = models.OrderStatus.PAID
    order.payment_reference = fake_payment_reference
    db.commit()

    return schemas.PaymentResponse(
        order_id=order.id,
        status="success",
        payment_reference=fake_payment_reference,
        message=f"Payment of {order.total_amount} received via {req.payment_method}.",
    )
