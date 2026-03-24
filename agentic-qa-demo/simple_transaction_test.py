#!/usr/bin/env python3
"""
Simplified Transaction Test Automation
Direct approach using Playwright with proven selectors
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright

async def run_transaction_tests():
    """Run transaction tests and collect data"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        test_data = []
        
        try:
            # Step 1: Login
            print("Step 1: Logging in...")
            await page.goto("https://uat-new-thirdpartyadmin.okdollar.org/")
            await page.fill('input[placeholder="Enter username"]', 'superadmin')
            await page.fill('input[placeholder="Enter password"]', 'ok123456')
            await page.click('button:has-text("Log In")')
            await page.wait_for_url("**/Dashboard/**")
            print("✓ Logged in successfully")
            
            # Step 2: Navigate to Transactions
            print("\nStep 2: Navigating to Transactions...")
            await page.click('#vertical-menu-btn')
            await page.wait_for_timeout(300)
            await page.click('a:has-text("Transactions")')
            await page.wait_for_url("**/TransReport/**")
            print("✓ Navigated to Transactions")
            
            # Step 3: Select DTH Group
            print("\nStep 3: Selecting DTH group...")
            await page.get_by_role('combobox', name='Select Group').click()
            await page.wait_for_timeout(300)
            await page.get_by_role('option', name='DTH').click()
            await page.wait_for_timeout(800)
            print("✓ Selected DTH group")
            
            # Step 4-6: Iterate vendors and merchants
            vendors_to_test = [
                '2C2P Variya',
                'Canal Plus OTT Registration',
                'Canal Plus Renewal Transaction',
                'Dish Home',
                'International DTH',
                'Other DTH Provider',
                'SkyNet'
            ]
            
            for vendor_name in vendors_to_test:
                print(f"\n{'='*60}")
                print(f"Testing Vendor: {vendor_name}")
                print(f"{'='*60}")
                
                max_retries = 2
                for attempt in range(max_retries):
                    try:
                        # Click vendor dropdown
                        vendor_combobox = page.get_by_role('combobox', name='Select Vendor')
                        await vendor_combobox.click()
                        await page.wait_for_timeout(500)
                        
                        # Select vendor
                        await page.get_by_role('option', name=vendor_name).click()
                        await page.wait_for_timeout(1500)
                        
                        # Get merchant select element
                        merchant_select = page.locator('select[title="Select Merchant"]').first
                        merchant_options = await merchant_select.locator('option').all()
                        
                        merchant_names = []
                        for opt in merchant_options:
                            text = await opt.text_content()
                            value = await opt.get_attribute('value')
                            if text and text.strip() and text.strip() != 'Select Merchant':
                                merchant_names.append({'name': text.strip(), 'value': value})
                        
                        if not merchant_names:
                            print(f"  ⚠ No merchants found for {vendor_name}")
                            break
                        
                        print(f"  Found {len(merchant_names)} merchant(s)")
                        
                        # Test each merchant
                        for merchant in merchant_names:
                            merchant_name = merchant['name']
                            merchant_value = merchant['value']
                            
                            print(f"    Testing merchant: {merchant_name}...")
                            
                            try:
                                # Select merchant
                                await merchant_select.select_option(value=merchant_value)
                                await page.wait_for_timeout(800)
                                
                                # Click Search
                                await page.get_by_role('button', name='Search').click()
                                await page.wait_for_timeout(3000)
                                
                                # Collect transaction data
                                rows = await page.locator('table tbody tr').all()
                                transactions = []
                                
                                for row in rows:
                                    cells = await row.locator('td').all_text_contents()
                                    if len(cells) >= 12:
                                        tx = {
                                            'sr': cells[0].strip(),
                                            'ok_account': cells[1].strip(),
                                            'cust_trans_id': cells[2].strip(),
                                            'vendor_id': cells[3].strip(),
                                            'biller':  cells[4].strip(),
                                            'partner_amt': cells[5].strip(),
                                            'trans_amt': cells[6].strip(),
                                            'partner_bal': cells[7].strip(),
                                            'status': cells[10].strip(),
                                            'created': cells[11].strip(),
                                        }
                                        transactions.append(tx)
                                
                                test_data.append({
                                    'group': 'DTH',
                                    'vendor': vendor_name,
                                    'merchant': merchant_name,
                                    'transaction_count': len(transactions),
                                    'transactions': transactions
                                })
                                
                                print(f"      ✓ Found {len(transactions)} transaction(s)")
                                
                            except Exception as e:
                                print(f"      ✗ Error: {str(e)[:80]}")
                                continue
                        
                        break  # Successfully processed this vendor
                        
                    except Exception as e:
                        print(f"  ✗ Attempt {attempt+1} failed: {str(e)[:80]}")
                        if attempt < max_retries - 1:
                            print(f"  Reloading page and retrying...")
                            await page.reload()
                            await page.wait_for_timeout(2000)
                            # Re-select group
                            await page.get_by_role('combobox', name='Select Group').click()
                            await page.wait_for_timeout(300)
                            await page.get_by_role('option', name='DTH').click()
                            await page.wait_for_timeout(800)
                        else:
                            print(f"  Skipping vendor {vendor_name}")
                            break
            generate_report(test_data)
            
        finally:
            await browser.close()


def generate_report(test_data):
    """Generate HTML report from test data"""
    
    # Group by vendor
    vendor_data = {}
    for item in test_data:
        vendor = item['vendor']
        if vendor not in vendor_data:
            vendor_data[vendor] = []
        vendor_data[vendor].append(item)
    
    total_txns = sum(item['transaction_count'] for item in test_data)
    
    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Transaction Test Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1400px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; }}
        .header {{ text-align: center; border-bottom: 2px solid #0066cc; padding-bottom: 20px; margin-bottom: 30px; }}
        .header h1 {{ color: #0066cc; margin: 0; }}
        .timestamp {{ color: #666; font-size: 12px; }}
        .summary {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin-bottom: 30px; }}
        .summary-box {{ background: #f9f9f9; padding: 15px; border-left: 4px solid #0066cc; border-radius: 4px; }}
        .summary-label {{ font-size: 12px; color: #666; text-transform: uppercase; }}
        .summary-value {{ font-size: 24px; font-weight: bold; color: #0066cc; }}
        .vendor-section {{ margin-bottom: 30px; border: 1px solid #ddd; border-radius: 4px; overflow: hidden; }}
        .vendor-header {{ background: #0066cc; color: white; padding: 12px; font-weight: bold; }}
        .merchant-block {{ border-bottom: 1px solid #eee; padding: 15px; }}
        .merchant-title {{ background: #e6f0ff; padding: 10px; border-left: 3px solid #0066cc; margin-bottom: 10px; font-weight: 600; }}
        table {{ width: 100%; border-collapse: collapse; font-size: 12px; margin-top: 10px; }}
        th {{ background: #f0f0f0; padding: 8px; text-align: left; border: 1px solid #ddd; font-weight: 600; }}
        td {{ padding: 8px; border: 1px solid #eee; }}
        tbody tr:nth-child(even) {{ background: #f9f9f9; }}
        .no-data {{ color: #999; font-style: italic; padding: 20px; text-align: center; }}
        .status {{ display: inline-block; padding: 3px 8px; border-radius: 3px; font-weight: 600; font-size: 11px; }}
        .status-success {{ background: #d4edda; color: #155724; }}
        .status-viewed {{ background: #cfe2ff; color: #084298; }}
        .status-other {{ background: #fff3cd; color: #856404; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Transaction Search Test Report</h1>
            <p class="timestamp">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="summary">
            <div class="summary-box">
                <div class="summary-label">Test Group</div>
                <div class="summary-value">DTH</div>
            </div>
            <div class="summary-box">
                <div class="summary-label">Vendor-Merchant Tests</div>
                <div class="summary-value">{len(test_data)}</div>
            </div>
            <div class="summary-box">
                <div class="summary-label">Total Transactions</div>
                <div class="summary-value">{total_txns}</div>
            </div>
        </div>
"""
    
    # Add vendor sections
    for vendor, items in vendor_data.items():
        html += f"""
        <div class="vendor-section">
            <div class="vendor-header">
                🏢 Vendor: {vendor} ({len(items)} merchant tests)
            </div>
"""
        
        for item in items:
            merchant = item['merchant']
            txns = item['transactions']
            
            html += f"""
            <div class="merchant-block">
                <div class="merchant-title">
                    Merchant: {merchant} – {len(txns)} transaction(s)
                </div>
"""
            
            if txns:
                html += """
                <table>
                    <thead>
                        <tr>
                            <th>Sr.</th>
                            <th>OK Account</th>
                            <th>Cust Trans ID</th>
                            <th>Vendor ID</th>
                            <th>Biller</th>
                            <th>Partner Amt</th>
                            <th>Trans Amt</th>
                            <th>Partner Bal</th>
                            <th>Status</th>
                            <th>Created Date</th>
                        </tr>
                    </thead>
                    <tbody>
"""
                for tx in txns:
                    status = tx['status']
                    status_class = 'status-success' if 'success' in status.lower() else \
                                  'status-viewed' if 'viewed' in status.lower() else 'status-other'
                    
                    html += f"""
                        <tr>
                            <td>{tx['sr']}</td>
                            <td>{tx['ok_account']}</td>
                            <td>{tx['cust_trans_id']}</td>
                            <td>{tx['vendor_id']}</td>
                            <td>{tx['biller']}</td>
                            <td>{tx['partner_amt']}</td>
                            <td>{tx['trans_amt']}</td>
                            <td>{tx['partner_bal']}</td>
                            <td><span class="status {status_class}">{status}</span></td>
                            <td>{tx['created']}</td>
                        </tr>
"""
                
                html += """
                    </tbody>
                </table>
"""
            else:
                html += '<div class="no-data">No transactions found</div>'
            
            html += """
            </div>
"""
        
        html += """
        </div>
"""
    
    html += f"""
        <div style="margin-top: 40px; padding-top: 20px; border-top: 1px solid #ddd; text-align: center; color: #999; font-size: 12px;">
            <p>Test Summary: {len(test_data)} vendor-merchant combinations | {total_txns} total transactions</p>
            <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
    </div>
</body>
</html>
"""
    
    output_path = Path("transaction_test_report.html")
    output_path.write_text(html, encoding='utf-8')
    print(f"\n✓ Report saved: {output_path.absolute()}")


if __name__ == "__main__":
    asyncio.run(run_transaction_tests())
