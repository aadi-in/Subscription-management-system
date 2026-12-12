# PayOrbit Subscription Management System
> **Unified SaaS Subscription, Recurring Billing & Revenue Operations Platform**  
> *End-to-end lifecycle automation for product catalogs, dynamic quotations, recurring billing engines, smart discounts, UPI payment reconciliation, and real-time MRR/ARR analytics.*

---

## 1. Overview & Business Context

Modern SaaS and B2B software businesses deal with recurring contracts, modular add-ons, and variant-priced bundles (such as standard deployments vs. custom brand integrations). Managing these manually leads to common operational bottlenecks:

- **Spreadsheet Sprawl:** Subscriptions and renewal dates tracked manually across disconnected sheets.
- **Missed Renewals & Revenue Leakage:** Expiring contracts and recurring billing dates falling through the cracks.
- **Manual Invoicing Errors:** Hand-generated monthly invoices resulting in missed billing cycles or duplicate charges.
- **Payment Matching Friction:** Finance teams reconciling bank transfers and UPI payments manually against open invoices.
- **Delayed Financial Visibility:** Lack of immediate visibility into active subscription counts, normalized MRR, ARR, and overdue receivables.

**PayOrbit Subscription Management System** addresses these workflows with a unified, local-first web application built for reliability, zero cloud lock-in, and fast query performance.

---

## 2. Core Platform Architecture

### Key Functional Pillars

1. **Product Catalog & Variant Engine:**
   - Manage software products, services, and add-ons with Sales Price, Cost Price, and unit Margin tracking.
   - Dynamic variant pricing with automated surcharges (e.g., *Odoo Brand Integration adds ₹560.00*).

2. **Flexible Billing Plans:**
   - Supports multiple billing cadences: `Daily Pass`, `Starter Plan (Weekly)`, `Growth Plan (Monthly)`, and `Enterprise Plan (Yearly)`.
   - Configurable minimum seat/quantity rules and contract closure policies (`AUTO_CLOSE` vs. `CAN_RENEW_PAUSE`).

3. **Sales Quotation Pipeline:**
   - Reusable Quotation Templates pre-populated with product lines and standard terms.
   - Structured contract state machine: `Draft` ➔ `Quotation` ➔ `Confirmed` ➔ `Active` ➔ `Closed`.

4. **Automated "Billing Day" Engine (Idempotent):**
   - One-click batch invoice generation for all subscriptions due for renewal.
   - Database-level unique index `(subscription_id, billing_period)` strictly prevents duplicate billing.
   - Automatic tax calculation based on admin-configured GST / Tax rules.

5. **Smart Discount Engine:**
   - Admin-controlled discount rules supporting percentage or fixed-amount reductions.
   - Conditional triggers for minimum purchase amount, minimum seat count, validity windows, and usage caps.
   - Automatically evaluated and applied during recurring invoice generation.

6. **Payment Reconciliation & Overdue Tracking:**
   - Multi-channel payment recording (`UPI`, `BANK_TRANSFER`, `CREDIT_CARD`, `CASH`, `CHEQUE`).
   - Automatic invoice status transitions (`Draft` ➔ `Confirmed` ➔ `Paid`).
   - Overdue receivables filter and payment tracking to prevent revenue leakage.

7. **Role-Based Access Control (RBAC):**
   - **Admin:** Full platform configuration, staff management, catalog/pricing, tax & discount rules, and executive analytics.
   - **Internal Staff:** Day-to-day sales operations, quotations, billing runs, invoice management, and payment recording.
   - **Customer Portal:** Isolated self-service portal where customers manage only their own subscriptions and invoices.
   - Strong password enforcement (`>8 characters, uppercase, lowercase, special character`).

8. **Executive Finance Cockpit:**
   - Real-time KPIs: Active Subscriptions, Normalized MRR, ARR, Total Revenue Collected, and Overdue Receivables.
   - Indexed SQL aggregations delivering instant financial reporting.

---

## 3. Technology Stack

- **Backend:** Python (Flask 3.1+)
- **Database:** SQLite3 (ACID-compliant, zero external dependencies, foreign keys enforced)
- **Frontend:** Responsive UI (Tailwind CSS) + Vanilla JavaScript + Chart.js
- **Security:** Password hashing (`werkzeug.security`), parameterized SQL queries, role-based route decorators
- **Export & Print:** Print-optimized stylesheets for browser-native PDF invoice generation and CSV exports

---

## 4. Local Installation & Setup Guide

### Prerequisites
- Python 3.10+ installed (`python --version` or `py --version`)

### Step 1: Clone & Navigate to Repository
```bash
git clone https://github.com/aadi-in/Subscription-management-system.git
cd Subscription-management-system
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Run the Application
```bash
python app.py
```
*On first startup, `database.py` automatically creates `payorbit.db`, initializes the schema, and seeds sample products, plans, customers, subscriptions, and invoices.*

### Step 4: Access in Browser
- **Local Machine:** [http://127.0.0.1:5000](http://127.0.0.1:5000)
- **LAN / Mobile Device (Same Wi-Fi):** `http://<YOUR_LOCAL_IP>:5000`

### Optional: Live Event Simulator
Run `python live_simulator.py` alongside the dashboard to stream simulated quotations, billing cycles, and UPI settlements into SQLite in real time.

---

## 5. Advanced Capabilities & Fintech Integrations

Beyond core subscription lifecycle management, the platform includes several production-oriented features:

1. **Dynamic UPI QR Code & Instant Payment:** Generates scannable NPCI-standard UPI QR codes on customer invoices with real-time payment reconciliation.
2. **Automated Overdue Chaser (Dunning System):** Escalation workflow dispatching formatted WhatsApp & Email payment reminders while tracking reminder counts.
3. **Executive SaaS Metrics (ARR, Churn %, Collection Efficiency):** Automatically computes Annual Run-Rate (`MRR × 12`), Collection Efficiency %, and variant surcharge contribution.
4. **Customer Self-Service Upgrades & Add-Ons:** Customers can upgrade billing cadences (e.g., Monthly ➔ Yearly) or toggle add-on variants directly from their portal.
5. **1-Click CSV Financial Exports:** Export accounting-ready invoice and subscription datasets compatible with Tally, Zoho Books, and Odoo Accounting.
6. **Interactive Financial Charts (Chart.js):** Live MRR trend line charts and Paid vs. Overdue cashflow visualizations.
7. **Subscription Pause & Retention Flow:** Customers can pause eligible contracts or receive a dynamic retention offer (`RETENTION20`) before cancelling.
8. **Smart Discount Auto-Suggester:** Real-time quotation assistant notifying staff when orders qualify for bulk-seat (`BULKSEATS20`) or minimum-spend (`ODOOSPECIAL`) discounts.
9. **Enterprise Audit Trail:** Tamper-evident activity log recording quotation approvals, billing runs, plan changes, and payment settlements.
10. **1-Click WhatsApp & Email Dispatcher:** Generates pre-formatted payment reminder messages and direct WhatsApp links from any invoice detail page.
11. **Spotlight Global Search (`Ctrl + K`):** Keyboard-driven instant search across invoices, subscriptions, customers, and catalog products.

---

## 6. Built-in Sample Accounts

The database comes pre-seeded with three role-specific accounts for testing all workflows:

| Role | Email | Password | Capabilities |
| :--- | :--- | :--- | :--- |
| **👑 Admin Director** | `admin@payorbit.com` | `Admin@PayOrbit1` | Full system access, staff accounts, pricing, discount rules, analytics |
| **💼 Internal Staff** | `sarah.staff@payorbit.com` | `Staff@PayOrbit1` | Sales quotations, billing runs, invoice dispatch, payment logging |
| **🏪 Customer** | `billing@apexretail.in` | `Customer@PayOrbit1` | Self-service portal for viewing contracts, invoices, upgrades, and UPI payments |

*The Sign In page also provides quick-switch buttons for rapid local testing across roles.*

---

## 7. Quick Feature Walkthrough

1. **Admin Overview:** Sign in as Admin to review the **Executive Finance Cockpit** (MRR, ARR, Chart.js cashflow charts, and live Audit Trail).
2. **Product Variants:** Navigate to **Catalog & Rules ➔ Products & Variants** to inspect *PayOrbit Business ERP* and its *Odoo Brand Integration* (+₹560.00 surcharge).
3. **Sales Pipeline:** Open **Subscriptions** and inspect `SUB-2026-0003` to see the lifecycle progression (`Draft` ➔ `Quotation` ➔ `Confirmed` ➔ `Active`).
4. **Batch Billing:** Visit **Billing Day** and click **"Run Batch Billing Now"** to generate tax-compliant GST invoices with duplicate-cycle protection.
5. **Invoice & Print:** Open any invoice to review automated tax/discount lines, WhatsApp dispatch links, and PDF print formatting.
6. **Payment Reconciliation:** Record a Bank Transfer or UPI payment to watch invoice balances settle immediately to `Paid`.
7. **Customer Self-Service:** Sign in as `billing@apexretail.in` to explore isolated customer contracts, dynamic UPI QR payments, plan upgrades, and pause/retention flows.

---

## 8. Running Automated Tests

```bash
python -m unittest test_app.py
```
Covers password validation, RBAC isolation, product variant surcharges, batch billing idempotency, UPI settlement, and analytics queries.
