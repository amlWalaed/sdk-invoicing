# ERP & POS System with ETA Integration

A comprehensive ERP (Enterprise Resource Planning) and POS (Point of Sale) system for Windows 11, fully integrated with the Egyptian Tax Authority (ETA) e-invoicing and e-receipt APIs.

## Features

- **Inventory Management**: Manage products, stock levels, categories, and pricing
- **Customer Management**: Maintain customer database with tax information
- **Invoice Management**: Create and manage invoices with ETA integration
- **POS System**: Point of sale interface for retail operations
- **ETA Integration**: 
  - Submit e-invoices to ETA
  - Submit e-receipts to ETA
  - Track submission status
  - Full API integration support

## System Requirements

- **Operating System**: Windows 11 (or Windows 10)
- **Python**: 3.8 or higher
- **Internet Connection**: Required for ETA API integration
- **ETA Credentials**: Client ID and Client Secret from ETA

## Installation Steps

### Step 1: Install Python

1. Download Python 3.8 or higher from [https://www.python.org/downloads/](https://www.python.org/downloads/)
2. During installation, check "Add Python to PATH"
3. Verify installation by opening Command Prompt and running:
   ```
   python --version
   ```

### Step 2: Download and Extract the Application

1. Download or clone this repository
2. Extract to a folder (e.g., `C:\ERP_POS_System`)

### Step 3: Run Installation Script

1. Navigate to the application folder
2. Double-click `install.bat` or run it from Command Prompt
3. Wait for installation to complete (this may take a few minutes)

The installation script will:
- Create a Python virtual environment
- Install all required dependencies
- Set up the database structure

### Step 4: Configure ETA API Settings

1. Obtain your ETA API credentials:
   - Client ID
   - Client Secret
   - These are provided by the Egyptian Tax Authority

2. Run the application:
   - Double-click `run.bat` or run `python main.py` from Command Prompt

3. Configure settings:
   - Go to **Settings → ETA API Settings**
   - Enter your Client ID and Client Secret
   - Select environment (Sandbox for testing, Production for live)
   - Enter your company information:
     - Company Name
     - Tax ID
     - Address
     - Phone
     - Email
     - Activity Code
   - Click **Save**

### Step 5: Initial Setup

1. **Add Products**:
   - Go to the **Inventory** tab
   - Click **Add Product**
   - Enter product details (Code, Name, Price, etc.)
   - Save

2. **Add Customers** (for invoicing):
   - Go to the **Customers** tab
   - Click **Add Customer**
   - Enter customer information
   - Save

## Usage Guide

### Inventory Management

1. **Add Product**:
   - Click "Add Product" button
   - Fill in required fields (Code, Name, Unit Price)
   - Optional: Description, Category, Barcode, Cost Price, Tax Rate, Stock Quantity
   - Click "Save"

2. **Edit Product**:
   - Select a product from the table
   - Click "Edit Product"
   - Modify fields
   - Click "Save"

3. **Delete Product**:
   - Select a product
   - Click "Delete Product"
   - Confirm deletion (soft delete - product is deactivated)

### Customer Management

1. **Add Customer**:
   - Click "Add Customer"
   - Enter customer details
   - Select type: Business or Person
   - Save

2. **Edit/Delete Customer**:
   - Similar to product management

### Invoice Management

1. **Create Invoice**:
   - Go to **Invoices** tab
   - Click "Create Invoice"
   - Select customer
   - Add items (products)
   - Review totals
   - Save invoice

2. **Submit to ETA**:
   - Select an invoice from the list
   - Click "Submit to ETA"
   - Confirm submission
   - Check status in the table

### POS (Point of Sale)

1. **Search Products**:
   - Go to **POS** tab
   - Use search box to find products
   - Click "Search" or press Enter

2. **Add to Cart**:
   - Click "Add" button next to a product
   - Product is added to cart
   - Quantity can be adjusted

3. **Checkout**:
   - Review cart items
   - Select payment method (Cash, Card, Bank Transfer)
   - Click "Checkout"
   - Receipt is created and automatically submitted to ETA

## ETA API Integration

### Supported APIs

The system integrates with all ETA APIs:

1. **E-Invoice API** (`/einvoicingapi`):
   - Document submission
   - Document status check
   - Document cancellation
   - Document types retrieval

2. **E-Receipt API** (`/ereceiptapi`):
   - Receipt submission
   - Receipt status check
   - Document types retrieval

3. **Authentication API** (`/api/connect/token`):
   - OAuth2 client credentials flow
   - Automatic token refresh

### API Endpoints Used

- **Base URL**: `https://sdk.invoicing.eta.gov.eg`
- **API Base**: `https://sdk.invoicing.eta.gov.eg/api`
- **E-Invoice API**: `https://sdk.invoicing.eta.gov.eg/einvoicingapi`
- **E-Receipt API**: `https://sdk.invoicing.eta.gov.eg/ereceiptapi`

### Document Status

Documents can have the following statuses:
- **draft**: Created but not submitted
- **submitted**: Submitted to ETA
- **approved**: Approved by ETA
- **rejected**: Rejected by ETA
- **cancelled**: Cancelled

## Configuration Files

### config.json

Main configuration file located in the root directory:

```json
{
  "eta": {
    "base_url": "https://sdk.invoicing.eta.gov.eg",
    "api_base": "https://sdk.invoicing.eta.gov.eg/api",
    "einvoice_api": "https://sdk.invoicing.eta.gov.eg/einvoicingapi",
    "ereceipt_api": "https://sdk.invoicing.eta.gov.eg/ereceiptapi",
    "client_id": "your_client_id",
    "client_secret": "your_client_secret",
    "environment": "sandbox"
  },
  "company": {
    "name": "Your Company Name",
    "tax_id": "your_tax_id",
    "address": "Your Address",
    "phone": "+20xxxxxxxxxx",
    "email": "info@yourcompany.com"
  }
}
```

### Database

The application uses SQLite database located at `data/erp_pos.db`. The database is automatically created on first run.

## Troubleshooting

### Python Not Found

- Ensure Python is installed and added to PATH
- Reinstall Python with "Add to PATH" option checked

### Installation Fails

- Check internet connection
- Try running: `pip install --upgrade pip`
- Manually install: `pip install -r requirements.txt`

### ETA API Errors

- Verify Client ID and Client Secret are correct
- Check internet connection
- Ensure you're using the correct environment (sandbox vs production)
- Verify company information is complete

### Database Errors

- Ensure write permissions in the application folder
- Delete `data/erp_pos.db` to reset database (WARNING: This will delete all data)

## Project Structure

```
ERP_POS_System/
├── src/
│   ├── eta_api/          # ETA API integration modules
│   │   ├── auth.py       # Authentication
│   │   ├── einvoice.py   # E-Invoice API
│   │   └── ereceipt.py   # E-Receipt API
│   ├── database/         # Database models
│   │   └── models.py     # SQLAlchemy models
│   ├── erp/              # ERP modules
│   │   ├── inventory.py  # Inventory management
│   │   ├── customers.py  # Customer management
│   │   └── invoices.py   # Invoice management
│   ├── pos/              # POS modules
│   │   └── receipts.py   # Receipt management
│   └── gui/              # GUI application
│       └── main_window.py # Main window
├── data/                 # Database files (created automatically)
├── config.json           # Configuration file
├── requirements.txt      # Python dependencies
├── install.bat           # Installation script
├── run.bat              # Run script
├── main.py              # Main entry point
└── README.md            # This file
```

## Development

### Running from Source

1. Activate virtual environment:
   ```bash
   venv\Scripts\activate
   ```

2. Run application:
   ```bash
   python main.py
   ```

### Adding New Features

The codebase is modular and easy to extend:
- Add new API endpoints in `src/eta_api/`
- Add new database models in `src/database/models.py`
- Add new business logic in `src/erp/` or `src/pos/`
- Extend GUI in `src/gui/main_window.py`

## Support

For issues related to:
- **ETA API**: Contact Egyptian Tax Authority
- **Application**: Check the troubleshooting section or review the code

## License

This software is provided as-is for integration with the Egyptian Tax Authority e-invoicing system.

## Important Notes

1. **Digital Signature**: The current implementation uses API authentication. For production, you may need to implement digital signature signing as required by ETA.

2. **Testing**: Always test in sandbox environment before going live.

3. **Data Backup**: Regularly backup the `data/erp_pos.db` file.

4. **Security**: Keep your Client Secret secure and never share it.

5. **Compliance**: Ensure all invoices and receipts comply with ETA regulations.

## Version History

- **v1.0.0**: Initial release with full ERP/POS functionality and ETA integration

