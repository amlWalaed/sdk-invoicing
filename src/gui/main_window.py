"""
Main Window for ERP & POS System
"""
import sys
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QTabWidget, QPushButton, QTableWidget, QTableWidgetItem,
                             QLabel, QLineEdit, QMessageBox, QDialog, QFormLayout,
                             QDoubleSpinBox, QSpinBox, QComboBox, QTextEdit, QGroupBox)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
from datetime import datetime
import json
import os

from ..database.models import Database
from ..erp.inventory import InventoryManager
from ..erp.customers import CustomerManager
from ..erp.invoices import InvoiceManager
from ..pos.receipts import ReceiptManager
from ..eta_api.auth import ETAAuth


class SettingsDialog(QDialog):
    """Settings dialog for ETA API configuration"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("ETA API Settings")
        self.setModal(True)
        self.resize(500, 400)
        
        layout = QFormLayout()
        
        self.client_id = QLineEdit()
        self.client_secret = QLineEdit()
        self.client_secret.setEchoMode(QLineEdit.EchoMode.Password)
        self.environment = QComboBox()
        self.environment.addItems(['sandbox', 'production'])
        
        self.company_name = QLineEdit()
        self.company_tax_id = QLineEdit()
        self.company_address = QTextEdit()
        self.company_address.setMaximumHeight(80)
        self.company_phone = QLineEdit()
        self.company_email = QLineEdit()
        self.activity_code = QLineEdit()
        
        layout.addRow("Client ID:", self.client_id)
        layout.addRow("Client Secret:", self.client_secret)
        layout.addRow("Environment:", self.environment)
        layout.addRow("Company Name:", self.company_name)
        layout.addRow("Tax ID:", self.company_tax_id)
        layout.addRow("Address:", self.company_address)
        layout.addRow("Phone:", self.company_phone)
        layout.addRow("Email:", self.company_email)
        layout.addRow("Activity Code:", self.activity_code)
        
        buttons = QHBoxLayout()
        save_btn = QPushButton("Save")
        cancel_btn = QPushButton("Cancel")
        save_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        buttons.addWidget(save_btn)
        buttons.addWidget(cancel_btn)
        
        layout.addRow(buttons)
        self.setLayout(layout)
        
        self.load_settings()
    
    def load_settings(self):
        """Load settings from config file"""
        config_path = os.path.join(os.path.dirname(__file__), '..', '..', 'config.json')
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                config = json.load(f)
                eta_config = config.get('eta', {})
                company_config = config.get('company', {})
                
                self.client_id.setText(eta_config.get('client_id', ''))
                self.client_secret.setText(eta_config.get('client_secret', ''))
                env = eta_config.get('environment', 'sandbox')
                index = self.environment.findText(env)
                if index >= 0:
                    self.environment.setCurrentIndex(index)
                
                self.company_name.setText(company_config.get('name', ''))
                self.company_tax_id.setText(company_config.get('tax_id', ''))
                self.company_address.setPlainText(company_config.get('address', ''))
                self.company_phone.setText(company_config.get('phone', ''))
                self.company_email.setText(company_config.get('email', ''))
    
    def get_settings(self):
        """Get settings from dialog"""
        return {
            'client_id': self.client_id.text(),
            'client_secret': self.client_secret.text(),
            'environment': self.environment.currentText(),
            'company_name': self.company_name.text(),
            'company_tax_id': self.company_tax_id.text(),
            'company_address': self.company_address.toPlainText(),
            'company_phone': self.company_phone.text(),
            'company_email': self.company_email.text(),
            'activity_code': self.activity_code.text()
        }


class ProductDialog(QDialog):
    """Dialog for adding/editing products"""
    
    def __init__(self, parent=None, product=None):
        super().__init__(parent)
        self.product = product
        self.setWindowTitle("Add Product" if not product else "Edit Product")
        self.setModal(True)
        self.resize(400, 500)
        
        layout = QFormLayout()
        
        self.code = QLineEdit()
        self.name = QLineEdit()
        self.description = QTextEdit()
        self.description.setMaximumHeight(80)
        self.category = QLineEdit()
        self.barcode = QLineEdit()
        self.unit_price = QDoubleSpinBox()
        self.unit_price.setMaximum(999999.99)
        self.unit_price.setDecimals(2)
        self.cost_price = QDoubleSpinBox()
        self.cost_price.setMaximum(999999.99)
        self.cost_price.setDecimals(2)
        self.tax_rate = QDoubleSpinBox()
        self.tax_rate.setMaximum(1.0)
        self.tax_rate.setDecimals(4)
        self.tax_rate.setValue(0.14)
        self.stock_quantity = QDoubleSpinBox()
        self.stock_quantity.setMaximum(999999.99)
        self.stock_quantity.setDecimals(2)
        
        layout.addRow("Code *:", self.code)
        layout.addRow("Name *:", self.name)
        layout.addRow("Description:", self.description)
        layout.addRow("Category:", self.category)
        layout.addRow("Barcode:", self.barcode)
        layout.addRow("Unit Price *:", self.unit_price)
        layout.addRow("Cost Price:", self.cost_price)
        layout.addRow("Tax Rate:", self.tax_rate)
        layout.addRow("Stock Quantity:", self.stock_quantity)
        
        buttons = QHBoxLayout()
        save_btn = QPushButton("Save")
        cancel_btn = QPushButton("Cancel")
        save_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        buttons.addWidget(save_btn)
        buttons.addWidget(cancel_btn)
        
        layout.addRow(buttons)
        self.setLayout(layout)
        
        if product:
            self.code.setText(product.code)
            self.name.setText(product.name)
            self.description.setPlainText(product.description or '')
            self.category.setText(product.category or '')
            self.barcode.setText(product.barcode or '')
            self.unit_price.setValue(product.unit_price)
            self.cost_price.setValue(product.cost_price or 0)
            self.tax_rate.setValue(product.tax_rate)
            self.stock_quantity.setValue(product.stock_quantity)
            self.code.setEnabled(False)  # Don't allow code change
    
    def get_data(self):
        """Get product data from dialog"""
        return {
            'code': self.code.text(),
            'name': self.name.text(),
            'description': self.description.toPlainText(),
            'category': self.category.text(),
            'barcode': self.barcode.text(),
            'unit_price': self.unit_price.value(),
            'cost_price': self.cost_price.value(),
            'tax_rate': self.tax_rate.value(),
            'stock_quantity': self.stock_quantity.value()
        }


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ERP & POS System - ETA Integration")
        self.setGeometry(100, 100, 1200, 800)
        
        # Initialize database
        self.db = Database()
        self.db.init_default_data()
        
        # Initialize managers
        self.inventory_manager = InventoryManager(self.db)
        self.customer_manager = CustomerManager(self.db)
        
        # Load ETA auth if configured
        self.eta_auth = None
        self.load_eta_config()
        
        self.invoice_manager = InvoiceManager(self.db, self.eta_auth)
        self.receipt_manager = ReceiptManager(self.db, self.eta_auth)
        
        # Create UI
        self.init_ui()
        
        # Refresh data
        self.refresh_all()
    
    def load_eta_config(self):
        """Load ETA configuration"""
        config_path = os.path.join(os.path.dirname(__file__), '..', '..', 'config.json')
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                config = json.load(f)
                eta_config = config.get('eta', {})
                if eta_config.get('client_id') and eta_config.get('client_secret'):
                    self.eta_auth = ETAAuth(
                        base_url=eta_config.get('api_base'),
                        client_id=eta_config.get('client_id'),
                        client_secret=eta_config.get('client_secret')
                    )
    
    def init_ui(self):
        """Initialize user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout()
        central_widget.setLayout(layout)
        
        # Menu bar
        menubar = self.menuBar()
        settings_menu = menubar.addMenu("Settings")
        settings_action = settings_menu.addAction("ETA API Settings")
        settings_action.triggered.connect(self.show_settings)
        
        # Tabs
        tabs = QTabWidget()
        layout.addWidget(tabs)
        
        # Inventory Tab
        inventory_tab = self.create_inventory_tab()
        tabs.addTab(inventory_tab, "Inventory")
        
        # Customers Tab
        customers_tab = self.create_customers_tab()
        tabs.addTab(customers_tab, "Customers")
        
        # Invoices Tab
        invoices_tab = self.create_invoices_tab()
        tabs.addTab(invoices_tab, "Invoices")
        
        # POS Tab
        pos_tab = self.create_pos_tab()
        tabs.addTab(pos_tab, "POS")
        
        # Status bar
        self.statusBar().showMessage("Ready")
    
    def create_inventory_tab(self):
        """Create inventory management tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # Buttons
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("Add Product")
        edit_btn = QPushButton("Edit Product")
        delete_btn = QPushButton("Delete Product")
        refresh_btn = QPushButton("Refresh")
        
        add_btn.clicked.connect(self.add_product)
        edit_btn.clicked.connect(self.edit_product)
        delete_btn.clicked.connect(self.delete_product)
        refresh_btn.clicked.connect(self.refresh_products)
        
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(delete_btn)
        btn_layout.addWidget(refresh_btn)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        # Table
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(8)
        self.products_table.setHorizontalHeaderLabels([
            "ID", "Code", "Name", "Category", "Unit Price", "Tax Rate", "Stock", "Status"
        ])
        self.products_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.products_table)
        
        return widget
    
    def create_customers_tab(self):
        """Create customers management tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # Buttons
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("Add Customer")
        edit_btn = QPushButton("Edit Customer")
        delete_btn = QPushButton("Delete Customer")
        refresh_btn = QPushButton("Refresh")
        
        add_btn.clicked.connect(self.add_customer)
        edit_btn.clicked.connect(self.edit_customer)
        delete_btn.clicked.connect(self.delete_customer)
        refresh_btn.clicked.connect(self.refresh_customers)
        
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(delete_btn)
        btn_layout.addWidget(refresh_btn)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        # Table
        self.customers_table = QTableWidget()
        self.customers_table.setColumnCount(6)
        self.customers_table.setHorizontalHeaderLabels([
            "ID", "Name", "Tax ID", "Phone", "Email", "Type"
        ])
        self.customers_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.customers_table)
        
        return widget
    
    def create_invoices_tab(self):
        """Create invoices management tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # Buttons
        btn_layout = QHBoxLayout()
        create_btn = QPushButton("Create Invoice")
        submit_btn = QPushButton("Submit to ETA")
        refresh_btn = QPushButton("Refresh")
        
        create_btn.clicked.connect(self.create_invoice)
        submit_btn.clicked.connect(self.submit_invoice)
        refresh_btn.clicked.connect(self.refresh_invoices)
        
        btn_layout.addWidget(create_btn)
        btn_layout.addWidget(submit_btn)
        btn_layout.addWidget(refresh_btn)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        # Table
        self.invoices_table = QTableWidget()
        self.invoices_table.setColumnCount(7)
        self.invoices_table.setHorizontalHeaderLabels([
            "ID", "Invoice #", "Customer", "Date", "Total", "Status", "ETA Status"
        ])
        self.invoices_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.invoices_table)
        
        return widget
    
    def create_pos_tab(self):
        """Create POS tab"""
        widget = QWidget()
        layout = QHBoxLayout()
        widget.setLayout(layout)
        
        # Left side - Product selection
        left_panel = QGroupBox("Products")
        left_layout = QVBoxLayout()
        left_panel.setLayout(left_layout)
        
        search_layout = QHBoxLayout()
        self.product_search = QLineEdit()
        self.product_search.setPlaceholderText("Search products...")
        search_btn = QPushButton("Search")
        search_btn.clicked.connect(self.search_products)
        search_layout.addWidget(self.product_search)
        search_layout.addWidget(search_btn)
        left_layout.addLayout(search_layout)
        
        self.pos_products_table = QTableWidget()
        self.pos_products_table.setColumnCount(5)
        self.pos_products_table.setHorizontalHeaderLabels([
            "Code", "Name", "Price", "Stock", "Add"
        ])
        self.pos_products_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        left_layout.addWidget(self.pos_products_table)
        
        # Right side - Cart and checkout
        right_panel = QGroupBox("Cart")
        right_layout = QVBoxLayout()
        right_panel.setLayout(right_layout)
        
        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(5)
        self.cart_table.setHorizontalHeaderLabels([
            "Product", "Qty", "Price", "Total", "Remove"
        ])
        right_layout.addWidget(self.cart_table)
        
        total_layout = QHBoxLayout()
        total_layout.addWidget(QLabel("Total:"))
        self.total_label = QLabel("0.00 EGP")
        self.total_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        total_layout.addWidget(self.total_label)
        total_layout.addStretch()
        right_layout.addLayout(total_layout)
        
        checkout_layout = QHBoxLayout()
        payment_method = QComboBox()
        payment_method.addItems(["Cash", "Card", "Bank Transfer"])
        self.payment_method = payment_method
        
        checkout_btn = QPushButton("Checkout")
        checkout_btn.clicked.connect(self.checkout)
        clear_btn = QPushButton("Clear Cart")
        clear_btn.clicked.connect(self.clear_cart)
        
        checkout_layout.addWidget(QLabel("Payment:"))
        checkout_layout.addWidget(payment_method)
        checkout_layout.addWidget(checkout_btn)
        checkout_layout.addWidget(clear_btn)
        right_layout.addLayout(checkout_layout)
        
        layout.addWidget(left_panel, 2)
        layout.addWidget(right_panel, 1)
        
        self.cart_items = []
        
        return widget
    
    def refresh_all(self):
        """Refresh all data"""
        self.refresh_products()
        self.refresh_customers()
        self.refresh_invoices()
        self.refresh_pos_products()
    
    def refresh_products(self):
        """Refresh products table"""
        products = self.inventory_manager.get_all_products()
        self.products_table.setRowCount(len(products))
        
        for row, product in enumerate(products):
            self.products_table.setItem(row, 0, QTableWidgetItem(str(product.id)))
            self.products_table.setItem(row, 1, QTableWidgetItem(product.code))
            self.products_table.setItem(row, 2, QTableWidgetItem(product.name))
            self.products_table.setItem(row, 3, QTableWidgetItem(product.category or ''))
            self.products_table.setItem(row, 4, QTableWidgetItem(f"{product.unit_price:.2f}"))
            self.products_table.setItem(row, 5, QTableWidgetItem(f"{product.tax_rate*100:.2f}%"))
            self.products_table.setItem(row, 6, QTableWidgetItem(f"{product.stock_quantity:.2f}"))
            self.products_table.setItem(row, 7, QTableWidgetItem("Active" if product.is_active else "Inactive"))
    
    def refresh_customers(self):
        """Refresh customers table"""
        customers = self.customer_manager.get_all_customers()
        self.customers_table.setRowCount(len(customers))
        
        for row, customer in enumerate(customers):
            self.customers_table.setItem(row, 0, QTableWidgetItem(str(customer.id)))
            self.customers_table.setItem(row, 1, QTableWidgetItem(customer.name))
            self.customers_table.setItem(row, 2, QTableWidgetItem(customer.tax_id or ''))
            self.customers_table.setItem(row, 3, QTableWidgetItem(customer.phone or ''))
            self.customers_table.setItem(row, 4, QTableWidgetItem(customer.email or ''))
            self.customers_table.setItem(row, 5, QTableWidgetItem("Business" if customer.customer_type == 'B' else "Person"))
    
    def refresh_invoices(self):
        """Refresh invoices table"""
        invoices = self.invoice_manager.get_all_invoices()
        self.invoices_table.setRowCount(len(invoices))
        
        for row, invoice in enumerate(invoices):
            self.invoices_table.setItem(row, 0, QTableWidgetItem(str(invoice.id)))
            self.invoices_table.setItem(row, 1, QTableWidgetItem(invoice.invoice_number))
            self.invoices_table.setItem(row, 2, QTableWidgetItem(invoice.customer.name if invoice.customer else ''))
            self.invoices_table.setItem(row, 3, QTableWidgetItem(invoice.invoice_date.strftime("%Y-%m-%d")))
            self.invoices_table.setItem(row, 4, QTableWidgetItem(f"{invoice.total_amount:.2f}"))
            self.invoices_table.setItem(row, 5, QTableWidgetItem(invoice.status))
            self.invoices_table.setItem(row, 6, QTableWidgetItem(invoice.eta_status or 'Not Submitted'))
    
    def refresh_pos_products(self):
        """Refresh POS products table"""
        products = self.inventory_manager.get_all_products(active_only=True)
        self.pos_products_table.setRowCount(len(products))
        
        for row, product in enumerate(products):
            self.pos_products_table.setItem(row, 0, QTableWidgetItem(product.code))
            self.pos_products_table.setItem(row, 1, QTableWidgetItem(product.name))
            self.pos_products_table.setItem(row, 2, QTableWidgetItem(f"{product.unit_price:.2f}"))
            self.pos_products_table.setItem(row, 3, QTableWidgetItem(f"{product.stock_quantity:.2f}"))
            
            add_btn = QPushButton("Add")
            add_btn.clicked.connect(lambda checked, p=product: self.add_to_cart(p))
            self.pos_products_table.setCellWidget(row, 4, add_btn)
    
    def add_product(self):
        """Add new product"""
        dialog = ProductDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            if not data['code'] or not data['name']:
                QMessageBox.warning(self, "Error", "Code and Name are required")
                return
            
            try:
                self.inventory_manager.add_product(**data)
                self.refresh_products()
                self.refresh_pos_products()
                QMessageBox.information(self, "Success", "Product added successfully")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to add product: {str(e)}")
    
    def edit_product(self):
        """Edit selected product"""
        selected = self.products_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Warning", "Please select a product")
            return
        
        product_id = int(self.products_table.item(selected[0].row(), 0).text())
        product = self.inventory_manager.get_product(product_id=product_id)
        
        if product:
            dialog = ProductDialog(self, product)
            if dialog.exec():
                data = dialog.get_data()
                try:
                    self.inventory_manager.update_product(product_id, **{k: v for k, v in data.items() if k != 'code'})
                    self.refresh_products()
                    self.refresh_pos_products()
                    QMessageBox.information(self, "Success", "Product updated successfully")
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to update product: {str(e)}")
    
    def delete_product(self):
        """Delete selected product"""
        selected = self.products_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Warning", "Please select a product")
            return
        
        reply = QMessageBox.question(self, "Confirm", "Are you sure you want to delete this product?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            product_id = int(self.products_table.item(selected[0].row(), 0).text())
            try:
                self.inventory_manager.delete_product(product_id)
                self.refresh_products()
                self.refresh_pos_products()
                QMessageBox.information(self, "Success", "Product deleted successfully")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete product: {str(e)}")
    
    def add_customer(self):
        """Add new customer"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Add Customer")
        dialog.setModal(True)
        layout = QFormLayout()
        
        name = QLineEdit()
        tax_id = QLineEdit()
        address = QTextEdit()
        address.setMaximumHeight(80)
        phone = QLineEdit()
        email = QLineEdit()
        customer_type = QComboBox()
        customer_type.addItems(["Business", "Person"])
        
        layout.addRow("Name *:", name)
        layout.addRow("Tax ID:", tax_id)
        layout.addRow("Address:", address)
        layout.addRow("Phone:", phone)
        layout.addRow("Email:", email)
        layout.addRow("Type:", customer_type)
        
        buttons = QHBoxLayout()
        save_btn = QPushButton("Save")
        cancel_btn = QPushButton("Cancel")
        save_btn.clicked.connect(dialog.accept)
        cancel_btn.clicked.connect(dialog.reject)
        buttons.addWidget(save_btn)
        buttons.addWidget(cancel_btn)
        layout.addRow(buttons)
        dialog.setLayout(layout)
        
        if dialog.exec():
            if not name.text():
                QMessageBox.warning(self, "Error", "Name is required")
                return
            
            try:
                self.customer_manager.add_customer(
                    name=name.text(),
                    tax_id=tax_id.text() or None,
                    address=address.toPlainText() or None,
                    phone=phone.text() or None,
                    email=email.text() or None,
                    customer_type='B' if customer_type.currentText() == "Business" else 'P'
                )
                self.refresh_customers()
                QMessageBox.information(self, "Success", "Customer added successfully")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to add customer: {str(e)}")
    
    def edit_customer(self):
        """Edit selected customer"""
        selected = self.customers_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Warning", "Please select a customer")
            return
        
        QMessageBox.information(self, "Info", "Edit customer functionality - implement similar to edit_product")
    
    def delete_customer(self):
        """Delete selected customer"""
        selected = self.customers_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Warning", "Please select a customer")
            return
        
        reply = QMessageBox.question(self, "Confirm", "Are you sure you want to delete this customer?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            customer_id = int(self.customers_table.item(selected[0].row(), 0).text())
            try:
                self.customer_manager.delete_customer(customer_id)
                self.refresh_customers()
                QMessageBox.information(self, "Success", "Customer deleted successfully")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete customer: {str(e)}")
    
    def create_invoice(self):
        """Create new invoice"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Create Invoice")
        dialog.setModal(True)
        dialog.resize(700, 600)
        layout = QVBoxLayout()
        
        # Customer selection
        customer_group = QGroupBox("Customer")
        customer_layout = QFormLayout()
        customer_combo = QComboBox()
        customers = self.customer_manager.get_all_customers()
        for customer in customers:
            customer_combo.addItem(f"{customer.name} ({customer.tax_id or 'No Tax ID'})", customer.id)
        customer_layout.addRow("Customer *:", customer_combo)
        customer_group.setLayout(customer_layout)
        layout.addWidget(customer_group)
        
        # Invoice details
        details_group = QGroupBox("Invoice Details")
        details_layout = QFormLayout()
        invoice_number = QLineEdit()
        invoice_number.setText(f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}")
        invoice_date = QLineEdit()
        invoice_date.setText(datetime.now().strftime("%Y-%m-%d"))
        invoice_date.setPlaceholderText("YYYY-MM-DD")
        details_layout.addRow("Invoice Number *:", invoice_number)
        details_layout.addRow("Date *:", invoice_date)
        details_group.setLayout(details_layout)
        layout.addWidget(details_group)
        
        # Items
        items_group = QGroupBox("Items")
        items_layout = QVBoxLayout()
        items_table = QTableWidget()
        items_table.setColumnCount(5)
        items_table.setHorizontalHeaderLabels(["Product", "Description", "Quantity", "Unit Price", "Remove"])
        items_layout.addWidget(items_table)
        
        add_item_layout = QHBoxLayout()
        product_combo = QComboBox()
        products = self.inventory_manager.get_all_products(active_only=True)
        for product in products:
            product_combo.addItem(f"{product.code} - {product.name} ({product.unit_price:.2f} EGP)", product.id)
        quantity_spin = QDoubleSpinBox()
        quantity_spin.setMinimum(0.01)
        quantity_spin.setMaximum(9999)
        quantity_spin.setValue(1)
        quantity_spin.setDecimals(2)
        add_item_btn = QPushButton("Add Item")
        add_item_layout.addWidget(QLabel("Product:"))
        add_item_layout.addWidget(product_combo)
        add_item_layout.addWidget(QLabel("Qty:"))
        add_item_layout.addWidget(quantity_spin)
        add_item_layout.addWidget(add_item_btn)
        items_layout.addLayout(add_item_layout)
        items_group.setLayout(items_layout)
        layout.addWidget(items_group)
        
        invoice_items = []
        
        def add_item():
            if product_combo.currentIndex() < 0:
                return
            product_id = product_combo.currentData()
            product = self.inventory_manager.get_product(product_id=product_id)
            if not product:
                return
            
            qty = quantity_spin.value()
            row = items_table.rowCount()
            items_table.insertRow(row)
            items_table.setItem(row, 0, QTableWidgetItem(product.name))
            items_table.setItem(row, 1, QTableWidgetItem(product.name))
            items_table.setItem(row, 2, QTableWidgetItem(str(qty)))
            items_table.setItem(row, 3, QTableWidgetItem(f"{product.unit_price:.2f}"))
            
            remove_btn = QPushButton("Remove")
            remove_btn.clicked.connect(lambda checked, r=row: remove_item(r))
            items_table.setCellWidget(row, 4, remove_btn)
            
            invoice_items.append({
                'product_id': product_id,
                'quantity': qty,
                'unit_price': product.unit_price,
                'description': product.name,
                'tax_rate': product.tax_rate
            })
        
        def remove_item(row):
            items_table.removeRow(row)
            if row < len(invoice_items):
                invoice_items.pop(row)
        
        add_item_btn.clicked.connect(add_item)
        
        # Buttons
        buttons = QHBoxLayout()
        save_btn = QPushButton("Create Invoice")
        cancel_btn = QPushButton("Cancel")
        save_btn.clicked.connect(dialog.accept)
        cancel_btn.clicked.connect(dialog.reject)
        buttons.addWidget(save_btn)
        buttons.addWidget(cancel_btn)
        layout.addLayout(buttons)
        
        dialog.setLayout(layout)
        
        if dialog.exec():
            if not customer_combo.currentData():
                QMessageBox.warning(self, "Error", "Please select a customer")
                return
            
            if not invoice_items:
                QMessageBox.warning(self, "Error", "Please add at least one item")
                return
            
            try:
                from datetime import datetime as dt
                invoice_date_obj = dt.strptime(invoice_date.text(), "%Y-%m-%d")
                
                invoice = self.invoice_manager.create_invoice(
                    invoice_number=invoice_number.text(),
                    customer_id=customer_combo.currentData(),
                    items=invoice_items,
                    invoice_date=invoice_date_obj
                )
                
                self.refresh_invoices()
                QMessageBox.information(self, "Success", f"Invoice created successfully!\nInvoice #: {invoice.invoice_number}")
            except ValueError:
                QMessageBox.warning(self, "Error", "Invalid date format. Use YYYY-MM-DD")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to create invoice: {str(e)}")
    
    def submit_invoice(self):
        """Submit selected invoice to ETA"""
        selected = self.invoices_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Warning", "Please select an invoice")
            return
        
        if not self.eta_auth:
            QMessageBox.warning(self, "Warning", "ETA API not configured. Please configure in Settings.")
            return
        
        invoice_id = int(self.invoices_table.item(selected[0].row(), 0).text())
        
        reply = QMessageBox.question(self, "Confirm", "Submit this invoice to ETA?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            try:
                result = self.invoice_manager.submit_to_eta(invoice_id)
                if result.get('success'):
                    QMessageBox.information(self, "Success", f"Invoice submitted successfully!\nUUID: {result['data'].get('uuid', '')}")
                else:
                    QMessageBox.critical(self, "Error", f"Failed to submit invoice: {result.get('error', 'Unknown error')}")
                self.refresh_invoices()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to submit invoice: {str(e)}")
    
    def search_products(self):
        """Search products in POS"""
        search_term = self.product_search.text().lower()
        products = self.inventory_manager.get_all_products(active_only=True)
        
        filtered = [p for p in products if search_term in p.name.lower() or search_term in p.code.lower()]
        self.pos_products_table.setRowCount(len(filtered))
        
        for row, product in enumerate(filtered):
            self.pos_products_table.setItem(row, 0, QTableWidgetItem(product.code))
            self.pos_products_table.setItem(row, 1, QTableWidgetItem(product.name))
            self.pos_products_table.setItem(row, 2, QTableWidgetItem(f"{product.unit_price:.2f}"))
            self.pos_products_table.setItem(row, 3, QTableWidgetItem(f"{product.stock_quantity:.2f}"))
            
            add_btn = QPushButton("Add")
            add_btn.clicked.connect(lambda checked, p=product: self.add_to_cart(p))
            self.pos_products_table.setCellWidget(row, 4, add_btn)
    
    def add_to_cart(self, product):
        """Add product to cart"""
        # Check if product already in cart
        for item in self.cart_items:
            if item['product_id'] == product.id:
                item['quantity'] += 1
                self.update_cart_display()
                return
        
        # Add new item
        self.cart_items.append({
            'product_id': product.id,
            'code': product.code,
            'name': product.name,
            'unit_price': product.unit_price,
            'quantity': 1,
            'tax_rate': product.tax_rate
        })
        self.update_cart_display()
    
    def update_cart_display(self):
        """Update cart table display"""
        self.cart_table.setRowCount(len(self.cart_items))
        total = 0
        
        for row, item in enumerate(self.cart_items):
            item_total = item['quantity'] * item['unit_price'] * (1 + item['tax_rate'])
            total += item_total
            
            self.cart_table.setItem(row, 0, QTableWidgetItem(item['name']))
            self.cart_table.setItem(row, 1, QTableWidgetItem(str(item['quantity'])))
            self.cart_table.setItem(row, 2, QTableWidgetItem(f"{item['unit_price']:.2f}"))
            self.cart_table.setItem(row, 3, QTableWidgetItem(f"{item_total:.2f}"))
            
            remove_btn = QPushButton("Remove")
            remove_btn.clicked.connect(lambda checked, idx=row: self.remove_from_cart(idx))
            self.cart_table.setCellWidget(row, 4, remove_btn)
        
        self.total_label.setText(f"{total:.2f} EGP")
    
    def remove_from_cart(self, index):
        """Remove item from cart"""
        if 0 <= index < len(self.cart_items):
            self.cart_items.pop(index)
            self.update_cart_display()
    
    def clear_cart(self):
        """Clear cart"""
        self.cart_items = []
        self.update_cart_display()
    
    def checkout(self):
        """Process checkout"""
        if not self.cart_items:
            QMessageBox.warning(self, "Warning", "Cart is empty")
            return
        
        if not self.eta_auth:
            QMessageBox.warning(self, "Warning", "ETA API not configured. Receipt will be saved locally only.")
        
        # Generate receipt number
        receipt_number = f"RCP-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Prepare items
        items = []
        for item in self.cart_items:
            items.append({
                'product_id': item['product_id'],
                'quantity': item['quantity'],
                'unit_price': item['unit_price'],
                'description': item['name'],
                'tax_rate': item['tax_rate']
            })
        
        try:
            receipt = self.receipt_manager.create_receipt(
                receipt_number=receipt_number,
                items=items,
                payment_method=self.payment_method.currentText()
            )
            
            # Submit to ETA if configured
            if self.eta_auth:
                result = self.receipt_manager.submit_to_eta(receipt.id)
                if result.get('success'):
                    QMessageBox.information(self, "Success", 
                                          f"Receipt created and submitted to ETA!\nReceipt #: {receipt_number}\nUUID: {result['data'].get('uuid', '')}")
                else:
                    QMessageBox.warning(self, "Warning", 
                                      f"Receipt created but ETA submission failed: {result.get('error', 'Unknown error')}")
            else:
                QMessageBox.information(self, "Success", f"Receipt created!\nReceipt #: {receipt_number}")
            
            self.clear_cart()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to process checkout: {str(e)}")
    
    def show_settings(self):
        """Show settings dialog"""
        dialog = SettingsDialog(self)
        if dialog.exec():
            settings = dialog.get_settings()
            
            # Save to config.json
            config_path = os.path.join(os.path.dirname(__file__), '..', '..', 'config.json')
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            config['eta']['client_id'] = settings['client_id']
            config['eta']['client_secret'] = settings['client_secret']
            config['eta']['environment'] = settings['environment']
            config['company']['name'] = settings['company_name']
            config['company']['tax_id'] = settings['company_tax_id']
            config['company']['address'] = settings['company_address']
            config['company']['phone'] = settings['company_phone']
            config['company']['email'] = settings['company_email']
            
            with open(config_path, 'w') as f:
                json.dump(config, f, indent=2)
            
            # Update company in database
            session = self.db.get_session()
            try:
                from ..database.models import Company
                company = session.query(Company).first()
                if company:
                    company.name = settings['company_name']
                    company.tax_id = settings['company_tax_id']
                    company.address = settings['company_address']
                    company.phone = settings['company_phone']
                    company.email = settings['company_email']
                    company.activity_code = settings['activity_code']
                    session.commit()
            finally:
                session.close()
            
            # Reload ETA auth
            self.load_eta_config()
            self.invoice_manager.eta_auth = self.eta_auth
            self.invoice_manager.eta_api = EInvoiceAPI(self.eta_auth) if self.eta_auth else None
            self.receipt_manager.eta_auth = self.eta_auth
            self.receipt_manager.eta_api = EReceiptAPI(self.eta_auth) if self.eta_auth else None
            
            QMessageBox.information(self, "Success", "Settings saved successfully")


def main():
    """Main entry point"""
    from PyQt6.QtWidgets import QApplication
    
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()

