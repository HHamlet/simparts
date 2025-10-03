from typing import Optional
from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import BaseModel

class PartModel(BaseModel):
    __tablename__ = 'part'
    id : Mapped[int] = mapped_column(primary_key=True, index=True)
    shortname: Mapped[Optional[str]] = mapped_column(String(20))  # short name
    part_number: Mapped[str] = mapped_column(String(50), nullable=False)
    qty_in_stock: Mapped[int] = mapped_column(nullable=False, default=0)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    link: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tags: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    image: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


    warehouse_parts: Mapped[list["WarehousePartModel"]] = relationship("WarehousePartModel", back_populates="part")
    manufacturers: Mapped[list[Mapped["ManufacturerModel"]]] = relationship("ManufacturerModel", secondary="part_manufacturer", back_populates="parts")
    order_items: Mapped[list["OrderItemModel"]] = relationship("OrderItemModel", back_populates="part", lazy="select")

    def __repr__(self):
        return (f"PartModel(PN: {self.part_number},"
                f"shortName: {self.shortname}, "
                f"Description : {self.description},"
                f"qty: {self.qty_in_stock}"
                f"TAG# : {self.tags})")
