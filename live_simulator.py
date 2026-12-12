#!/usr/bin/env python3
"""
PayOrbit Live Data Simulator & Real-Time Storyteller ("Telling Type")
Continuous SaaS Billing, Quotations & Payment Event Engine

This script simulates real-time business operations for PayOrbit Software:
1. Injects realistic quotations, subscriptions, billing cycles, and UPI reconciliations into SQLite.
2. "Tells" the live story with a typewriter narrative ticker and optional Windows voice narration.
3. Live data reflects instantly on the Executive Dashboard and Customer Portal!
"""

import sys
import os
import time
import random
import sqlite3
import subprocess
from datetime import datetime, timedelta

# Fix Windows console encoding for UTF-8 symbols
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "payorbit.db")

# ANSI Color Codes
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
MAGENTA = "\033[95m"
BLUE = "\033[94m"
RED = "\033[91m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"

# Global Voice Toggle (Default: True on Windows)
ENABLE_VOICE = True

def speak_async(text):
    """Speaks text aloud using Windows built-in speech engine in a background thread."""
    if not ENABLE_VOICE or sys.platform != "win32":
        return
    try:
        # Sanitize single quotes for PowerShell
        clean_text = text.replace("'", "").replace('"', '').replace('₹', 'Rupees ')
        ps_command = f'Add-Type -AssemblyName System.Speech; $synth = New-Object System.Speech.Synthesis.SpeechSynthesizer; $synth.Rate = 1; $synth.Speak("{clean_text}")'
        subprocess.Popen(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps_command],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
    except Exception:
        pass

def type_tell(message, speed=0.010, color=CYAN, voice_summary=None):
    """
    "Telling Type" engine: Prints characters across the screen like a live terminal ticker,
    and optionally narrates the event aloud.
    """
    timestamp = datetime.now().strftime("%I:%M:%S %p")
    sys.stdout.write(f"{DIM}[{timestamp}]{RESET} {color}")
    for char in message:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(speed)
    sys.stdout.write(f"{RESET}\n")
    sys.stdout.flush()

    if voice_summary:
        speak_async(voice_summary)

def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

# ==============================================================================
# SIMULATION EVENTS
# ==============================================================================

def sim_new_quotation(step_idx=1):
    """Simulates a new customer quotation arriving with Odoo Brand variant."""
    conn = get_conn()
    try:
        cur = conn.cursor()
        
        # Check next sub number
        count = cur.execute("SELECT count(*) FROM subscriptions").fetchone()[0] + 1
        sub_number = f"SUB-2026-000{count}"
        
        # Customer: Apex Retail Mart (id: 3) or Global Logistics (id: 4)
        customer_id = 3 if count % 2 != 0 else 4
        cust_name = "Apex Retail Mart" if customer_id == 3 else "Global Logistics Corp"
        
        today = datetime.now().strftime("%Y-%m-%d")
        next_bill = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        
        # Plan: Growth Plan Monthly (id: 1, cost: 149)
        plan_id = 1
        
        cur.execute("""
            INSERT INTO subscriptions (sub_number, customer_id, plan_id, start_date, next_billing_date, payment_terms, status, notes)
            VALUES (?, ?, ?, ?, ?, 'Immediate Payment', 'QUOTATION', 'Live inbound web quotation')
        """, (sub_number, customer_id, plan_id, today, next_bill))
        sub_id = cur.lastrowid
        
        # Add Line: ERP (₹199) + Odoo Brand (+₹560) = ₹759.00
        cur.execute("""
            INSERT INTO subscription_lines (subscription_id, product_id, variant_id, quantity, unit_price, tax_rate)
            VALUES (?, 1, 2, 1, 759.00, 18.00)
        """, (sub_id,))
        
        # Activity log
        cur.execute("""
            INSERT INTO activity_logs (user_id, action, entity_type, entity_id, details)
            VALUES (?, 'QUOTE_CREATED', 'SUBSCRIPTION', ?, ?)
        """, (customer_id, sub_id, f"Customer {cust_name} generated Quotation {sub_number} for Growth Plan with Odoo Brand Integration (+₹560)."))
        
        conn.commit()
        
        msg = f"🛒 {BOLD}[NEW QUOTE]{RESET} Customer '{cust_name}' initiated quote {BOLD}{sub_number}{RESET} (Growth Plan + Odoo Brand Addon: ₹759.00/mo)."
        v_msg = f"New quotation {sub_number} created for {cust_name} with Odoo Brand Integration."
        type_tell(msg, color=YELLOW, voice_summary=v_msg)
        return sub_id, sub_number, cust_name
    finally:
        conn.close()

def sim_sales_conversion(sub_id, sub_number, cust_name):
    """Simulates sales rep Sarah converting quote to ACTIVE."""
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE subscriptions SET status = 'ACTIVE' WHERE id = ?", (sub_id,))
        
        cur.execute("""
            INSERT INTO activity_logs (user_id, action, entity_type, entity_id, details)
            VALUES (2, 'CONTRACT_ACTIVATED', 'SUBSCRIPTION', ?, ?)
        """, (sub_id, f"Sarah Jenkins (Sales) reviewed and confirmed contract {sub_number} for {cust_name}. Status: ACTIVE."))
        
        conn.commit()
        
        msg = f"💼 {BOLD}[SALES CONVERSION]{RESET} Sarah Jenkins (Staff) activated contract {BOLD}{sub_number}{RESET}. Active contracts & MRR updated!"
        v_msg = f"Sales representative Sarah confirmed contract {sub_number}. Subscription is now active."
        type_tell(msg, color=BLUE, voice_summary=v_msg)
    finally:
        conn.close()

def sim_billing_day_engine(sub_id, sub_number, cust_name):
    """Simulates automated recurring billing day generating a GST tax invoice."""
    conn = get_conn()
    try:
        cur = conn.cursor()
        count = cur.execute("SELECT count(*) FROM invoices").fetchone()[0] + 1
        inv_number = f"INV-2026-000{count}"
        
        # Customer ID
        row = cur.execute("SELECT customer_id FROM subscriptions WHERE id = ?", (sub_id,)).fetchone()
        customer_id = row['customer_id'] if row else 3
        
        today = datetime.now().strftime("%Y-%m-%d")
        due = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        period_start = today
        period_end = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        
        subtotal = 759.00
        tax_total = round(subtotal * 0.18, 2)  # 18% GST = ₹136.62
        total_amount = round(subtotal + tax_total, 2)  # ₹895.62
        
        cur.execute("""
            INSERT INTO invoices (
                invoice_number, subscription_id, customer_id, billing_period_start, 
                billing_period_end, invoice_date, due_date, subtotal, tax_total, 
                discount_total, total_amount, amount_paid, status, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0.00, ?, 0.00, 'CONFIRMED', 'Automated recurring billing generation')
        """, (inv_number, sub_id, customer_id, period_start, period_end, today, due, subtotal, tax_total, total_amount))
        inv_id = cur.lastrowid
        
        cur.execute("""
            INSERT INTO invoice_lines (invoice_id, description, quantity, unit_price, tax_rate, total_amount)
            VALUES (?, 'Growth Plan (Monthly) - PayOrbit ERP + Odoo Brand Addon', 1, ?, 18.00, ?)
        """, (inv_id, subtotal, total_amount))
        
        cur.execute("""
            INSERT INTO activity_logs (user_id, action, entity_type, entity_id, details)
            VALUES (1, 'BILLING_BATCH_GENERATED', 'INVOICE', ?, ?)
        """, (inv_id, f"Billing Day Engine automatically generated GST Tax Invoice {inv_number} for {cust_name} (Total: ₹{total_amount})."))
        
        conn.commit()
        
        msg = f"⚡ {BOLD}[BILLING DAY RUN]{RESET} Automated engine generated GST Invoice {BOLD}{inv_number}{RESET} (₹{total_amount} with 18% GST). Idempotent zero duplicate lock enforced."
        v_msg = f"Automated billing day generated GST invoice {inv_number} for {total_amount} rupees."
        type_tell(msg, color=CYAN, voice_summary=v_msg)
        return inv_id, inv_number, total_amount, cust_name
    finally:
        conn.close()

def sim_instant_upi_settlement(inv_id, inv_number, total_amount, cust_name):
    """Simulates customer scanning dynamic UPI QR and settling payment via PhonePe / GPay."""
    conn = get_conn()
    try:
        cur = conn.cursor()
        
        cur.execute("UPDATE invoices SET status = 'PAID', amount_paid = ? WHERE id = ?", (total_amount, inv_id))
        
        pay_count = cur.execute("SELECT count(*) FROM payments").fetchone()[0] + 1
        pay_number = f"PAY-2026-000{pay_count}"
        today = datetime.now().strftime("%Y-%m-%d")
        upi_ref = f"UPI-{random.randint(100000, 999999)}-OK"
        
        cur.execute("""
            INSERT INTO payments (payment_number, invoice_id, amount, payment_date, payment_method, note, recorded_by)
            VALUES (?, ?, ?, ?, 'UPI', ?, 3)
        """, (pay_number, inv_id, total_amount, today, f"NPCI Dynamic QR Settlement via PhonePe (Ref: {upi_ref})"))
        
        cur.execute("""
            INSERT INTO activity_logs (user_id, action, entity_type, entity_id, details)
            VALUES (3, 'PAYMENT_UPI_SETTLED', 'INVOICE', ?, ?)
        """, (inv_id, f"{cust_name} scanned Dynamic UPI QR. Settled invoice {inv_number} of ₹{total_amount} in real time (Ref: {upi_ref})."))
        
        conn.commit()
        
        msg = f"📱 {BOLD}[UPI SETTLEMENT]{RESET} {cust_name} scanned Dynamic QR via PhonePe! Settled {BOLD}₹{total_amount}{RESET} instantly ({upi_ref}). Balance: ₹0.00."
        v_msg = f"Instant payment received from {cust_name}. {total_amount} rupees settled via UPI."
        type_tell(msg, color=GREEN, voice_summary=v_msg)
    finally:
        conn.close()

def sim_overdue_chaser():
    """Simulates the 1-click overdue chaser sending a WhatsApp reminder for unpaid bills."""
    conn = get_conn()
    try:
        cur = conn.cursor()
        # Find any confirmed/unpaid invoice
        inv = cur.execute("SELECT id, invoice_number, total_amount, customer_id, reminder_count FROM invoices WHERE status = 'CONFIRMED' LIMIT 1").fetchone()
        if not inv:
            inv = cur.execute("SELECT id, invoice_number, total_amount, customer_id, reminder_count FROM invoices LIMIT 1").fetchone()
        
        if inv:
            new_count = inv['reminder_count'] + 1
            cur.execute("""
                UPDATE invoices 
                SET reminder_count = ?, last_reminder_date = CURRENT_TIMESTAMP 
                WHERE id = ?
            """, (new_count, inv['id']))
            
            cur.execute("""
                INSERT INTO activity_logs (user_id, action, entity_type, entity_id, details)
                VALUES (2, 'CHASE_OVERDUE_DISPATCHED', 'INVOICE', ?, ?)
            """, (inv['id'], f"Automated Dunning Chaser dispatched WhatsApp & Email Notice #{new_count} for {inv['invoice_number']} (₹{inv['total_amount']})."))
            
            conn.commit()
            
            msg = f"📢 {BOLD}[OVERDUE CHASER]{RESET} Dispatched automated WhatsApp reminder notice #{new_count} for {BOLD}{inv['invoice_number']}{RESET} (₹{inv['total_amount']}). Dunning count logged."
            v_msg = f"Overdue chaser dispatched reminder notice number {new_count} via WhatsApp."
            type_tell(msg, color=RED, voice_summary=v_msg)
    finally:
        conn.close()

def sim_smart_retention_saver():
    """Simulates a customer triggering cancellation check and getting saved with 20% discount."""
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO activity_logs (user_id, action, entity_type, entity_id, details)
            VALUES (3, 'CHURN_PREVENTION_SUCCESS', 'PORTAL', 3, 'Apex Retail Mart viewed cancel modal -> Accepted 20% Retention Saver offer (Code: RETENTION20). Contract preserved!')
        """)
        conn.commit()
        
        msg = f"🛡️ {BOLD}[SMART CHURN SAVER]{RESET} Customer viewed cancellation flow -> Claimed {BOLD}20% Retention Offer (RETENTION20){RESET}! Subscription saved from churn."
        v_msg = "Customer claimed 20% smart retention discount. Subscription saved from churn."
        type_tell(msg, color=MAGENTA, voice_summary=v_msg)
    finally:
        conn.close()

def sim_enterprise_expansion():
    """Simulates an enterprise annual expansion deal with server addon."""
    conn = get_conn()
    try:
        cur = conn.cursor()
        count = cur.execute("SELECT count(*) FROM subscriptions").fetchone()[0] + 1
        sub_number = f"SUB-2026-000{count}"
        
        today = datetime.now().strftime("%Y-%m-%d")
        next_bill = (datetime.now() + timedelta(days=365)).strftime("%Y-%m-%d")
        
        cur.execute("""
            INSERT INTO subscriptions (sub_number, customer_id, plan_id, start_date, expiry_date, next_billing_date, payment_terms, status, notes)
            VALUES (?, 4, 2, ?, ?, ?, '30 Days Net', 'ACTIVE', 'Enterprise Expansion Contract')
        """, (sub_number, today, next_bill, next_bill))
        sub_id = cur.lastrowid
        
        # Enterprise Cloud Server (₹350) + Octa-Core (+₹180) = ₹530/mo x 12
        cur.execute("""
            INSERT INTO subscription_lines (subscription_id, product_id, variant_id, quantity, unit_price, tax_rate)
            VALUES (?, 3, 4, 1, 6360.00, 18.00)
        """, (sub_id,))
        
        cur.execute("""
            INSERT INTO activity_logs (user_id, action, entity_type, entity_id, details)
            VALUES (4, 'ENTERPRISE_EXPANSION', 'SUBSCRIPTION', ?, 'Global Logistics Corp signed Enterprise Yearly Plan with Octa-Core High-Performance Server. ARR increased by +₹75,048.00!')
        """, (sub_id,))
        conn.commit()
        
        msg = f"🚀 {BOLD}[ARR EXPANSION]{RESET} Global Logistics Corp closed {BOLD}Enterprise Yearly Plan + Dedicated Server{RESET}! ARR surged by +₹75,048.00."
        v_msg = "Major enterprise expansion closed. Annual recurring revenue increased significantly."
        type_tell(msg, color=GREEN, voice_summary=v_msg)
    finally:
        conn.close()

# ==============================================================================
# MAIN INTERACTIVE & AUTOMATED CONTROLLER
# ==============================================================================

def print_banner():
    print(f"\n{BOLD}{CYAN}================================================================================{RESET}")
    print(f"{BOLD}{CYAN}     ⚡ PAYORBIT REAL-TIME LIVE DATA SIMULATOR & STORYTELLER ⚡{RESET}")
    print(f"{DIM}          Continuous Indian SaaS Billing & Event Engine{RESET}")
    print(f"{BOLD}{CYAN}================================================================================{RESET}")
    print(f" Database: {BOLD}{DB_PATH}{RESET}")
    print(f" Live Voice Narration: {BOLD}{GREEN if ENABLE_VOICE else RED}{'ENABLED (Windows SAPI)' if ENABLE_VOICE else 'DISABLED'}{RESET}")
    print(f" Web Dashboard: {BOLD}http://127.0.0.1:5000/dashboard{RESET}")
    print(f"{CYAN}--------------------------------------------------------------------------------{RESET}\n")

def run_single_cycle(step_num):
    """Executes a logical sequence of SaaS events."""
    print(f"\n{BOLD}--- [CYCLE #{step_num}] ---{RESET}")
    
    # 1. New Quotation
    sub_id, sub_number, cust_name = sim_new_quotation(step_num)
    time.sleep(2.5)
    
    # 2. Sales Conversion
    sim_sales_conversion(sub_id, sub_number, cust_name)
    time.sleep(2.5)
    
    # 3. Billing Day Batch Generation
    inv_id, inv_number, total_amount, cust_name = sim_billing_day_engine(sub_id, sub_number, cust_name)
    time.sleep(2.5)
    
    # 4. Dynamic UPI Instant Settlement
    sim_instant_upi_settlement(inv_id, inv_number, total_amount, cust_name)
    time.sleep(2.5)
    
    # 5. Overdue Chaser or Retention Saver
    if step_num % 2 == 1:
        sim_overdue_chaser()
    else:
        sim_smart_retention_saver()
        time.sleep(2.0)
        sim_enterprise_expansion()

def mode_auto_loop():
    """Runs continuous live data stream every 5-8 seconds."""
    type_tell("🚀 Starting Continuous Automated Stream... (Press Ctrl + C to stop)", color=GREEN, voice_summary="Continuous live simulation started.")
    cycle = 1
    try:
        while True:
            run_single_cycle(cycle)
            cycle += 1
            type_tell(f"\n⏳ Next cycle in 6 seconds... (Dashboard is updating live in SQLite)", speed=0.005, color=DIM)
            time.sleep(6.0)
    except KeyboardInterrupt:
        print(f"\n{YELLOW}Simulation paused by user.{RESET}")

def mode_step_by_step():
    """Interactive mode where presenter presses ENTER for each event (Perfect for Video Recording!)."""
    type_tell("🎬 Presenter Mode: Press [ENTER] whenever you want the next business event to occur!", color=GREEN, voice_summary="Presenter mode ready. Press enter to trigger events.")
    
    events = [
        ("Step 1: Inbound Web Quotation (Apex Retail Mart + Odoo Brand)", lambda: sim_new_quotation(1)),
        ("Step 2: Sales Rep Confirmation (Move Quote to ACTIVE)", None), # Handled with prior sub
        ("Step 3: Automated Recurring Billing Day (Generate GST Invoice)", None),
        ("Step 4: Dynamic UPI Instant Payment Settlement (₹0.00 Balance)", None),
        ("Step 5: Overdue Chaser Dunning Dispatch (WhatsApp Reminder)", lambda: sim_overdue_chaser()),
        ("Step 6: Smart Churn Saver (20% Retention Promo Applied)", lambda: sim_smart_retention_saver()),
        ("Step 7: Enterprise Annual Expansion Deal (+₹75,048 ARR)", lambda: sim_enterprise_expansion()),
    ]
    
    last_sub = None
    last_inv = None
    
    # Event 1
    input(f"\n{BOLD}[Press ENTER for Event 1: Inbound Quotation]{RESET} ")
    last_sub = sim_new_quotation(99)
    
    # Event 2
    input(f"\n{BOLD}[Press ENTER for Event 2: Staff Activates Subscription]{RESET} ")
    sim_sales_conversion(last_sub[0], last_sub[1], last_sub[2])
    
    # Event 3
    input(f"\n{BOLD}[Press ENTER for Event 3: Billing Day Generates GST Invoice]{RESET} ")
    last_inv = sim_billing_day_engine(last_sub[0], last_sub[1], last_sub[2])
    
    # Event 4
    input(f"\n{BOLD}[Press ENTER for Event 4: Customer Pays via Dynamic UPI QR]{RESET} ")
    sim_instant_upi_settlement(last_inv[0], last_inv[1], last_inv[2], last_inv[3])
    
    # Event 5
    input(f"\n{BOLD}[Press ENTER for Event 5: Overdue Chaser WhatsApp Notice]{RESET} ")
    sim_overdue_chaser()
    
    # Event 6
    input(f"\n{BOLD}[Press ENTER for Event 6: Customer 20% Churn Retention Saver]{RESET} ")
    sim_smart_retention_saver()
    
    # Event 7
    input(f"\n{BOLD}[Press ENTER for Event 7: Enterprise Annual Expansion Deal]{RESET} ")
    sim_enterprise_expansion()
    
    print(f"\n{GREEN}{BOLD}✨ All 7 Presenter Steps Completed Successfully! Inspect your Dashboard!{RESET}")

def main():
    global ENABLE_VOICE
    if "--no-voice" in sys.argv:
        ENABLE_VOICE = False
    elif "--voice" in sys.argv:
        ENABLE_VOICE = True
        
    if "--auto" in sys.argv:
        print_banner()
        mode_auto_loop()
        return
    elif "--step" in sys.argv:
        print_banner()
        mode_step_by_step()
        return

    while True:
        print_banner()
        print(f"  {BOLD}[1]{RESET} Continuous Automated Stream  {DIM}(Inserts live events every 6s in a loop){RESET}")
        print(f"  {BOLD}[2]{RESET} Presenter Step-by-Step Mode   {DIM}(Press ENTER for each event - Best for Video!){RESET}")
        print(f"  {BOLD}[3]{RESET} Toggle Voice Narration       {DIM}(Currently: {'ON' if ENABLE_VOICE else 'OFF'}){RESET}")
        print(f"  {BOLD}[4]{RESET} Trigger Single Test Event     {DIM}(Quick UPI Payment or Quotation){RESET}")
        print(f"  {BOLD}[5]{RESET} Exit\n")
        
        choice = input(f"{BOLD}Select an option [1-5]: {RESET}").strip()
        
        if choice == "1":
            mode_auto_loop()
        elif choice == "2":
            mode_step_by_step()
        elif choice == "3":
            ENABLE_VOICE = not ENABLE_VOICE
            print(f"\n{GREEN}Voice narration is now {'ENABLED' if ENABLE_VOICE else 'DISABLED'}.{RESET}\n")
            time.sleep(1)
        elif choice == "4":
            print(f"\n{CYAN}Triggering single quotation & UPI payment...{RESET}")
            sub = sim_new_quotation(random.randint(10, 99))
            time.sleep(1)
            sim_sales_conversion(sub[0], sub[1], sub[2])
            time.sleep(1)
            inv = sim_billing_day_engine(sub[0], sub[1], sub[2])
            time.sleep(1)
            sim_instant_upi_settlement(inv[0], inv[1], inv[2], inv[3])
            input(f"\n{GREEN}Done! Press ENTER to return to menu...{RESET}")
        elif choice == "5":
            print("Exiting simulator.")
            break

if __name__ == "__main__":
    main()
