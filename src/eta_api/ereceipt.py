"""
E-Receipt API Integration Module
Handles submission and management of electronic receipts
"""
import requests
import json
from typing import Dict, List, Optional
from datetime import datetime
from .auth import ETAAuth


class EReceiptAPI:
    """Handles E-Receipt operations with ETA API"""
    
    def __init__(self, auth: ETAAuth, api_base: str = None):
        self.auth = auth
        self.api_base = api_base or 'https://sdk.invoicing.eta.gov.eg/ereceiptapi'
    
    def submit_document(self, receipt_data: Dict) -> Dict:
        """
        Submit an e-receipt document to ETA
        
        Args:
            receipt_data: Receipt data dictionary following ETA schema
            
        Returns:
            Response dictionary with submission result
        """
        url = f"{self.api_base}/documentsubmissions"
        headers = self.auth.get_headers()
        
        try:
            response = requests.post(url, headers=headers, json=receipt_data, timeout=60)
            response.raise_for_status()
            return {
                'success': True,
                'data': response.json(),
                'status_code': response.status_code
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': str(e),
                'status_code': getattr(e.response, 'status_code', None) if hasattr(e, 'response') else None
            }
    
    def get_document_types(self) -> Dict:
        """Get available document types from ETA"""
        url = f"{self.api_base}/documenttypes"
        headers = self.auth.get_headers()
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            return {
                'success': True,
                'data': response.json()
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_document_status(self, uuid: str) -> Dict:
        """
        Get status of a submitted document
        
        Args:
            uuid: Document UUID
            
        Returns:
            Document status information
        """
        url = f"{self.api_base}/documents/{uuid}"
        headers = self.auth.get_headers()
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            return {
                'success': True,
                'data': response.json()
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_receipt_payload(self, receipt_number: str, date: datetime,
                              seller_info: Dict, items: List[Dict],
                              total_amount: float, tax_amount: float = 0.0,
                              payment_method: str = 'Cash') -> Dict:
        """
        Create ETA-compliant receipt payload
        
        Args:
            receipt_number: Unique receipt number
            date: Receipt date
            seller_info: Seller information dict
            items: List of receipt items
            total_amount: Total receipt amount
            tax_amount: Tax amount
            payment_method: Payment method (Cash, Card, etc.)
            
        Returns:
            Formatted receipt payload
        """
        payload = {
            'issuer': {
                'address': seller_info.get('address', {}),
                'type': seller_info.get('type', 'B'),
                'id': seller_info.get('tax_id', ''),
                'name': seller_info.get('name', '')
            },
            'receiver': {
                'address': {},
                'type': 'P',
                'id': 'NA',
                'name': 'Anonymous'
            },
            'documentType': 'C',
            'documentTypeVersion': '1.0',
            'dateTimeIssued': date.isoformat(),
            'taxpayerActivityCode': seller_info.get('activity_code', ''),
            'internalID': receipt_number,
            'receiptLines': items,
            'totalDiscountAmount': 0.0,
            'totalSalesAmount': total_amount - tax_amount,
            'netAmount': total_amount - tax_amount,
            'totalAmount': total_amount,
            'extraDiscountAmount': 0.0,
            'totalItemsDiscountAmount': 0.0,
            'totalTaxableFees': 0.0,
            'totalTaxAmount': tax_amount,
            'totalAmountAfterVAT': total_amount,
            'paymentMethod': payment_method
        }
        
        return payload

