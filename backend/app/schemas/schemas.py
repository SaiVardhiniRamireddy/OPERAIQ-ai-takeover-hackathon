"""
Business Brain — Pydantic v2 Schemas (All Entities)
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, EmailStr, field_validator


# ─────────────────────────────────────────────────────────────────────────────
# AUTH
# ─────────────────────────────────────────────────────────────────────────────
class BusinessCreate(BaseModel):
    name: str
    industry: Optional[str] = None
    currency: str = "USD"
    country: Optional[str] = None


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    business: BusinessCreate


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user_id: str
    role: str
    business_id: str


class RefreshRequest(BaseModel):
    refresh_token: str


# ─────────────────────────────────────────────────────────────────────────────
# USER
# ─────────────────────────────────────────────────────────────────────────────
class UserOut(BaseModel):
    id: str
    email: str
    full_name: Optional[str]
    role: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────────────────────────────────────
# PRODUCT
# ─────────────────────────────────────────────────────────────────────────────
class ProductCreate(BaseModel):
    sku: str
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    unit: str = "unit"
    cost_price: float = 0.0
    selling_price: float = 0.0
    reorder_level: int = 10


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    unit: Optional[str] = None
    cost_price: Optional[float] = None
    selling_price: Optional[float] = None
    reorder_level: Optional[int] = None
    is_active: Optional[bool] = None


class ProductOut(BaseModel):
    id: str
    sku: str
    name: str
    description: Optional[str]
    category: Optional[str]
    unit: str
    cost_price: float
    selling_price: float
    reorder_level: int
    is_active: bool
    created_at: datetime
    current_stock: Optional[int] = None

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────────────────────────────────────
# INVENTORY
# ─────────────────────────────────────────────────────────────────────────────
class InventoryAdjust(BaseModel):
    product_id: str
    quantity_changed: int
    movement_type: str = "adjustment"  # sale|purchase|adjustment|return|initial
    reason: Optional[str] = None


class InventoryOut(BaseModel):
    id: str
    product_id: str
    quantity_on_hand: int
    movement_type: str
    quantity_changed: int
    reason: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────────────────────────────────────
# SUPPLIER / CUSTOMER
# ─────────────────────────────────────────────────────────────────────────────
class SupplierCreate(BaseModel):
    name: str
    contact_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    payment_terms: Optional[str] = None


class SupplierOut(BaseModel):
    id: str
    name: str
    contact_name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    payment_terms: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class CustomerCreate(BaseModel):
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None


class CustomerOut(BaseModel):
    id: str
    name: str
    email: Optional[str]
    phone: Optional[str]
    segment: Optional[str]
    rfm_score: Optional[float]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────────────────────────────────────
# SALES
# ─────────────────────────────────────────────────────────────────────────────
class SaleItemCreate(BaseModel):
    product_id: str
    quantity: int
    unit_price: float


class SaleCreate(BaseModel):
    customer_id: Optional[str] = None
    invoice_number: Optional[str] = None
    items: list[SaleItemCreate]
    discount: float = 0.0
    tax: float = 0.0
    payment_method: Optional[str] = None
    notes: Optional[str] = None


class SaleItemOut(BaseModel):
    id: str
    product_id: str
    quantity: int
    unit_price: float
    subtotal: float

    model_config = {"from_attributes": True}


class SaleOut(BaseModel):
    id: str
    customer_id: Optional[str]
    invoice_number: Optional[str]
    total_amount: float
    discount: float
    tax: float
    payment_method: Optional[str]
    status: str
    notes: Optional[str]
    created_at: datetime
    items: list[SaleItemOut] = []

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────────────────────────────────────
# PURCHASES
# ─────────────────────────────────────────────────────────────────────────────
class PurchaseItemCreate(BaseModel):
    product_id: str
    quantity: int
    unit_cost: float


class PurchaseCreate(BaseModel):
    supplier_id: Optional[str] = None
    reference_number: Optional[str] = None
    items: list[PurchaseItemCreate]
    notes: Optional[str] = None


class PurchaseOut(BaseModel):
    id: str
    supplier_id: Optional[str]
    reference_number: Optional[str]
    total_amount: float
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class PurchaseOrderItemCreate(BaseModel):
    product_id: str
    quantity_ordered: int
    estimated_cost: float


class PurchaseOrderCreate(BaseModel):
    supplier_id: Optional[str] = None
    items: list[PurchaseOrderItemCreate]
    notes: Optional[str] = None
    expected_delivery: Optional[datetime] = None


class PurchaseOrderOut(BaseModel):
    id: str
    supplier_id: Optional[str]
    status: str
    total_estimated: float
    notes: Optional[str]
    expected_delivery: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────────────────────────────────────
# INVOICE
# ─────────────────────────────────────────────────────────────────────────────
class InvoiceOut(BaseModel):
    id: str
    file_name: str
    file_url: str
    file_type: str
    ocr_status: str
    extracted_data: Optional[dict]
    vendor_name: Optional[str]
    invoice_date: Optional[datetime]
    total_amount: Optional[float]
    is_flagged: bool
    fraud_score: Optional[float]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────────────────────────────────────
# WHATSAPP
# ─────────────────────────────────────────────────────────────────────────────
class WhatsAppMessageOut(BaseModel):
    id: str
    sender: str
    content: str
    timestamp: datetime
    sentiment: Optional[str]
    sentiment_score: Optional[float]
    extracted_intent: Optional[str]
    extracted_items: Optional[dict]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────────────────────────────────────
# CHAT
# ─────────────────────────────────────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ChatMessageOut(BaseModel):
    id: str
    role: str
    content: str
    sentiment: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────────────────────────────────────
# ALERT
# ─────────────────────────────────────────────────────────────────────────────
class AlertOut(BaseModel):
    id: str
    alert_type: str
    severity: str
    title: str
    message: str
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────────────────────────────────────
# REPORTS
# ─────────────────────────────────────────────────────────────────────────────
class ReportGenerateRequest(BaseModel):
    report_type: str = "weekly"  # daily | weekly | monthly


class ReportOut(BaseModel):
    id: str
    report_type: str
    title: str
    summary: str
    data: Optional[dict]
    period_start: Optional[datetime]
    period_end: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────────────────────────────────────
# FRAUD
# ─────────────────────────────────────────────────────────────────────────────
class FraudLogOut(BaseModel):
    id: str
    sale_id: Optional[str]
    invoice_id: Optional[str]
    flag_type: str
    confidence_score: float
    explanation: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class FraudResolveRequest(BaseModel):
    status: str  # resolved | false_positive


# ─────────────────────────────────────────────────────────────────────────────
# PAGINATION
# ─────────────────────────────────────────────────────────────────────────────
class PaginatedResponse(BaseModel):
    items: list[Any]
    total: int
    page: int
    page_size: int
    pages: int
