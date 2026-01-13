"""
Invoice Management Module
"""
from typing import List, Optional, Dict
from datetime import datetime
from sqlalchemy.orm import Session
from ..database.models import Invoice, InvoiceItem, Product, Customer, Database
from ..eta_api.einvoice import EInvoiceAPI
from ..eta_api.auth import ETAAuth


class InvoiceManager:
    """Manages invoices and ETA integration"""
    
    def __init__(self, db: Database, eta_auth: ETAAuth = None):
        self.db = db
        self.eta_auth = eta_auth
        self.eta_api = EInvoiceAPI(eta_auth) if eta_auth else None
    
    def create_invoice(self, invoice_number: str, customer_id: int,
                      items: List[Dict], invoice_date: datetime = None) -> Invoice:
        """
        Create a new invoice
        
        Args:
            invoice_number: Unique invoice number
            customer_id: Customer ID
            items: List of items with 'product_id', 'quantity', 'unit_price', 'description'
            invoice_date: Invoice date (defaults to now)
        """
        session = self.db.get_session()
        try:
            if invoice_date is None:
                invoice_date = datetime.now()
            
            customer = session.query(Customer).filter(Customer.id == customer_id).first()
            if not customer:
                raise ValueError("Customer not found")
            
            subtotal = 0
            tax_amount = 0
            
            invoice = Invoice(
                invoice_number=invoice_number,
                customer_id=customer_id,
                invoice_date=invoice_date,
                status='draft'
            )
            session.add(invoice)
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
                
                item_total = quantity * unit_price
                item_tax = item_total * tax_rate
                item_total_with_tax = item_total + item_tax
                
                subtotal += item_total
                tax_amount += item_tax
                
                invoice_item = InvoiceItem(
                    invoice_id=invoice.id,
                    product_id=product_id,
                    description=description,
                    quantity=quantity,
                    unit_price=unit_price,
                    tax_rate=tax_rate,
                    tax_amount=item_tax,
                    total_amount=item_total_with_tax
                )
                session.add(invoice_item)
            
            invoice.subtotal = subtotal
            invoice.tax_amount = tax_amount
            invoice.total_amount = subtotal + tax_amount
            
            session.commit()
            session.refresh(invoice)
            return invoice
        finally:
            session.close()
    
    def get_invoice(self, invoice_id: int = None, invoice_number: str = None) -> Optional[Invoice]:
        """Get invoice by ID or number"""
        session = self.db.get_session()
        try:
            if invoice_id:
                return session.query(Invoice).filter(Invoice.id == invoice_id).first()
            elif invoice_number:
                return session.query(Invoice).filter(Invoice.invoice_number == invoice_number).first()
            return None
        finally:
            session.close()
    
    def get_all_invoices(self) -> List[Invoice]:
        """Get all invoices"""
        session = self.db.get_session()
        try:
            return session.query(Invoice).order_by(Invoice.invoice_date.desc()).all()
        finally:
            session.close()
    
    def submit_to_eta(self, invoice_id: int) -> Dict:
        """
        Submit invoice to ETA
        
        Args:
            invoice_id: Invoice ID
            
        Returns:
            Submission result dictionary
        """
        if not self.eta_api:
            return {'success': False, 'error': 'ETA API not configured'}
        
        session = self.db.get_session()
        try:
            invoice = session.query(Invoice).filter(Invoice.id == invoice_id).first()
            if not invoice:
                return {'success': False, 'error': 'Invoice not found'}
            
            # Get company info
            from ..database.models import Company
            company = session.query(Company).first()
            if not company:
                return {'success': False, 'error': 'Company information not configured'}
            
            # Get customer info
            customer = invoice.customer
            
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
            
            # Prepare buyer info
            buyer_info = {
                'name': customer.name,
                'tax_id': customer.tax_id or '',
                'address': {
                    'branchID': '0',
                    'country': 'EG',
                    'governate': '',
                    'regionCity': '',
                    'street': customer.address or '',
                    'buildingNumber': '',
                    'postalCode': '',
                    'floor': '',
                    'room': '',
                    'landmark': '',
                    'additionalInformation': ''
                },
                'type': customer.customer_type or 'B'
            }
            
            # Prepare items
            items = []
            for item in invoice.items:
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
            payload = self.eta_api.create_invoice_payload(
                invoice_number=invoice.invoice_number,
                date=invoice.invoice_date,
                seller_info=seller_info,
                buyer_info=buyer_info,
                items=items,
                total_amount=invoice.total_amount,
                tax_amount=invoice.tax_amount
            )
            
            # Submit to ETA
            result = self.eta_api.submit_document(payload)
            
            if result.get('success'):
                invoice.status = 'submitted'
                invoice.eta_uuid = result['data'].get('uuid', '')
                invoice.eta_submission_date = datetime.now()
                session.commit()
            
            return result
        finally:
            session.close()

