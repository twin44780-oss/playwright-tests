#!/usr/bin/env python3
"""
Transaction Search Test Automation with HTML Report Generation
Automates transaction search testing across all vendor-merchant combinations
"""

import asyncio
import json
import re
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright, Page, Browser
from typing import List, Dict, Any

class TransactionTestAutomation:
    def __init__(self):
        self.base_url = "https://uat-new-thirdpartyadmin.okdollar.org/"
        self.username = "superadmin"
        self.password = "ok123456"
        self.test_results = []
        self.group_name = "DTH"
        
    async def login(self, page: Page) -> bool:
        """Login to the admin panel"""
        try:
            await page.goto(self.base_url)
            await page.fill('input[placeholder="Enter username"]', self.username)
            await page.fill('input[placeholder="Enter password"]', self.password)
            await page.click('button:has-text("Log In")')
            await page.wait_for_url("**/Dashboard/**", timeout=10000)
            print(f"✓ Login successful")
            return True
        except Exception as e:
            print(f"✗ Login failed: {e}")
            return False
    
    async def navigate_to_transactions(self, page: Page) -> bool:
        """Navigate to the Transactions page"""
        try:
            # Click menu button to open navigation
            await page.click('#vertical-menu-btn')
            await page.wait_for_timeout(500)
            
            # Click Transactions link
            await page.click('a:has-text("Transactions")')
            await page.wait_for_url("**/TransReport/**", timeout=10000)
            print(f"✓ Navigated to Transactions page")
            return True
        except Exception as e:
            print(f"✗ Navigation to Transactions failed: {e}")
            return False
    
    async def select_group(self, page: Page, group_name: str) -> bool:
        """Select the specified group"""
        try:
            # Use getByRole to find the combobox
            group_select = page.get_by_role('combobox', name='Select Group')
            await group_select.click()
            await page.wait_for_timeout(500)
            
            # Select the group option
            await page.get_by_role('option', name=group_name).click()
            await page.wait_for_timeout(800)
            print(f"✓ Selected Group: {group_name}")
            return True
        except Exception as e:
            print(f"✗ Failed to select group: {e}")
            return False
    
    async def get_vendors(self, page: Page) -> List[str]:
        """Get list of available vendors for the selected group"""
        try:
            vendor_select = page.get_by_role('combobox', name='Select Vendor')
            await vendor_select.click()
            await page.wait_for_timeout(500)
            
            # Get all vendor options
            vendor_options = await page.get_by_role('option').all_text_contents()
            vendors = [v.strip() for v in vendor_options if v.strip() and v.strip() != 'Select Vendor' and v.strip() != 'Select Group']
            print(f"✓ Found {len(vendors)} vendors: {vendors}")
            
            return vendors
        except Exception as e:
            print(f"✗ Failed to get vendors: {e}")
            return []
    
    async def get_merchants(self, page: Page) -> List[str]:
        """Get list of available merchants for the selected vendor"""
        try:
            # Wait for merchant dropdown to be populated
            await page.wait_for_timeout(500)
            
            merchant_listbox = page.locator('listbox')
            merchant_options = await merchant_listbox.locator('option').all_text_contents()
            merchants = [m.strip() for m in merchant_options if m.strip() and m.strip() != 'Select Merchant']
            
            return merchants
        except Exception as e:
            print(f"✗ Failed to get merchants: {e}")
            return []
    
    async def select_vendor(self, page: Page, vendor_name: str) -> bool:
        """Select a specific vendor"""
        try:
            vendor_select = page.get_by_role('combobox', name='Select Vendor')
            await vendor_select.click()
            await page.wait_for_timeout(500)
            
            await page.get_by_role('option', name=vendor_name).click()
            await page.wait_for_timeout(1000)  # Wait for merchants to load
            print(f"  → Selected Vendor: {vendor_name}")
            return True
        except Exception as e:
            print(f"  ✗ Failed to select vendor {vendor_name}: {e}")
            return False
    
    async def select_merchant(self, page: Page, merchant_name: str) -> bool:
        """Select a specific merchant"""
        try:
            # Use browser code to select merchant via the select element
            select_elements = await page.locator('select[title="Select Merchant"]').all()
            if select_elements:
                # Get the value for this merchant from the option
                option_value = await page.locator(f'option:has-text("{merchant_name}")').evaluate('el => el.value')
                await select_elements[0].select_option(value=option_value)
            await page.wait_for_timeout(500)
            print(f"    → Selected Merchant: {merchant_name}")
            return True
        except Exception as e:
            print(f"    ✗ Failed to select merchant {merchant_name}: {e}")
            return False
    
    async def search_and_collect_data(self, page: Page) -> List[Dict[str, Any]]:
        """Click search and collect transaction data"""
        try:
            # Click search button
            await page.get_by_role('button', name='Search').click()
            await page.wait_for_timeout(3000)  # Wait for results to load
            
            # Collect transaction data from the table
            rows = await page.locator('table tbody tr').all()
            transactions = []
            
            for row in rows:
                cells = await row.locator('td').all_text_contents()
                if len(cells) >= 11:
                    transaction = {
                        'sr_no': cells[0].strip() if len(cells) > 0 else '',
                        'ok_account_number': cells[1].strip() if len(cells) > 1 else '',
                        'customer_ok_transactionid': cells[2].strip() if len(cells) > 2 else '',
                        'vendor_id': cells[3].strip() if len(cells) > 3 else '',
                        'biller_account_number': cells[4].strip() if len(cells) > 4 else '',
                        'partner_amount': cells[5].strip() if len(cells) > 5 else '',
                        'transaction_amount': cells[6].strip() if len(cells) > 6 else '',
                        'partner_balance': cells[7].strip() if len(cells) > 7 else '',
                        'refund_ok_transactionid': cells[8].strip() if len(cells) > 8 else '',
                        'service_charges': cells[9].strip() if len(cells) > 9 else '',
                        'status': cells[10].strip() if len(cells) > 10 else '',
                        'created_date': cells[11].strip() if len(cells) > 11 else '',
                    }
                    transactions.append(transaction)
            
            print(f"    ✓ Collected {len(transactions)} transactions")
            return transactions
        except Exception as e:
            print(f"    ✗ Failed to collect transaction data: {e}")
            return []
    
    async def run_test_suite(self, page: Page):
        """Run the complete test suite for all vendor-merchant combinations"""
        # Select group
        if not await self.select_group(page, self.group_name):
            return
        
        # Get vendors
        vendors = await self.get_vendors(page)
        if not vendors:
            print("No vendors found!")
            return
        
        # Iterate through each vendor-merchant combination
        for vendor in vendors:
            print(f"\n  Processing Vendor: {vendor}")
            if not await self.select_vendor(page, vendor):
                continue
            
            try:
                # Wait for merchants to load
                await page.wait_for_timeout(800)
                
                # Get merchants for this vendor
                merchant_listbox = page.locator('listbox')
                merchant_options = await merchant_listbox.locator('option').all_text_contents()
                merchants = [m.strip() for m in merchant_options if m.strip() and m.strip() != 'Select Merchant']
                
                if not merchants:
                    print(f"    No merchants found for {vendor}")
                    continue
                
                print(f"    Found {len(merchants)} merchant(s)")
                
                for merchant in merchants:
                    if not await self.select_merchant(page, merchant):
                        continue
                    
                    transactions = await self.search_and_collect_data(page)
                    
                    self.test_results.append({
                        'group': self.group_name,
                        'vendor': vendor,
                        'merchant': merchant,
                        'transactions': transactions,
                        'transaction_count': len(transactions),
                        'timestamp': datetime.now().isoformat()
                    })
            except Exception as e:
                print(f"    Error processing {vendor}: {e}")
                continue
    
    def generate_html_report(self, output_file: str = "transaction_test_report.html"):
        """Generate HTML report from collected data"""
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Transaction Search Test Report</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .header {{
            text-align: center;
            border-bottom: 2px solid #0066cc;
            padding-bottom: 20px;
            margin-bottom: 20px;
        }}
        .header h1 {{
            color: #0066cc;
            margin: 0;
            font-size: 28px;
        }}
        .summary {{
            display: grid;
            grid-template-columns: auto auto auto;
            gap: 20px;
            margin-bottom: 30px;
            background-color: #f9f9f9;
            padding: 15px;
            border-radius: 4px;
        }}
        .summary-item {{
            border-left: 4px solid #0066cc;
            padding-left: 10px;
        }}
        .summary-label {{
            font-size: 12px;
            color: #666;
            text-transform: uppercase;
        }}
        .summary-value {{
            font-size: 20px;
            font-weight: bold;
            color: #0066cc;
        }}
        .vendor-section {{
            margin-bottom: 30px;
            border: 1px solid #ddd;
            border-radius: 4px;
            overflow: hidden;
        }}
        .vendor-header {{
            background-color: #0066cc;
            color: white;
            padding: 12px 15px;
            font-weight: bold;
            font-size: 14px;
        }}
        .merchant-section {{
            padding: 15px;
            border-bottom: 1px solid #eee;
        }}
        .merchant-title {{
            background-color: #e6f0ff;
            padding: 10px;
            border-left: 3px solid #0066cc;
            margin-bottom: 10px;
            font-weight: 600;
            font-size: 13px;
        }}
        .transaction-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 12px;
            margin-top: 10px;
        }}
        .transaction-table th {{
            background-color: #f0f0f0;
            padding: 8px;
            text-align: left;
            border: 1px solid #ddd;
            font-weight: 600;
            color: #333;
        }}
        .transaction-table td {{
            padding: 8px;
            border: 1px solid #eee;
            color: #666;
        }}
        .transaction-table tbody tr:nth-child(even) {{
            background-color: #f9f9f9;
        }}
        .transaction-table tbody tr:hover {{
            background-color: #f0f0f0;
        }}
        .status-paymentsuccess {{
            background-color: #d4edda;
            color: #155724;
            padding: 3px 6px;
            border-radius: 3px;
            font-weight: 600;
        }}
        .status-viewed {{
            background-color: #cfe2ff;
            color: #084298;
            padding: 3px 6px;
            border-radius: 3px;
            font-weight: 600;
        }}
        .status-pending {{
            background-color: #fff3cd;
            color: #856404;
            padding: 3px 6px;
            border-radius: 3px;
            font-weight: 600;
        }}
        .no-data {{
            padding: 20px;
            text-align: center;
            color: #999;
            font-style: italic;
        }}
        .footer {{
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            text-align: center;
            color: #999;
            font-size: 12px;
        }}
        .timestamp {{
            color: #666;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Transaction Search Test Report</h1>
            <p class="timestamp">Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="summary">
            <div class="summary-item">
                <div class="summary-label">Test Group</div>
                <div class="summary-value">{self.group_name}</div>
            </div>
            <div class="summary-item">
                <div class="summary-label">Total Combinations Tested</div>
                <div class="summary-value">{len(self.test_results)}</div>
            </div>
            <div class="summary-item">
                <div class="summary-label">Total Transactions Found</div>
                <div class="summary-value">{sum(r['transaction_count'] for r in self.test_results)}</div>
            </div>
        </div>
"""
        
        # Organize results by vendor
        vendors_data = {}
        for result in self.test_results:
            vendor = result['vendor']
            if vendor not in vendors_data:
                vendors_data[vendor] = []
            vendors_data[vendor].append(result)
        
        # Generate vendor sections
        for vendor, results in vendors_data.items():
            html_content += f"""
        <div class="vendor-section">
            <div class="vendor-header">
                📊 Vendor: {vendor} ({len(results)} merchant{'s' if len(results) != 1 else ''})
            </div>
"""
            
            for result in results:
                merchant = result['merchant']
                transactions = result['transactions']
                tx_count = len(transactions)
                
                html_content += f"""
            <div class="merchant-section">
                <div class="merchant-title">
                    Merchant: {merchant} - {tx_count} Transaction{'s' if tx_count != 1 else ''}
                </div>
"""
                
                if transactions:
                    html_content += """
                <table class="transaction-table">
                    <thead>
                        <tr>
                            <th>Sr. No.</th>
                            <th>OK Account Number</th>
                            <th>Customer Trans ID</th>
                            <th>Vendor ID</th>
                            <th>Biller Account</th>
                            <th>Partner Amount</th>
                            <th>Transaction Amount</th>
                            <th>Partner Balance</th>
                            <th>Status</th>
                            <th>Created Date</th>
                        </tr>
                    </thead>
                    <tbody>
"""
                    
                    for tx in transactions:
                        status = tx.get('status', '').strip()
                        status_class = 'status-paymentsuccess' if 'success' in status.lower() else \
                                      'status-viewed' if 'viewed' in status.lower() else 'status-pending'
                        
                        html_content += f"""
                        <tr>
                            <td>{tx.get('sr_no', '')}</td>
                            <td>{tx.get('ok_account_number', '')}</td>
                            <td>{tx.get('customer_ok_transactionid', '')}</td>
                            <td>{tx.get('vendor_id', '')}</td>
                            <td>{tx.get('biller_account_number', '')}</td>
                            <td>{tx.get('partner_amount', '')}</td>
                            <td>{tx.get('transaction_amount', '')}</td>
                            <td>{tx.get('partner_balance', '')}</td>
                            <td><span class="{status_class}">{status}</span></td>
                            <td>{tx.get('created_date', '')}</td>
                        </tr>
"""
                    
                    html_content += """
                    </tbody>
                </table>
"""
                else:
                    html_content += """
                <div class="no-data">
                    No transactions found for this merchant
                </div>
"""
                
                html_content += """
            </div>
"""
            
            html_content += """
        </div>
"""
        
        html_content += f"""
        <div class="footer">
            <p>Test Execution Summary Report</p>
            <p>Group: {self.group_name} | Total Tests: {len(self.test_results)} | Total Transactions: {sum(r['transaction_count'] for r in self.test_results)}</p>
            <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
    </div>
</body>
</html>
"""
        
        # Write to file
        output_path = Path(output_file)
        output_path.write_text(html_content)
        print(f"\n✓ HTML Report generated: {output_path.absolute()}")
        return str(output_path.absolute())


async def main():
    """Main execution function"""
    automation = TransactionTestAutomation()
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        try:
            # Login
            if not await automation.login(page):
                return
            
            # Navigate to Transactions
            if not await automation.navigate_to_transactions(page):
                return
            
            # Run test suite
            print(f"\n{'='*60}")
            print("Starting Transaction Search Test Suite")
            print(f"{'='*60}")
            await automation.run_test_suite(page)
            
            # Generate report
            print(f"\n{'='*60}")
            print("Generating HTML Report")
            print(f"{'='*60}")
            automation.generate_html_report()
            
            # Display results summary
            print(f"\n{'='*60}")
            print("Test Execution Complete!")
            print(f"{'='*60}")
            print(f"Total Test Combinations: {len(automation.test_results)}")
            print(f"Total Transactions Found: {sum(r['transaction_count'] for r in automation.test_results)}")
            
        finally:
            await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
