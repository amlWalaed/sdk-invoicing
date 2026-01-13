"""
Customer Management Module
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from ..database.models import Customer, Database


class CustomerManager:
    """Manages customers"""
    
    def __init__(self, db: Database):
        self.db = db
    
    def add_customer(self, name: str, tax_id: str = None,
                    address: str = None, phone: str = None,
                    email: str = None, customer_type: str = 'B') -> Customer:
        """Add a new customer"""
        session = self.db.get_session()
        try:
            customer = Customer(
                name=name,
                tax_id=tax_id,
                address=address,
                phone=phone,
                email=email,
                customer_type=customer_type
            )
            session.add(customer)
            session.commit()
            session.refresh(customer)
            return customer
        finally:
            session.close()
    
    def get_customer(self, customer_id: int) -> Optional[Customer]:
        """Get customer by ID"""
        session = self.db.get_session()
        try:
            return session.query(Customer).filter(Customer.id == customer_id).first()
        finally:
            session.close()
    
    def get_all_customers(self, active_only: bool = True) -> List[Customer]:
        """Get all customers"""
        session = self.db.get_session()
        try:
            query = session.query(Customer)
            if active_only:
                query = query.filter(Customer.is_active == True)
            return query.all()
        finally:
            session.close()
    
    def update_customer(self, customer_id: int, **kwargs) -> bool:
        """Update customer information"""
        session = self.db.get_session()
        try:
            customer = session.query(Customer).filter(Customer.id == customer_id).first()
            if customer:
                for key, value in kwargs.items():
                    if hasattr(customer, key):
                        setattr(customer, key, value)
                session.commit()
                return True
            return False
        finally:
            session.close()
    
    def delete_customer(self, customer_id: int) -> bool:
        """Deactivate a customer (soft delete)"""
        return self.update_customer(customer_id, is_active=False)

