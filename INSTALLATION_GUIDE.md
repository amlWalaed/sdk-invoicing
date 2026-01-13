# Complete Installation Guide - ERP & POS System for Windows 11

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Step-by-Step Installation](#step-by-step-installation)
3. [Configuration](#configuration)
4. [First Run](#first-run)
5. [Verification](#verification)
6. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software

1. **Windows 11** (or Windows 10)
2. **Python 3.8 or higher**
   - Download from: https://www.python.org/downloads/
   - During installation, **MUST CHECK** "Add Python to PATH"

### Required Information

Before starting, gather:
- ETA Client ID (from Egyptian Tax Authority)
- ETA Client Secret (from Egyptian Tax Authority)
- Company Tax ID
- Company Address
- Company Phone Number
- Company Email
- Activity Code (if applicable)

---

## Step-by-Step Installation

### Step 1: Verify Python Installation

1. Open **Command Prompt** (Press `Win + R`, type `cmd`, press Enter)
2. Type: `python --version`
3. You should see: `Python 3.x.x`
4. If not, install Python from https://www.python.org/downloads/

### Step 2: Download/Extract Application

1. Download the application files
2. Extract to a folder (e.g., `C:\ERP_POS_System`)
3. Note the full path to this folder

### Step 3: Run Installation Script

**Option A: Using Batch File (Recommended)**

1. Navigate to the application folder in File Explorer
2. Double-click `install.bat`
3. Wait for installation to complete (5-10 minutes)
4. You'll see "Installation completed successfully!"

**Option B: Manual Installation**

1. Open Command Prompt
2. Navigate to application folder:
   ```cmd
   cd C:\ERP_POS_System
   ```
3. Create virtual environment:
   ```cmd
   python -m venv venv
   ```
4. Activate virtual environment:
   ```cmd
   venv\Scripts\activate
   ```
5. Upgrade pip:
   ```cmd
   python -m pip install --upgrade pip
   ```
6. Install requirements:
   ```cmd
   pip install -r requirements.txt
   ```

### Step 4: Verify Installation

1. Check that `venv` folder exists in application directory
2. Check that `data` folder will be created on first run
3. Verify `config.json` exists

---

## Configuration

### Method 1: Using GUI (Recommended)

1. **Start the Application**:
   - Double-click `run.bat`
   - Or run: `python main.py` from Command Prompt (with venv activated)

2. **Open Settings**:
   - Click **Settings** menu → **ETA API Settings**

3. **Enter ETA Credentials**:
   - **Client ID**: Your ETA Client ID
   - **Client Secret**: Your ETA Client Secret
   - **Environment**: Select "sandbox" for testing or "production" for live

4. **Enter Company Information**:
   - **Company Name**: Your registered company name
   - **Tax ID**: Your company tax ID
   - **Address**: Full company address
   - **Phone**: Company phone number
   - **Email**: Company email address
   - **Activity Code**: Your activity code (if applicable)

5. **Save Settings**:
   - Click **Save** button
   - You'll see "Settings saved successfully" message

### Method 2: Manual Configuration

1. Open `config.json` in a text editor
2. Update the following sections:

```json
{
  "eta": {
    "client_id": "YOUR_CLIENT_ID_HERE",
    "client_secret": "YOUR_CLIENT_SECRET_HERE",
    "environment": "sandbox"
  },
  "company": {
    "name": "Your Company Name",
    "tax_id": "YOUR_TAX_ID",
    "address": "Your Full Address",
    "phone": "+20xxxxxxxxxx",
    "email": "info@yourcompany.com"
  }
}
```

3. Save the file

---

## First Run

### 1. Start the Application

- Double-click `run.bat`
- The application window should open

### 2. Add Initial Data

**Add Products**:
1. Go to **Inventory** tab
2. Click **Add Product**
3. Fill in:
   - Code: `PROD001` (unique identifier)
   - Name: `Product Name`
   - Unit Price: `100.00`
   - (Optional) Stock Quantity: `100`
4. Click **Save**
5. Repeat for all products

**Add Customers** (for invoicing):
1. Go to **Customers** tab
2. Click **Add Customer**
3. Fill in customer details
4. Click **Save**

### 3. Test ETA Connection

**Test E-Invoice Submission**:
1. Create a test invoice (if invoice creation is implemented)
2. Select the invoice
3. Click **Submit to ETA**
4. Check status in the table

**Test E-Receipt Submission**:
1. Go to **POS** tab
2. Add products to cart
3. Click **Checkout**
4. Receipt will be automatically submitted to ETA

---

## Verification

### Verify Installation

1. **Python Environment**:
   ```cmd
   python --version
   ```
   Should show Python 3.8+

2. **Virtual Environment**:
   ```cmd
   venv\Scripts\activate
   python --version
   ```
   Should show Python version

3. **Dependencies**:
   ```cmd
   pip list
   ```
   Should show: requests, PyQt6, sqlalchemy, etc.

### Verify Configuration

1. Open `config.json`
2. Verify all fields are filled correctly
3. Check that Client ID and Secret are not empty

### Verify Database

1. Run the application
2. Check that `data/erp_pos.db` file is created
3. Application should start without errors

### Verify ETA Connection

1. Open application
2. Go to Settings → ETA API Settings
3. Verify credentials are saved
4. Try submitting a test document

---

## Troubleshooting

### Problem: "Python is not recognized"

**Solution**:
1. Reinstall Python
2. During installation, check "Add Python to PATH"
3. Or manually add Python to PATH:
   - Search "Environment Variables" in Windows
   - Edit "Path" variable
   - Add Python installation directory

### Problem: Installation fails with "pip" errors

**Solution**:
1. Upgrade pip manually:
   ```cmd
   python -m pip install --upgrade pip
   ```
2. Try installing requirements one by one:
   ```cmd
   pip install requests
   pip install PyQt6
   pip install sqlalchemy
   ```

### Problem: "Module not found" errors

**Solution**:
1. Ensure virtual environment is activated:
   ```cmd
   venv\Scripts\activate
   ```
2. Reinstall requirements:
   ```cmd
   pip install -r requirements.txt
   ```

### Problem: Application won't start

**Solution**:
1. Check Python version: `python --version` (must be 3.8+)
2. Ensure virtual environment is activated
3. Check for error messages in Command Prompt
4. Verify all files are present in the directory

### Problem: ETA API authentication fails

**Solution**:
1. Verify Client ID and Client Secret are correct
2. Check internet connection
3. Verify environment setting (sandbox vs production)
4. Check ETA API status: https://sdk.invoicing.eta.gov.eg/

### Problem: Database errors

**Solution**:
1. Ensure write permissions in application folder
2. Check that `data` folder exists or can be created
3. If corrupted, delete `data/erp_pos.db` (WARNING: Deletes all data)
4. Restart application to recreate database

### Problem: GUI doesn't appear

**Solution**:
1. Check if PyQt6 is installed: `pip show PyQt6`
2. Reinstall PyQt6: `pip install --force-reinstall PyQt6`
3. Check Windows display settings
4. Try running from Command Prompt to see error messages

---

## Quick Start Checklist

- [ ] Python 3.8+ installed and in PATH
- [ ] Application files extracted to a folder
- [ ] `install.bat` executed successfully
- [ ] Virtual environment created (`venv` folder exists)
- [ ] All dependencies installed
- [ ] `config.json` configured with ETA credentials
- [ ] Company information entered
- [ ] Application starts without errors
- [ ] At least one product added to inventory
- [ ] Test ETA connection successful

---

## Next Steps After Installation

1. **Complete Company Setup**:
   - Verify all company information is correct
   - Add company logo (if needed)

2. **Import Initial Data**:
   - Add all products
   - Add all customers
   - Set up categories

3. **Test All Features**:
   - Create test invoice
   - Submit to ETA (sandbox)
   - Create test receipt
   - Submit to ETA (sandbox)

4. **Train Users**:
   - Show inventory management
   - Show POS operations
   - Show invoice creation
   - Show ETA submission process

5. **Go Live**:
   - Switch environment to "production"
   - Start using for real transactions
   - Monitor ETA submissions

---

## Support Resources

- **ETA API Documentation**: https://sdk.invoicing.eta.gov.eg/api/
- **Python Documentation**: https://docs.python.org/
- **PyQt6 Documentation**: https://www.riverbankcomputing.com/static/Docs/PyQt6/

---

## Security Notes

1. **Never share** your Client Secret
2. **Keep** `config.json` secure
3. **Backup** database regularly
4. **Use** sandbox environment for testing
5. **Verify** all submissions before going live

---

## Maintenance

### Regular Tasks

1. **Backup Database**:
   - Copy `data/erp_pos.db` regularly
   - Store backups securely

2. **Update Dependencies**:
   ```cmd
   pip install --upgrade -r requirements.txt
   ```

3. **Check ETA Status**:
   - Monitor submission status
   - Review rejected documents

4. **Update Company Info**:
   - Keep company information current
   - Update tax information as needed

---

**Installation Complete!** You're now ready to use the ERP & POS System with ETA integration.

