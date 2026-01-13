"""
E-Invoice API Integration Module
Handles submission and management of electronic invoices
"""
import requests
import json
from typing import Dict, List, Optional
from datetime import datetime
from .auth import ETAAuth


class EInvoiceAPI:
    """Handles E-Invoice operations with ETA API"""
    
    def __init__(self, auth: ETAAuth, api_base: str = None):
        self.auth = auth
        self.api_base = api_base or 'https://sdk.invoicing.eta.gov.eg/einvoicingapi'
    
    def submit_document(self, invoice_data: Dict) -> Dict:
        """
        Submit an e-invoice document to ETA
        
        Args:
            invoice_data: Invoice data dictionary following ETA schema
            
        Returns:
            Response dictionary with submission result
        """
        url = f"{self.api_base}/documentsubmissions"
        headers = self.auth.get_headers()
        
        try:
            response = requests.post(url, headers=headers, json=invoice_data, timeout=60)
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
    
    def cancel_document(self, uuid: str, reason: str) -> Dict:
        """
        Cancel a submitted document
        
        Args:
            uuid: Document UUID
            reason: Cancellation reason
            
        Returns:
            Cancellation result
        """
        url = f"{self.api_base}/documents/{uuid}/cancel"
        headers = self.auth.get_headers()
        
        cancel_data = {
            'reason': reason
        }
        
        try:
            response = requests.post(url, headers=headers, json=cancel_data, timeout=30)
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
    
    def create_invoice_payload(self, invoice_number: str, date: datetime, 
                               seller_info: Dict, buyer_info: Dict,
                               items: List[Dict], total_amount: float,
                               tax_amount: float = 0.0) -> Dict:
        """
        Create ETA-compliant invoice payload
        
        Args:
            invoice_number: Unique invoice number
            date: Invoice date
            seller_info: Seller information dict
            buyer_info: Buyer information dict
            items: List of invoice items
            total_amount: Total invoice amount
            tax_amount: Tax amount
            
        Returns:
            Formatted invoice payload
        """
        payload = {
            'issuer': {
                'address': seller_info.get('address', {}),
                'type': seller_info.get('type', 'B'),
                'id': seller_info.get('tax_id', ''),
                'name': seller_info.get('name', '')
            },
            'receiver': {
                'address': buyer_info.get('address', {}),
                'type': buyer_info.get('type', 'B'),
                'id': buyer_info.get('tax_id', ''),
                'name': buyer_info.get('name', '')
            },
            'documentType': 'I',
            'documentTypeVersion': '1.0',
            'dateTimeIssued': date.isoformat(),
            'taxpayerActivityCode': seller_info.get('activity_code', ''),
            'internalID': invoice_number,
            'purchaseOrderReference': '',
            'purchaseOrderDescription': '',
            'salesOrderReference': '',
            'salesOrderDescription': '',
            'proformaInvoiceNumber': '',
            'invoiceLines': items,
            'totalDiscountAmount': 0.0,
            'totalSalesAmount': total_amount - tax_amount,
            'netAmount': total_amount - tax_amount,
            'totalAmount': total_amount,
            'extraDiscountAmount': 0.0,
            'totalItemsDiscountAmount': 0.0,
            'totalTaxableFees': 0.0,
            'totalTaxAmount': tax_amount,
            'totalAmountAfterVAT': total_amount
        }
        
        return payload

