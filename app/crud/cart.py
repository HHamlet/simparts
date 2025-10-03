from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.deps import get_async_db, get_current_user
from app.models import UserModel, PartModel, OrderItemModel, OrderModel
from app.schemas.order_item import OrderItemCreate
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
import io


async def add_to_cart(item: OrderItemCreate, db: AsyncSession = Depends(get_async_db),
                      current_user: UserModel = Depends(get_current_user), ):
    part = await db.scalar(select(PartModel).filter_by(id=item.part_id))
    if not part:
        raise HTTPException(status_code=404, detail="Part not found")

    cart_item = await db.scalar(
        select(OrderItemModel).filter_by(user_id=current_user.id, part_id=item.part_id)
    )

    current_qty = cart_item.quantity if cart_item else 0
    if part.qty_in_stock < current_qty + item.quantity:
        raise HTTPException(status_code=400, detail=f"Not enough stock. Available: {part.qty_in_stock}",)

    if cart_item:
        cart_item.quantity += item.quantity
    else:
        cart_item = OrderItemModel(user_id=current_user.id,
                                   part_id=item.part_id,
                                   quantity=item.quantity,)
        db.add(cart_item)

    await db.commit()
    await db.refresh(cart_item)

    return {"message": "Added to cart",
            "part_id": cart_item.part_id,
            "quantity": cart_item.quantity,}


async def view_cart(db: AsyncSession = Depends(get_async_db),
                    current_user: UserModel = Depends(get_current_user),):
    cart_items = (await db.execute(select(OrderItemModel).
                                   filter_by(user_id=current_user.id))).scalars().unique().all()

    if not cart_items:
        return {"cart": [], "total": 0}

    # total = sum(item.quantity * item.unit_price for item in cart_items)

    return {
        "cart": [
            {
                "part_id": item.part_id,
                "part_name": item.part.name,
                "quantity": item.quantity,
            }
            for item in cart_items
        ],
    }


async def del_from_cart(part_id: int, db: AsyncSession = Depends(get_async_db),
                        current_user: UserModel = Depends(get_current_user),):
    cart_item = await db.scalar(
        select(OrderItemModel).filter_by(user_id=current_user.id, part_id=part_id))
    if not cart_item:
        raise HTTPException(status_code=404, detail="Item not found in cart")

    await db.delete(cart_item)
    await db.commit()
    return {"message": f"Item {part_id} removed from cart"}


async def checkout_order( db: AsyncSession = Depends(get_async_db),
                         current_user: UserModel = Depends(get_current_user),):
    cart_items = (await db.execute(select(OrderItemModel).
                                   filter_by(user_id=current_user.id))).scalars().unique().all()

    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    order = OrderModel(user_id=current_user.id,)

    db.add(order)
    await db.flush()

    # total = 0.0
    for cart_item in cart_items:
        part = await db.get(PartModel, cart_item.part_id)

        if not part or part.qty_in_stock < cart_item.quantity:
            raise HTTPException(status_code=400,
                                detail=f"Not enough stock for {cart_item.part.name if part else 'Unknown'}")

        part.qty_in_stock -= cart_item.quantity

        order_item = OrderItemModel(order_id=order.id,
                                    part_id=cart_item.part_id,
                                    quantity=cart_item.quantity,)
        db.add(order_item)
        # total += cart_item.quantity * cart_item.unit_price

    # order.total_amount = total

    for item in cart_items:
        await db.delete(item)

    await db.commit()
    await db.refresh(order)

    return {
        "message": "Order created",
        "order_id": order.id,
        "status": order.status,
        "items": [
            {
                "part_id": i.part_id,
                "quantity": i.quantity,
            }
            for i in order.items
        ],
    }


async def print_order(order_id: int, db: AsyncSession = Depends(get_async_db),
                      current_user: UserModel = Depends(get_current_user),):
    order = await db.get(OrderModel, order_id)
    if not order or order.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Order not found")

    return {"order_id": order.id,
            "status": order.status,
            "created_at": order.created_at,
            "items": [
                      {
                          "part_id": i.part_id,
                          "part_name": i.part.shortname,
                          "quantity": i.quantity,
                      }
                      for i in order.items
                      ],
            }


async def print_to_pdf(order_id: int, db: AsyncSession = Depends(get_async_db),
                       current_user: UserModel = Depends(get_current_user)):

    order = await db.get(OrderModel, order_id)
    if not order or order.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Order not found")

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []

    styles = getSampleStyleSheet()
    elements.append(Paragraph(f"Order #{order.id}", styles["Heading1"]))
    elements.append(Paragraph(f"Status: {order.status}", styles["Normal"]))
    elements.append(Spacer(1, 12))

    data = [["Part ID", "Part Name", "Qty", "Total"]]
    for i in order.items:
        data.append([
            i.part_id,
            i.part.shortname,
            i.quantity,
        ])

    table = Table(data, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ]))

    elements.append(table)
    doc.build(elements)

    buffer.seek(0)
    return buffer
