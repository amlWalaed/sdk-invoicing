"""
Receipt Management Module for POS
"""
from typing import List, Optional, Dict
from datetime import datetime
from sqlalchemy.orm import Session
from ..database.models import Receipt, ReceiptItem, Product, Database
from ..eta_api.ereceipt import EReceiptAPI
from ..eta_api.auth import ETAAuth


class ReceiptManager:
    """Manages receipts and ETA integration for POS"""
    
    def __init__(self, db: Database, eta_auth: ETAAuth = None):
        self.db = db
        self.eta_auth = eta_auth
        self.eta_api = EReceiptAPI(eta_auth) if eta_auth else None
    
    def create_receipt(self, receipt_number: str, items: List[Dict],
                      payment_method: str = 'Cash',
                      receipt_date: datetime = None) -> Receipt:
        """
        Create a new receipt
        
        Args:
            receipt_number: Unique receipt number
            items: List of items with 'product_id', 'quantity', 'unit_price', 'description'
            payment_method: Payment method (Cash, Card, etc.)
            receipt_date: Receipt date (defaults to now)
        """
        session = self.db.get_session()
        try:
            if receipt_date is None:
                receipt_date = datetime.now()
            
            subtotal = 0
            tax_amount = 0
            
            receipt = Receipt(
                receipt_number=receipt_number,
                receipt_date=receipt_date,
                payment_method=payment_method,
                status='draft'
            )
            session.add(receipt)
            session.flush()
            
            for item_data in items:
                product_id = item_data.get('product_id')
                quantity = item_data.get('quantity', 1)
                unit_price = item_data.get('unit_price', 0)
                description = item_data.get('description', '')
                tax_rate = item_data.get('tax_rate', 0.14)
                
                if product_id:
                    product = session.query(Product).filter(Product.id == product_id).first()
                    if product:
                        unit_price = unit_price or product.unit_price
                        tax_rate = tax_rate or product.tax_rate
                        description = description or product.name
                        # Update stock
                        product.stock_quantity -= quantity
                
                item_total = quantity * unit_price
                item_tax = item_total * tax_rate
                item_total_with_tax = item_total + item_tax
                
                subtotal += item_total
                tax_amount += item_tax
                
                receipt_item = ReceiptItem(
                    receipt_id=receipt.id,
                    product_id=product_id,
                    description=description,
                    quantity=quantity,
                    unit_price=unit_price,
                    tax_rate=tax_rate,
                    tax_amount=item_tax,
                    total_amount=item_total_with_tax
                )
                session.add(receipt_item)
            
            receipt.subtotal = subtotal
            receipt.tax_amount = tax_amount
            receipt.total_amount = subtotal + tax_amount
            
            session.commit()
            session.refresh(receipt)
            return receipt
        finally:
            session.close()
    
    def get_receipt(self, receipt_id: int = None, receipt_number: str = None) -> Optional[Receipt]:
        """Get receipt by ID or number"""
        session = self.db.get_session()
        try:
            if receipt_id:
                return session.query(Receipt).filter(Receipt.id == receipt_id).first()
            elif receipt_number:
                return session.query(Receipt).filter(Receipt.receipt_number == receipt_number).first()
            return None
        finally:
            session.close()
    
    def get_all_receipts(self) -> List[Receipt]:
        """Get all receipts"""
        session = self.db.get_session()
        try:
            return session.query(Receipt).order_by(Receipt.receipt_date.desc()).all()
        finally:
            session.close()
    
    def submit_to_eta(self, receipt_id: int) -> Dict:
        """
        Submit receipt to ETA
        
        Args:
            receipt_id: Receipt ID
            
        Returns:
            Submission result dictionary
        """
        if not self.eta_api:
            return {'success': False, 'error': 'ETA API not configured'}
        
        session = self.db.get_session()
        try:
            receipt = session.query(Receipt).filter(Receipt.id == receipt_id).first()
            if not receipt:
                return {'success': False, 'error': 'Receipt not found'}
            
            # Get company info
            from ..database.models import Company
            company = session.query(Company).first()
            if not company:
                return {'success': False, 'error': 'Company information not configured'}
            
            # Prepare seller info
            seller_info = {
                'name': company.name,
                'tax_id': company.tax_id,
                'address': {
                    'branchID': '0',
                    'country': 'EG',
                    'governate': '',
                    'regionCity': '',
                    'street': company.address or '',
                    'buildingNumber': '',
                    'postalCode': '',
                    'floor': '',
                    'room': '',
                    'landmark': '',
                    'additionalInformation': ''
                },
                'type': 'B',
                'activity_code': company.activity_code or ''
            }
            
            # Prepare items
            items = []
            for item in receipt.items:
                items.append({
                    'description': item.description,
                    'itemType': 'GS',
                    'itemCode': '',
                    'unitType': 'EA',
                    'quantity': item.quantity,
                    'internalCode': item.product.code if item.product else '',
                    'salesTotal': item.total_amount - item.tax_amount,
                    'total': item.total_amount,
                    'valueDifference': 0.0,
                    'totalTaxableFees': 0.0,
                    'netTotal': item.total_amount - item.tax_amount,
                    'itemsDiscount': 0.0,
                    'unitValue': {
                        'currencySold': 'EGP',
                        'amountEGP': item.unit_price
                    },
                    'discount': {
                        'rate': 0.0,
                        'amount': 0.0
                    },
                    'taxableItems': [{
                        'taxType': 'T1',
                        'amount': item.total_amount - item.tax_amount,
                        'subType': 'V009',
                        'rate': item.tax_rate
                    }]
                })
            
            # Create payload
            payload = self.eta_api.create_receipt_payload(
                receipt_number=receipt.receipt_number,
                date=receipt.receipt_date,
                seller_info=seller_info,
                items=items,
                total_amount=receipt.total_amount,
                tax_amount=receipt.tax_amount,
                payment_method=receipt.payment_method
            )
            
            # Submit to ETA
            result = self.eta_api.submit_document(payload)
            
            if result.get('success'):
                receipt.status = 'submitted'
                receipt.eta_uuid = result['data'].get('uuid', '')
                receipt.eta_submission_date = datetime.now()
                session.commit()
            
            return result
        finally:
            session.close()

