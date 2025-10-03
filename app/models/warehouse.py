from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import BaseModel


class WarehouseModel(BaseModel):
    __tablename__ = "warehouse"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    location: Mapped[str] = mapped_column(String(20), nullable=True)
    rack: Mapped[str] = mapped_column(String(20), nullable=True)

    warehouse_parts: Mapped[list["WarehousePartModel"]] = relationship("WarehousePartModel", back_populates="warehouse")

    def __repr__(self):
        return f"WarehouseModel(Location: {self.location}, Rack: {self.rack})"