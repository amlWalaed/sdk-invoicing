# ETA API Usage Guide

This guide explains how to use all ETA APIs integrated in the ERP & POS System.

## Table of Contents

1. [Authentication](#authentication)
2. [E-Invoice API](#e-invoice-api)
3. [E-Receipt API](#e-receipt-api)
4. [API Endpoints Reference](#api-endpoints-reference)
5. [Error Handling](#error-handling)
6. [Best Practices](#best-practices)

---

## Authentication

### Overview

The system uses OAuth2 Client Credentials flow for authentication with ETA APIs.

### Configuration

Authentication credentials are configured in `config.json`:

```json
{
  "eta": {
    "client_id": "your_client_id",
    "client_secret": "your_client_secret",
    "environment": "sandbox"
  }
}
```

### How It Works

1. System automatically requests access token using Client ID and Secret
2. Token is cached and reused until expiration
3. Token is automatically refreshed when needed
4. All API requests include Bearer token in Authorization header

### Code Example

```python
from src.eta_api.auth import ETAAuth

auth = ETAAuth(
    base_url="https://sdk.invoicing.eta.gov.eg/api",
    client_id="your_client_id",
    client_secret="your_client_secret"
)

# Get access token
token = auth.get_access_token()

# Get headers with token
headers = auth.get_headers()
```

---

## E-Invoice API

### Base URL

- **Sandbox**: `https://sdk.invoicing.eta.gov.eg/einvoicingapi`
- **Production**: `https://sdk.invoicing.eta.gov.eg/einvoicingapi`

### Available Operations

#### 1. Submit Document

Submit an e-invoice to ETA.

**Endpoint**: `POST /documentsubmissions`

**Usage in System**:

- Go to **Invoices** tab
- Select an invoice
- Click **Submit to ETA**

**Code Example**:

```python
from src.eta_api.einvoice import EInvoiceAPI
from src.eta_api.auth import ETAAuth

auth = ETAAuth(client_id="...", client_secret="...")
einvoice_api = EInvoiceAPI(auth)

# Create invoice payload
payload = einvoice_api.create_invoice_payload(
    invoice_number="INV-001",
    date=datetime.now(),
    seller_info={...},
    buyer_info={...},
    items=[...],
    total_amount=1000.0,
    tax_amount=140.0
)

# Submit
result = einvoice_api.submit_document(payload)
```

**Response**:

```json
{
  "success": true,
  "data": {
    "uuid": "document-uuid-here",
    "longId": "long-id-here",
    "submissionId": "submission-id"
  },
  "status_code": 200
}
```

#### 2. Get Document Status

Check the status of a submitted document.

**Endpoint**: `GET /documents/{uuid}`

**Usage**:

- Status is automatically displayed in invoice table
- ETA Status column shows current status

**Code Example**:

```python
result = einvoice_api.get_document_status("document-uuid")
```

**Response**:

```json
{
  "success": true,
  "data": {
    "uuid": "document-uuid",
    "status": "submitted",
    "submissionId": "submission-id"
  }
}
```

#### 3. Cancel Document

Cancel a submitted document.

**Endpoint**: `POST /documents/{uuid}/cancel`

**Code Example**:

```python
result = einvoice_api.cancel_document(
    uuid="document-uuid",
    reason="Cancellation reason"
)
```

#### 4. Get Document Types

Retrieve available document types.

**Endpoint**: `GET /documenttypes`

**Code Example**:

```python
result = einvoice_api.get_document_types()
```

---

## E-Receipt API

### Base URL

- **Sandbox**: `https://sdk.invoicing.eta.gov.eg/ereceiptapi`
- **Production**: `https://sdk.invoicing.eta.gov.eg/ereceiptapi`

### Available Operations

#### 1. Submit Document

Submit an e-receipt to ETA.

**Endpoint**: `POST /documentsubmissions`

**Usage in System**:

- Go to **POS** tab
- Add products to cart
- Click **Checkout**
- Receipt is automatically submitted

**Code Example**:

```python
from src.eta_api.ereceipt import EReceiptAPI
from src.eta_api.auth import ETAAuth

auth = ETAAuth(client_id="...", client_secret="...")
ereceipt_api = EReceiptAPI(auth)

# Create receipt payload
payload = ereceipt_api.create_receipt_payload(
    receipt_number="RCP-001",
    date=datetime.now(),
    seller_info={...},
    items=[...],
    total_amount=500.0,
    tax_amount=70.0,
    payment_method="Cash"
)

# Submit
result = ereceipt_api.submit_document(payload)
```

#### 2. Get Document Status

Check the status of a submitted receipt.

**Endpoint**: `GET /documents/{uuid}`

**Code Example**:

```python
result = ereceipt_api.get_document_status("document-uuid")
```

#### 3. Get Document Types

Retrieve available document types.

**Endpoint**: `GET /documenttypes`

**Code Example**:

```python
result = ereceipt_api.get_document_types()
```

---

## API Endpoints Reference

### Authentication Endpoint

```
POST https://sdk.invoicing.eta.gov.eg/api/connect/token
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials
&client_id=your_client_id
&client_secret=your_client_secret
&scope=InvoicingAPI
```

### E-Invoice Endpoints

| Method | Endpoint                                 | Description        |
| ------ | ---------------------------------------- | ------------------ |
| POST   | `/einvoicingapi/documentsubmissions`     | Submit invoice     |
| GET    | `/einvoicingapi/documents/{uuid}`        | Get invoice status |
| POST   | `/einvoicingapi/documents/{uuid}/cancel` | Cancel invoice     |
| GET    | `/einvoicingapi/documenttypes`           | Get document types |

### E-Receipt Endpoints

| Method | Endpoint                           | Description        |
| ------ | ---------------------------------- | ------------------ |
| POST   | `/ereceiptapi/documentsubmissions` | Submit receipt     |
| GET    | `/ereceiptapi/documents/{uuid}`    | Get receipt status |
| GET    | `/ereceiptapi/documenttypes`       | Get document types |

---

## Document Payload Structure

### Invoice Payload

```json
{
  "issuer": {
    "address": {
      "branchID": "0",
      "country": "EG",
      "governate": "...",
      "regionCity": "...",
      "street": "...",
      "buildingNumber": "...",
      "postalCode": "...",
      "floor": "...",
      "room": "...",
      "landmark": "...",
      "additionalInformation": "..."
    },
    "type": "B",
    "id": "tax-id",
    "name": "Company Name"
  },
  "receiver": {
    "address": {...},
    "type": "B",
    "id": "tax-id",
    "name": "Customer Name"
  },
  "documentType": "I",
  "documentTypeVersion": "1.0",
  "dateTimeIssued": "2024-01-01T12:00:00Z",
  "taxpayerActivityCode": "activity-code",
  "internalID": "INV-001",
  "invoiceLines": [
    {
      "description": "Product Name",
      "itemType": "GS",
      "itemCode": "",
      "unitType": "EA",
      "quantity": 1.0,
      "internalCode": "PROD001",
      "salesTotal": 100.0,
      "total": 114.0,
      "unitValue": {
        "currencySold": "EGP",
        "amountEGP": 100.0
      },
      "taxableItems": [{
        "taxType": "T1",
        "amount": 100.0,
        "subType": "V009",
        "rate": 0.14
      }]
    }
  ],
  "totalSalesAmount": 100.0,
  "totalAmount": 114.0,
  "totalTaxAmount": 14.0
}
```

### Receipt Payload

Similar structure to invoice, but:

- `documentType`: "C" (for receipt)
- `receiver`: Anonymous customer
- `paymentMethod`: Payment method (Cash, Card, etc.)

---

## Error Handling

### Common Errors

#### 1. Authentication Errors

**Error**: `401 Unauthorized`

**Causes**:

- Invalid Client ID or Secret
- Expired credentials
- Wrong environment

**Solution**:

- Verify credentials in Settings
- Check environment (sandbox vs production)
- Re-authenticate

#### 2. Validation Errors

**Error**: `400 Bad Request`

**Causes**:

- Missing required fields
- Invalid data format
- Invalid tax calculations

**Solution**:

- Check payload structure
- Verify all required fields
- Validate tax calculations

#### 3. Network Errors

**Error**: Connection timeout or network error

**Causes**:

- No internet connection
- ETA API downtime
- Firewall blocking

**Solution**:

- Check internet connection
- Verify ETA API status
- Check firewall settings

### Error Response Format

```json
{
  "success": false,
  "error": "Error message here",
  "status_code": 400
}
```

---

## Best Practices

### 1. Always Test in Sandbox First

- Use sandbox environment for testing
- Verify all documents before production
- Test error scenarios

### 2. Validate Data Before Submission

- Check all required fields
- Verify tax calculations
- Validate customer information

### 3. Handle Errors Gracefully

- Show user-friendly error messages
- Log errors for debugging
- Retry failed submissions

### 4. Monitor Submission Status

- Check document status regularly
- Handle rejected documents
- Track submission history

### 5. Keep Credentials Secure

- Never hardcode credentials
- Use configuration files
- Don't commit secrets to version control

### 6. Implement Retry Logic

- Retry failed submissions
- Handle temporary failures
- Set appropriate timeouts

### 7. Document Everything

- Keep records of all submissions
- Store UUIDs for reference
- Maintain audit trail

---

## Testing

### Test Invoice Submission

1. Create a test invoice
2. Fill in all required fields
3. Submit to ETA (sandbox)
4. Verify UUID is returned
5. Check document status

### Test Receipt Submission

1. Add products to POS cart
2. Process checkout
3. Verify receipt is created
4. Check ETA submission status

### Test Error Scenarios

1. Submit with invalid data
2. Test with wrong credentials
3. Test network failures
4. Verify error handling

---

## API Rate Limits

- Check ETA documentation for rate limits
- Implement throttling if needed
- Monitor API usage

---

## Support

For API-related issues:

- Check ETA API documentation: https://sdk.invoicing.eta.gov.eg/api/
- Contact Egyptian Tax Authority support
- Review error messages carefully

---

## Additional Resources

- **ETA SDK Documentation**: https://sdk.invoicing.eta.gov.eg/
- **API Reference**: https://sdk.invoicing.eta.gov.eg/api/
- **E-Invoice API**: https://sdk.invoicing.eta.gov.eg/einvoicingapi/
- **E-Receipt API**: https://sdk.invoicing.eta.gov.eg/ereceiptapi/

---

**Note**: Always refer to the official ETA documentation for the most up-to-date API specifications and requirements.
