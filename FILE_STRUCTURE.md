# Complete File Structure

```
ERP_POS_System/
│
├── 📄 main.py                          # Main entry point - launches GUI application
├── 📄 requirements.txt                 # Python dependencies list
├── 📄 config.json                      # Configuration file (ETA credentials, company info)
├── 📄 install.bat                      # Windows installation script
├── 📄 run.bat                          # Quick launch script
├── 📄 .gitignore                       # Git ignore file
│
├── 📚 Documentation/
│   ├── README.md                       # Complete documentation
│   ├── INSTALLATION_GUIDE.md           # Detailed installation steps
│   ├── API_USAGE_GUIDE.md              # ETA API integration guide
│   ├── QUICK_START.md                  # Quick start guide
│   ├── PROJECT_SUMMARY.md              # Project overview
│   └── FILE_STRUCTURE.md                # This file
│
└── 📁 src/                             # Source code directory
    │
    ├── 📄 __init__.py                  # Package initialization
    │
    ├── 📁 eta_api/                     # ETA API Integration Module
    │   ├── 📄 __init__.py
    │   ├── 📄 auth.py                  # OAuth2 authentication
    │   ├── 📄 einvoice.py              # E-Invoice API client
    │   └── 📄 ereceipt.py              # E-Receipt API client
    │
    ├── 📁 database/                     # Database Module
    │   ├── 📄 __init__.py
    │   └── 📄 models.py                # SQLAlchemy database models
    │                                    #   - Product
    │                                    #   - Customer
    │                                    #   - Invoice
    │                                    #   - InvoiceItem
    │                                    #   - Receipt
    │                                    #   - ReceiptItem
    │                                    #   - Company
    │                                    #   - Database class
    │
    ├── 📁 erp/                          # ERP Module
    │   ├── 📄 __init__.py
    │   ├── 📄 inventory.py             # Inventory management
    │   ├── 📄 customers.py             # Customer management
    │   └── 📄 invoices.py              # Invoice management & ETA submission
    │
    ├── 📁 pos/                          # POS Module
    │   ├── 📄 __init__.py
    │   └── 📄 receipts.py               # Receipt management & ETA submission
    │
    └── 📁 gui/                          # GUI Module
        ├── 📄 __init__.py
        └── 📄 main_window.py            # Main application window
                                        #   - Inventory tab
                                        #   - Customers tab
                                        #   - Invoices tab
                                        #   - POS tab
                                        #   - Settings dialog
                                        #   - Product dialog
                                        #   - Customer dialog
                                        #   - Invoice creation dialog

📁 data/                                 # Created automatically on first run
    └── 📄 erp_pos.db                   # SQLite database file

📁 venv/                                 # Created by install.bat
    └── ...                             # Python virtual environment
```

## File Descriptions

### Root Files

- **main.py**: Entry point that launches the PyQt6 GUI application
- **requirements.txt**: Lists all Python packages needed (PyQt6, SQLAlchemy, requests, etc.)
- **config.json**: Stores ETA API credentials and company information
- **install.bat**: Automated installation script for Windows
- **run.bat**: Quick launch script that activates venv and runs the app
- **.gitignore**: Excludes sensitive files and build artifacts from version control

### Documentation Files

- **README.md**: Complete system documentation with features, usage, troubleshooting
- **INSTALLATION_GUIDE.md**: Step-by-step installation instructions
- **API_USAGE_GUIDE.md**: Detailed guide for ETA API integration
- **QUICK_START.md**: 5-minute quick start guide
- **PROJECT_SUMMARY.md**: Overview of what was built
- **FILE_STRUCTURE.md**: This file - complete file structure

### Source Code Modules

#### eta_api/ - ETA API Integration
- **auth.py**: Handles OAuth2 authentication with ETA
- **einvoice.py**: E-Invoice API operations (submit, status, cancel)
- **ereceipt.py**: E-Receipt API operations (submit, status)

#### database/ - Database Layer
- **models.py**: SQLAlchemy ORM models for all database tables

#### erp/ - ERP Business Logic
- **inventory.py**: Product/inventory CRUD operations
- **customers.py**: Customer CRUD operations
- **invoices.py**: Invoice creation and ETA submission

#### pos/ - POS Business Logic
- **receipts.py**: Receipt creation and ETA submission

#### gui/ - User Interface
- **main_window.py**: Complete PyQt6 GUI with all tabs and dialogs

## Data Flow

```
User Input (GUI)
    ↓
Business Logic (ERP/POS)
    ↓
Database (SQLAlchemy)
    ↓
ETA API (eta_api)
    ↓
ETA Servers
```

## Module Dependencies

```
main.py
    ↓
gui/main_window.py
    ├──→ erp/inventory.py
    ├──→ erp/customers.py
    ├──→ erp/invoices.py
    ├──→ pos/receipts.py
    └──→ database/models.py
            ↓
        erp/invoices.py → eta_api/einvoice.py → eta_api/auth.py
        pos/receipts.py → eta_api/ereceipt.py → eta_api/auth.py
```

## Key Components

### 1. Configuration System
- **config.json**: Centralized configuration
- GUI settings dialog for easy configuration
- Environment support (sandbox/production)

### 2. Database System
- SQLite database (portable, no server needed)
- SQLAlchemy ORM (easy to migrate to other databases)
- Automatic schema creation
- Data models for all entities

### 3. API Integration
- Modular API clients
- Centralized authentication
- Error handling
- Status tracking

### 4. User Interface
- Tabbed interface for different functions
- Forms for data entry
- Tables for data display
- Dialogs for operations

## Generated Files (Not in Repository)

These files are created automatically:

- **data/erp_pos.db**: SQLite database (created on first run)
- **venv/**: Python virtual environment (created by install.bat)
- **__pycache__/**: Python bytecode cache (ignored by git)

## Installation Creates

When you run `install.bat`:

1. Creates `venv/` folder with Python virtual environment
2. Installs all packages from `requirements.txt`
3. Creates `data/` folder (on first run)
4. Creates `data/erp_pos.db` database (on first run)

## Runtime Files

During application execution:

- Database file grows as data is added
- Config file may be updated (settings changes)
- Logs may be created (if logging implemented)

## Backup Recommendations

Regularly backup:

1. **data/erp_pos.db** - All your data
2. **config.json** - Configuration (contains credentials)
3. **src/** - Source code (if customized)

## File Sizes (Approximate)

- Source code: ~50 KB
- Documentation: ~100 KB
- Database: Starts at ~50 KB, grows with data
- Virtual environment: ~200 MB (after installation)
- Total installed size: ~250 MB

## Version Control

Files to commit:
- All `.py` files
- `requirements.txt`
- `config.json` (template, remove credentials)
- Documentation files
- Batch files

Files to ignore (in .gitignore):
- `venv/`
- `data/`
- `__pycache__/`
- `.env` (if created)
- `*.db`

## Notes

- All Python files use UTF-8 encoding
- Database uses SQLite format
- Configuration uses JSON format
- Documentation uses Markdown format
- Batch files are Windows-specific

