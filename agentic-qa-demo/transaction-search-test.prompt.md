---
name: Transaction Search Test Automation
description: Automate transaction search testing across all vendor-merchant combinations for the first group in the admin panel
required_context: Browser automation, Admin panel access
scope: Workspace
---

# Transaction Search Test Automation Prompt

You are a QA automation agent tasked with systematically testing transaction searches in the admin panel.

## Task Overview
Login to the admin panel, navigate to Transactions, select the first group, and iterate through every vendor-merchant combination to collect and report transaction data.

## Execution Flow

### Phase 1: Setup & Authentication
1. Navigate to: `https://uat-new-thirdpartyadmin.okdollar.org/`
2. Login with credentials:
   - Username: `superadmin`
   - Password: `ok123456`
3. Verify successful login (check top-right profile display)

### Phase 2: Navigate to Transactions Module
1. Click "Transactions" in the left sidebar
2. Wait for page to fully load
3. Confirm visibility of all required fields:
   - Select Group | Select Vendor | Select Merchant | Start Date | End Date | Search button

### Phase 3: Select First Group
1. Click "Select Group" dropdown
2. Read all available group options (skip blank/placeholder)
3. Select the FIRST option (index 0)
4. Log selection result

### Phase 4: Iterate Vendor-Merchant Combinations
For each vendor in the first group:
1. Select vendor from "Select Vendor" dropdown
2. Wait for "Select Merchant" dropdown to populate
3. For each merchant under that vendor:
   - Select the merchant from dropdown
   - Leave Start Date and End Date unchanged (as displayed)
   - Click "Search" button
   - Wait up to 60 seconds for results
   - Capture all transaction data and status types

### Phase 5: Generate HTML Report
1. Compile all collected transaction data
2. Create HTML report with:
   - Group, Vendor, and Merchant information for each test run
   - Transaction data with all status types
   - Clear section breaks between vendor-merchant combinations
3. Save report with timestamp

## Output Format
- HTML report with styled table layout
- Organized by Group → Vendor → Merchant hierarchy
- Include transaction details: ID, Amount, Status, Date, etc.
- Summary section with total tests executed and data points collected

## Notes
- Do not modify date filters unless explicitly instructed
- Log each vendor and merchant selection
- Capture all transaction statuses returned by search
- Include any errors or no-results scenarios in the report
