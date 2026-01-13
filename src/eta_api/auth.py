"""
ETA API Authentication Module
Handles OAuth2 authentication with ETA APIs
"""
import requests
import json
from typing import Optional, Dict
import os
from dotenv import load_dotenv

load_dotenv()


class ETAAuth:
    """Handles authentication with ETA APIs"""
    
    def __init__(self, base_url: str = None, client_id: str = None, client_secret: str = None):
        self.base_url = base_url or os.getenv('ETA_API_BASE', 'https://sdk.invoicing.eta.gov.eg/api')
        self.client_id = client_id or os.getenv('ETA_CLIENT_ID', '')
        self.client_secret = client_secret or os.getenv('ETA_CLIENT_SECRET', '')
        self.access_token: Optional[str] = None
        self.token_expires_at: Optional[float] = None
    
    def get_access_token(self) -> Optional[str]:
        """
        Get OAuth2 access token from ETA API
        Returns access token or None if authentication fails
        """
        if self.access_token and self.token_expires_at and self.token_expires_at > 0:
            return self.access_token
        
        token_url = f"{self.base_url}/connect/token"
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        
        data = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'scope': 'InvoicingAPI'
        }
        
        try:
            response = requests.post(token_url, headers=headers, data=data, timeout=30)
            response.raise_for_status()
            
            token_data = response.json()
            self.access_token = token_data.get('access_token')
            expires_in = token_data.get('expires_in', 3600)
            self.token_expires_at = expires_in
            
            return self.access_token
        except requests.exceptions.RequestException as e:
            print(f"Authentication error: {e}")
            return None
    
    def get_headers(self) -> Dict[str, str]:
        """Get headers with authentication token"""
        token = self.get_access_token()
        if not token:
            raise Exception("Failed to obtain access token")
        
        return {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }

