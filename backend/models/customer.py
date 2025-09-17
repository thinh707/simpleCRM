from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date
from enum import Enum

class IndustryGroup(str, Enum):
    CONSTRUCTION = "CONSTRUCTION"
    ELECTRICAL = "ELECTRICAL"
    ENGINEERING_PLASTICS = "ENGINEERING PLASTICS"
    FILM = "FILM"
    FOAMING = "FOAMING"
    FURNITURE = "FURNITURE"
    HOUSEWARES = "HOUSEWARES"
    PACKAGING = "PACKAGING"
    PIPE_MANUFACTURE = "PIPE MANUFACTURE"
    PLASTIC_INDUSTRIAL = "PLASTIC INDUSTRIAL"
    SHOES = "SHOES"
    STATIONERY = "STATIONERY"
    TEXTILES = "TEXTILES"
    TOYS = "TOYS"
    TRANSPORT = "TRANSPORT"
    OEM = "OEM"
    OTHER = "OTHER"

class CustomerBase(BaseModel):
    tax_code: str
    company_name: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    product: str
    registration_date: date
    discussion_content: str
    industry_group: IndustryGroup
    notes: Optional[str] = None

class CustomerCreate(CustomerBase):
    assigned_sale_id: Optional[int] = None

class CustomerUpdate(BaseModel):
    company_name: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    product: Optional[str] = None
    registration_date: Optional[date] = None
    discussion_content: Optional[str] = None
    industry_group: Optional[IndustryGroup] = None
    notes: Optional[str] = None
    assigned_sale_id: Optional[int] = None

class Customer(CustomerBase):
    id: int
    assigned_sale_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    assigned_sale_name: Optional[str] = None

    class Config:
        from_attributes = True

class CustomerTransfer(BaseModel):
    customer_id: int
    to_sale_id: int
    transfer_reason: Optional[str] = None

class CustomerTransferHistory(BaseModel):
    id: int
    customer_id: int
    from_sale_id: Optional[int]
    to_sale_id: int
    transferred_by: int
    transfer_reason: Optional[str]
    transfer_date: datetime
    from_sale_name: Optional[str]
    to_sale_name: str
    transferred_by_name: str

    class Config:
        from_attributes = True