"""
Database Models for ERP & POS System
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from datetime import datetime
import os
import json

Base = declarative_base()


class Product(Base):
    """Product/Inventory Model"""
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    code = Column(String(50), unique=True, nullable=False)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    category = Column(String(100))
    barcode = Column(String(100))
    unit_price = Column(Float, nullable=False)
    cost_price = Column(Float)
    tax_rate = Column(Float, default=0.14)  # 14% VAT default
    stock_quantity = Column(Float, default=0)
    min_stock_level = Column(Float, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    invoice_items = relationship("InvoiceItem", back_populates="product")
    receipt_items = relationship("ReceiptItem", back_populates="product")


class Customer(Base):
    """Customer Model"""
    __tablename__ = 'customers'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    tax_id = Column(String(50))
    address = Column(Text)
    phone = Column(String(50))
    email = Column(String(100))
    customer_type = Column(String(1), default='B')  # B=Business, P=Person
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    invoices = relationship("Invoice", back_populates="customer")


class Invoice(Base):
    """Invoice Model"""
    __tablename__ = 'invoices'
    
    id = Column(Integer, primary_key=True)
    invoice_number = Column(String(50), unique=True, nullable=False)
    customer_id = Column(Integer, ForeignKey('customers.id'))
    invoice_date = Column(DateTime, nullable=False, default=datetime.now)
    subtotal = Column(Float, nullable=False)
    tax_amount = Column(Float, default=0)
    total_amount = Column(Float, nullable=False)
    status = Column(String(20), default='draft')  # draft, submitted, approved, rejected, cancelled
    eta_uuid = Column(String(100))  # ETA document UUID
    eta_submission_date = Column(DateTime)
    eta_status = Column(String(50))
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    customer = relationship("Customer", back_populates="invoices")
    items = relationship("InvoiceItem", back_populates="invoice", cascade="all, delete-orphan")


class InvoiceItem(Base):
    """Invoice Item Model"""
    __tablename__ = 'invoice_items'
    
    id = Column(Integer, primary_key=True)
    invoice_id = Column(Integer, ForeignKey('invoices.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'))
    description = Column(String(200), nullable=False)
    quantity = Column(Float, nullable=False)
    unit_price = Column(Float, nullable=False)
    tax_rate = Column(Float, default=0.14)
    tax_amount = Column(Float, default=0)
    total_amount = Column(Float, nullable=False)
    
    invoice = relationship("Invoice", back_populates="items")
    product = relationship("Product", back_populates="invoice_items")


class Receipt(Base):
    """Receipt Model"""
    __tablename__ = 'receipts'
    
    id = Column(Integer, primary_key=True)
    receipt_number = Column(String(50), unique=True, nullable=False)
    receipt_date = Column(DateTime, nullable=False, default=datetime.now)
    subtotal = Column(Float, nullable=False)
    tax_amount = Column(Float, default=0)
    total_amount = Column(Float, nullable=False)
    payment_method = Column(String(50), default='Cash')
    status = Column(String(20), default='draft')  # draft, submitted, approved, rejected
    eta_uuid = Column(String(100))  # ETA document UUID
    eta_submission_date = Column(DateTime)
    eta_status = Column(String(50))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    items = relationship("ReceiptItem", back_populates="receipt", cascade="all, delete-orphan")


class ReceiptItem(Base):
    """Receipt Item Model"""
    __tablename__ = 'receipt_items'
    
    id = Column(Integer, primary_key=True)
    receipt_id = Column(Integer, ForeignKey('receipts.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'))
    description = Column(String(200), nullable=False)
    quantity = Column(Float, nullable=False)
    unit_price = Column(Float, nullable=False)
    tax_rate = Column(Float, default=0.14)
    tax_amount = Column(Float, default=0)
    total_amount = Column(Float, nullable=False)
    
    receipt = relationship("Receipt", back_populates="items")
    product = relationship("Product", back_populates="receipt_items")


class Company(Base):
    """Company Information Model"""
    __tablename__ = 'company'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    tax_id = Column(String(50), nullable=False)
    address = Column(Text)
    phone = Column(String(50))
    email = Column(String(100))
    activity_code = Column(String(50))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class Database:
    """Database connection and session management"""
    
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'data')
            os.makedirs(db_dir, exist_ok=True)
            db_path = os.path.join(db_dir, 'erp_pos.db')
        
        self.db_path = db_path
        self.engine = create_engine(f'sqlite:///{db_path}', echo=False)
        self.Session = sessionmaker(bind=self.engine)
        Base.metadata.create_all(self.engine)
    
    def get_session(self):
        """Get database session"""
        return self.Session()
    
    def init_default_data(self):
        """Initialize default company data"""
        session = self.get_session()
        try:
            company = session.query(Company).first()
            if not company:
                company = Company(
                    name="Your Company Name",
                    tax_id="",
                    address="",
                    phone="",
                    email="",
                    activity_code=""
                )
                session.add(company)
                session.commit()
        finally:
            session.close()

