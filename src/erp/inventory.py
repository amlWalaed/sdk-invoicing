"""
Inventory Management Module
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from ..database.models import Product, Database


class InventoryManager:
    """Manages product inventory"""
    
    def __init__(self, db: Database):
        self.db = db
    
    def add_product(self, code: str, name: str, unit_price: float,
                   description: str = None, category: str = None,
                   barcode: str = None, cost_price: float = None,
                   tax_rate: float = 0.14, stock_quantity: float = 0) -> Product:
        """Add a new product to inventory"""
        session = self.db.get_session()
        try:
            product = Product(
                code=code,
                name=name,
                description=description,
                category=category,
                barcode=barcode,
                unit_price=unit_price,
                cost_price=cost_price,
                tax_rate=tax_rate,
                stock_quantity=stock_quantity
            )
            session.add(product)
            session.commit()
            session.refresh(product)
            return product
        finally:
            session.close()
    
    def get_product(self, product_id: int = None, code: str = None) -> Optional[Product]:
        """Get product by ID or code"""
        session = self.db.get_session()
        try:
            if product_id:
                return session.query(Product).filter(Product.id == product_id).first()
            elif code:
                return session.query(Product).filter(Product.code == code).first()
            return None
        finally:
            session.close()
    
    def get_all_products(self, active_only: bool = True) -> List[Product]:
        """Get all products"""
        session = self.db.get_session()
        try:
            query = session.query(Product)
            if active_only:
                query = query.filter(Product.is_active == True)
            return query.all()
        finally:
            session.close()
    
    def update_stock(self, product_id: int, quantity_change: float) -> bool:
        """Update product stock quantity"""
        session = self.db.get_session()
        try:
            product = session.query(Product).filter(Product.id == product_id).first()
            if product:
                product.stock_quantity += quantity_change
                session.commit()
                return True
            return False
        finally:
            session.close()
    
    def update_product(self, product_id: int, **kwargs) -> bool:
        """Update product information"""
        session = self.db.get_session()
        try:
            product = session.query(Product).filter(Product.id == product_id).first()
            if product:
                for key, value in kwargs.items():
                    if hasattr(product, key):
                        setattr(product, key, value)
                session.commit()
                return True
            return False
        finally:
            session.close()
    
    def delete_product(self, product_id: int) -> bool:
        """Deactivate a product (soft delete)"""
        return self.update_product(product_id, is_active=False)

