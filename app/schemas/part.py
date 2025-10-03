from typing import List, Optional
from pydantic import BaseModel
from app.schemas.manufacturer import Manufacturer
from app.schemas.warehouse import WarehousePartRead


class PartBase(BaseModel):
    shortname: str
    part_number: str
    qty_in_stock: int
    description: Optional[str] = None
    image: Optional[str] = None
    link: Optional[str] = None
    tag: Optional[str] = None


class PartCreate(PartBase):
    manufacturer_ids: Optional[List[int]] = None
    warehouse_id: int


class PartUpdate(BaseModel):
    shortname: Optional[str] = None
    part_number: Optional[str] = None
    qty_in_stock: Optional[int] = None
    description: Optional[str] = None
    image: Optional[str] = None
    link: Optional[str] = None
    tag: Optional[str] = None
    manufacturer_ids: Optional[List[int]] = None
    warehouse_id: Optional[int] = None


class Part(PartBase):
    id: int

    class Config:
        from_attributes = True


class PartWithRelations(Part):
    manufacturers: Manufacturer
    warehouse_parts: List[WarehousePartRead] = []