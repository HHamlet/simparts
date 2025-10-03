from sqlalchemy import ForeignKey, UniqueConstraint, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import BaseModel


class ManufacturerPartModel(BaseModel):
    __tablename__ = "part_manufacturer"
    __table_args__ = (UniqueConstraint("manufacturer_id", "part_id",),)

    manufacturer_id: Mapped[int] = mapped_column(ForeignKey("manufacturer.id"), primary_key=True)
    part_id: Mapped[int] = mapped_column(ForeignKey("part.id"), primary_key=True)

    # Relationships
    # manufacturer: Mapped["ManufacturerModel"] = relationship(back_populates="part_manufacturer")
    # part: Mapped["PartModel"] = relationship(back_populates="part_manufacturer")