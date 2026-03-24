## User Story: SCRUM-TXN-001
Title: Automated Transaction Search Testing — First Group, All Vendors & Merchants

As a QA engineer, I want to login to the admin panel, navigate to Transactions,
select only the FIRST Group, iterate every Vendor and  Merchant combination 
click Search, and generate a categorized HTML report for the displaying Transaction data's.

---

## Panel Access Details

URL:       https://uat-new-thirdpartyadmin.okdollar.org/ 
Username:   superadmin                       
Password:   ok123456                 

---

## Execution Instructions for Agent

### STEP 1 — Login
- Open browser and go to: https://uat-new-thirdpartyadmin.okdollar.org/
- Find the username field → type: superadmin
- Find the password field → type: ok123456
- Click the Login / Sign In button
- Wait for dashboard to load
- Confirm login success by checking the top-right shows "superadmin"

### STEP 2 — Navigate to Transactions
- In the left sidebar, click "Transactions"
- Wait for the Transactions page to fully load
- Confirm you see: Select Group | Select Vendor | Select Merchant | Start Date | End Date | Search button

### STEP 3 — Read First Group Only
- Click the "Select Group" dropdown
- Read ALL available options
- Select ONLY the FIRST option (index 0, skip blank placeholder)
- Log: "Selected Group: [DTH]"

### STEP 4 — Loop All Vendors
- Wait for "Select Vendor" dropdown to populate
- Read ALL vendor options (skip blank/placeholder)
- For each vendor one by one:
    - Select it from the dropdown
    - Wait for "Select Merchant" dropdown to populate and select the merchant one by one based on the vendors
    - Log: "Testing Vendor: [2C2PVariya, Canal plus OTT Registration, Canal plus Renewal Transaction, Dish Home, International DTH, Other DTH provider, skyNet]"

### STEP 5 — Loop All Merchants per Vendor
    - For each merchant in that vendor:
        - Select it from "Select Merchant" dropdown
        - DO NOT touch Start Date or End Date — leave exactly as displayed
        - Click the "Search" button
        - Wait up to 60 seconds for result the transaction deatils will display get all the transaction data's and display it in Html page with all status type
        
### STEP 6 — Generate HTML Report
     - create a HTML page with the transaction data get it from the panel with all status.

    