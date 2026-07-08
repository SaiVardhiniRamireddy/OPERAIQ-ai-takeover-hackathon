"""
Business Brain — Seed Script
Creates a demo business tenant with 90 days of realistic data.
Run: python scripts/seed_business_brain.py
"""
from __future__ import annotations

import os
import sys
import random
from datetime import datetime, timedelta

# Ensure backend root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import init_db, SyncSessionLocal
from app.models.models import (
    Business, User, Product, Inventory, Supplier, Customer,
    Sale, SaleItem, Purchase, PurchaseItem, Expense, Alert,
    FraudLog, AIReport, WhatsAppMessage,
)
from app.core.security import hash_password

random.seed(42)

PRODUCTS = [
    {"sku": "ELEC-001", "name": "Wireless Headphones", "category": "Electronics", "cost": 45.00, "sell": 89.99, "reorder": 20},
    {"sku": "ELEC-002", "name": "Bluetooth Speaker", "category": "Electronics", "cost": 30.00, "sell": 59.99, "reorder": 15},
    {"sku": "CLOTH-001", "name": "Classic T-Shirt", "category": "Clothing", "cost": 8.00, "sell": 24.99, "reorder": 50},
    {"sku": "CLOTH-002", "name": "Denim Jeans", "category": "Clothing", "cost": 22.00, "sell": 59.99, "reorder": 30},
    {"sku": "HOME-001", "name": "Scented Candle Set", "category": "Home", "cost": 5.00, "sell": 18.99, "reorder": 40},
    {"sku": "HOME-002", "name": "Bamboo Cutting Board", "category": "Home", "cost": 12.00, "sell": 29.99, "reorder": 25},
    {"sku": "FOOD-001", "name": "Organic Honey 500g", "category": "Food", "cost": 6.00, "sell": 14.99, "reorder": 60},
    {"sku": "FOOD-002", "name": "Premium Coffee Beans", "category": "Food", "cost": 10.00, "sell": 24.99, "reorder": 35},
]

CUSTOMERS = [
    {"name": "Amara Osei", "email": "amara@example.com"},
    {"name": "Liam Zhang", "email": "liam@example.com"},
    {"name": "Priya Sharma", "email": "priya@example.com"},
    {"name": "Carlos Mendez", "email": "carlos@example.com"},
    {"name": "Fatima Al-Rashid", "email": "fatima@example.com"},
]

SUPPLIERS = [
    {"name": "TechSource Ltd", "contact_name": "John Chen", "email": "john@techsource.com", "terms": "Net 30"},
    {"name": "GlobalTextiles Co", "contact_name": "Maria Santos", "email": "maria@globaltextiles.com", "terms": "Net 15"},
    {"name": "FreshFarm Imports", "contact_name": "David Kim", "email": "david@freshfarm.com", "terms": "COD"},
]

WA_MESSAGES = [
    ("Amara Osei", "Hi! I'd like to order 3 units of the Wireless Headphones please."),
    ("Liam Zhang", "Do you have the Bluetooth Speaker in stock? Need 2 boxes."),
    ("Priya Sharma", "My order arrived broken, I need a refund urgently!"),
    ("Carlos Mendez", "Can you give me a discount on 10 T-shirts?"),
    ("Fatima Al-Rashid", "Great service as always! The honey was perfect. Will order again."),
    ("Amara Osei", "Just checking — when will my order be shipped?"),
    ("Liam Zhang", "Thanks for the quick delivery!"),
]


def seed():
    print("Initialising Business Brain database...")
    init_db()
    db = SyncSessionLocal()

    try:
        # ── Business & Users ──────────────────────────────────────────────────
        biz = Business(name="Acme Retail Co.", industry="Retail", currency="USD", country="United States")
        db.add(biz)
        db.flush()

        admin = User(business_id=biz.id, email="admin@demo.com", hashed_password=hash_password("demo1234"), full_name="Admin User", role="admin")
        manager = User(business_id=biz.id, email="manager@demo.com", hashed_password=hash_password("demo1234"), full_name="Manager User", role="manager")
        staff = User(business_id=biz.id, email="staff@demo.com", hashed_password=hash_password("demo1234"), full_name="Staff User", role="staff")
        db.add_all([admin, manager, staff])
        db.flush()

        # ── Suppliers ─────────────────────────────────────────────────────────
        suppliers = []
        for s in SUPPLIERS:
            sup = Supplier(business_id=biz.id, name=s["name"], contact_name=s["contact_name"], email=s["email"], payment_terms=s["terms"])
            db.add(sup)
            suppliers.append(sup)
        db.flush()

        # ── Products ──────────────────────────────────────────────────────────
        products = []
        for p in PRODUCTS:
            prod = Product(
                business_id=biz.id, sku=p["sku"], name=p["name"], category=p["category"],
                cost_price=p["cost"], selling_price=p["sell"], reorder_level=p["reorder"]
            )
            db.add(prod)
            products.append(prod)
        db.flush()

        # ── Initial Stock ─────────────────────────────────────────────────────
        for prod in products:
            initial_qty = random.randint(50, 200)
            inv = Inventory(product_id=prod.id, quantity_on_hand=initial_qty, movement_type="initial", quantity_changed=initial_qty, reason="Opening stock")
            db.add(inv)
        db.flush()

        # ── Customers ─────────────────────────────────────────────────────────
        customers = []
        for c in CUSTOMERS:
            cust = Customer(business_id=biz.id, name=c["name"], email=c["email"])
            db.add(cust)
            customers.append(cust)
        db.flush()

        # ── 90 Days of Sales ──────────────────────────────────────────────────
        print("Generating 90 days of sales history...")
        for day_offset in range(90):
            day = datetime.utcnow() - timedelta(days=90 - day_offset)
            # 2–8 sales per day
            for _ in range(random.randint(2, 8)):
                customer = random.choice(customers)
                num_items = random.randint(1, 3)
                sale_items_data = []
                total = 0
                for _ in range(num_items):
                    prod = random.choice(products)
                    qty = random.randint(1, 5)
                    price = prod.selling_price * random.uniform(0.95, 1.05)
                    sale_items_data.append((prod, qty, price))
                    total += qty * price

                sale = Sale(
                    business_id=biz.id,
                    customer_id=customer.id,
                    total_amount=total,
                    payment_method=random.choice(["cash", "card", "transfer"]),
                    created_at=day,
                )
                db.add(sale)
                db.flush()

                for prod, qty, price in sale_items_data:
                    si = SaleItem(sale_id=sale.id, product_id=prod.id, quantity=qty, unit_price=price, subtotal=qty * price)
                    db.add(si)
                    # Inventory deduction
                    inv = Inventory(product_id=prod.id, quantity_on_hand=0, movement_type="sale", quantity_changed=-qty, reference_id=sale.id)
                    db.add(inv)

        db.flush()

        # ── Purchases ─────────────────────────────────────────────────────────
        for i in range(12):
            pday = datetime.utcnow() - timedelta(days=random.randint(1, 90))
            sup = random.choice(suppliers)
            items_data = [(random.choice(products), random.randint(20, 100)) for _ in range(random.randint(1, 3))]
            total = sum(p.cost_price * q for p, q in items_data)
            purchase = Purchase(business_id=biz.id, supplier_id=sup.id, total_amount=total, created_at=pday)
            db.add(purchase)
            db.flush()
            for prod, qty in items_data:
                pi = PurchaseItem(purchase_id=purchase.id, product_id=prod.id, quantity=qty, unit_cost=prod.cost_price, subtotal=qty * prod.cost_price)
                db.add(pi)

        # ── Expenses ──────────────────────────────────────────────────────────
        for _ in range(20):
            ex = Expense(
                business_id=biz.id,
                category=random.choice(["Utilities", "Rent", "Marketing", "Shipping", "Salaries"]),
                amount=random.uniform(100, 5000),
                expense_date=datetime.utcnow() - timedelta(days=random.randint(1, 90)),
            )
            db.add(ex)

        # ── Alerts ────────────────────────────────────────────────────────────
        alerts_data = [
            ("low_stock", "warning", "Low Stock: Wireless Headphones", "Wireless Headphones has only 8 units remaining (reorder level: 20)."),
            ("stockout", "critical", "Stockout: Organic Honey 500g", "Organic Honey 500g is out of stock. Estimated 12 lost sales."),
            ("fraud", "critical", "Potential Duplicate Invoice", "Invoice #INV-2847 from TechSource Ltd matches amount and vendor of INV-2831 (5 days ago)."),
            ("anomaly", "warning", "Unusual Sales Volume", "Saturday sales were 340% above weekly average. Please review."),
        ]
        for atype, sev, title, msg in alerts_data:
            db.add(Alert(business_id=biz.id, alert_type=atype, severity=sev, title=title, message=msg))

        # ── Fraud Logs ────────────────────────────────────────────────────────
        db.add(FraudLog(
            business_id=biz.id,
            flag_type="duplicate_invoice",
            confidence_score=0.92,
            explanation="Invoice #INV-2847 has identical vendor and amount to #INV-2831 submitted 5 days prior.",
            status="open",
        ))
        db.add(FraudLog(
            business_id=biz.id,
            flag_type="amount_anomaly",
            confidence_score=0.75,
            explanation="Transaction of $4,850 is 3.2 standard deviations above mean order value of $87.",
            status="open",
        ))

        # ── AI Report ─────────────────────────────────────────────────────────
        db.add(AIReport(
            business_id=biz.id,
            report_type="weekly",
            title="Weekly Executive Report — Seed Data",
            summary="## This Week\n\nRevenue on track. Inventory alert for 2 SKUs. 1 open fraud flag requiring review.",
            data={"revenue": 12450.00, "expenses": 4200.00, "profit": 8250.00},
        ))

        # ── WhatsApp Messages ─────────────────────────────────────────────────
        for sender, content in WA_MESSAGES:
            s, score, intent, items = _analyse_wa(content)
            db.add(WhatsAppMessage(
                business_id=biz.id,
                sender=sender,
                content=content,
                timestamp=datetime.utcnow() - timedelta(hours=random.randint(1, 48)),
                sentiment=s,
                sentiment_score=score,
                extracted_intent=intent,
                extracted_items=items,
            ))

        db.commit()
        print("Seed complete!")
        print(f"\nDemo Credentials:")
        print(f"   Admin:   admin@demo.com / demo1234")
        print(f"   Manager: manager@demo.com / demo1234")
        print(f"   Staff:   staff@demo.com / demo1234")
        print(f"\nRun: uvicorn main:app --reload --port 8000")

    except Exception as e:
        db.rollback()
        print(f"Seed failed: {e}")
        raise
    finally:
        db.close()


def _analyse_wa(content: str):
    cl = content.lower()
    if any(w in cl for w in ["order", "want", "need", "buy"]):
        intent, s, score = "order", "positive", 0.3
    elif any(w in cl for w in ["broken", "refund", "problem", "issue"]):
        intent, s, score = "complaint", "negative", -0.7
    elif any(w in cl for w in ["great", "perfect", "thanks"]):
        intent, s, score = "inquiry", "positive", 0.8
    else:
        intent, s, score = "inquiry", "neutral", 0.0
    return s, score, intent, None


if __name__ == "__main__":
    seed()
