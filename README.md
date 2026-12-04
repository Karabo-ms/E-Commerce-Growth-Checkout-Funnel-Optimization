# South African E-Commerce Checkout Funnel & RFM Retention Analysis

**Project Type:** End-to-End Data Analytics, SQL Modelling & Business Intelligence Dashboard  

---

## Project Overview & Business Problem

Midsize e-commerce retailers in South Africa face rising Customer Acquisition Costs (CAC) alongside two major operational bottlenecks:
1. **Checkout Abandonment & Gateway Failures:** High-intent shoppers frequently drop off during checkout or fail payment authorization across local payment providers (PayFast, Peach Payments, Yoco, Ozow).
2. **Unstructured Retention & Dirty CRM Data:** Without behavioural segmentation, marketing teams rely on generic blasts rather than targeting slipping high-value buyers—while unstandardized South African mobile numbers (`+27`, `27`, `082`) cause automated SMS and WhatsApp remarketing campaigns to fail.

### Objectives
* Quantify conversion drop-off rates across every stage of the checkout funnel.
* Audit payment gateway failures to calculate exact revenue leakage in South African Rand (`ZAR`).
* Standardize raw customer contact numbers into compliant domestic and international formats for CRM ingestion.
* Segment customers using **RFM (Recency, Frequency, Monetary)** scoring to guide targeted retention campaigns.

---

## Scope & Repository Structure

This project covers a simulated 6-month transactional window across 8 major South African cities (Johannesburg, Cape Town, Durban, Pretoria, Gqeberha, Stellenbosch, Soweto, and Mbombela), encompassing 255 customers and 1,224 checkout funnel sessions.

```text
├── data/
│   ├── customers.csv              # Raw simulated CRM data with unformatted MSISDNs
│   ├── customers_cleaned.csv      # Standardized phone numbers ready for SMS/WhatsApp tools
│   └── checkout_funnel.csv        # Event-level checkout and payment gateway logs
├── scripts/
│   ├── generate_data.py           # Python script generating realistic SA e-commerce logs
│   └── clean_sa_phones.py         # Regex pipeline standardizing +27 / 082 phone formats
├── sql/
│   ├── funnel_and_gateway.sql     # Window-function conversion & gateway failure audit
│   └── rfm_segmentation.sql       # NTILE(5) RFM customer scoring & tier assignment
├── reports/
│   └── e-commerce_checkout_funnel_&_rfm_retention_dashboard.pbix # Interactive Power BI report & DAX measures
└── README.md
```

---

## Data Workflow & Architecture

```text
[Raw CSV Logs]
	↓
[Explore the Data]
	↓
[Python Cleaning (Regex/Pandas)]
	↓
[SQL Server Analytics & RFM]
	↓
[Power BI Star Schema]
```

1. **Data Simulation & Hygiene (Python):** Generated realistic session logs and applied a Regex normalization pipeline (`clean_sa_phones.py`) to strip non-numeric characters, validate length, and split numbers into `phone_domestic` (`0XXXXXXXXX`) and `phone_international` (`+27XXXXXXXXX`).
2. **Analytical Modelling (SQL):** Loaded cleaned tables into Microsoft SQL Server. Used `LAG()` and `FIRST_VALUE()` window functions to calculate stage-over-stage funnel attrition and `NTILE(5)` quintile binning to score customer RFM behaviour.
3. **Executive Visualization (Power BI):** Connected the SQL views into a star schema and built custom DAX measures to track conversion rates, gateway failure leakage, and segment revenue share.

---

## Data Model & Schema (ERD)

The Power BI semantic model follows a **1-to-Many Star Schema** centred around checkout events and customer dimensions:

```text
+-----------------------+       1:N       +---------------------------+

|   customers_cleaned   |---------------->|      checkout_funnel      |
+-----------------------+                 +---------------------------+

| PK: customer_id       |                 | PK: event_id              |
|     customer_name     |                 | FK: customer_id           |
|     city              |                 |     session_id            |
|     phone_raw         |                 |     stage                 |
|     phone_domestic    |                 |     order_value_zar       |
|     phone_intl        |                 |     payment_gateway       |
|     signup_date       |                 |     status_code           |
+-----------------------+                 |     failure_reason        |

            |                             |     created_at            |
            | 1:1                         +---------------------------+
            v
+-----------------------+

|     rfm_segments      |
+-----------------------+

| PK: customer_id       |
|     recency_days      |
|     frequency         |
|     monetary_zar      |
|     rfm_cell          |
|     customer_segment  |
+-----------------------+
```

---

## Analysis & Key Metrics (DAX & SQL)

| Metric | Formula / SQL Logic | Business Purpose |
| :--- | :--- | :--- |
| **Total Revenue** | `SUM(order_value_zar)` where `stage = '4_success'` | Tracks realized gross merchandise value. |
| **Overall Conversion Rate** | `DIVIDE([Successful Orders], [Total Sessions], 0)` | Measures end-to-end cart-to-cash efficiency. |
| **Failed Payment Leakage** | `SUM(order_value_zar)` where `status_code = 'Failed'` | Quantifies direct Rand losses at the payment gateway. |
| **Payment Failure Rate** | `DIVIDE([Failed_Payments], [Payment_Attempts], 0)` | Isolates technical or authorization friction at checkout. |
| **Revenue at Risk (Slipping VIP)** | `SUM(monetary_zar)` where `segment = 'Slipping VIP'` | Highlights historical spend tied to slipping repeat buyers. |

<img width="701" height="404" alt="checkout_funnel_summary" src="https://github.com/user-attachments/assets/4eb554ac-bbea-4042-985b-3289120316b5" />

<img width="704" height="406" alt="checkout_funnel_optimization" src="https://github.com/user-attachments/assets/9598babd-d33f-424d-8bb1-74b7e1b8bd9a" />

<img width="739" height="401" alt="rfm_segment_dashboard" src="https://github.com/user-attachments/assets/628d0198-15ce-4c85-bdba-914b9ee214ef" />



---

## Key Insights & Strategic Recommendations

### Discoveries
* **Severe Revenue Concentration in "Slipping VIPs":** Out of **R892K** in total realized revenue, **57.9% (R517K)** comes from **Slipping VIP** customers—high-spending historical buyers who have not purchased recently. Left unaddressed, churn in this single tier threatens over half the business's revenue base.
* **Healthy Mid-Tier Momentum:** **Repeat Buyers (R156K / 17.5%)** and active **VIPs (R149K / 16.7%)** combined generate **34.2% (R305K)** of total revenue, showing strong conversion among engaged shoppers.
* **Minimal Value in Low-Engagement Tiers:** **Regular** and **Cooling Off** segments account for the remaining **~7.9% (~R70K, with Cooling Off at just R23K / 2.6%)**, indicating that broad, untargeted discounts across these groups yield low ROI.
* **CRM Hygiene Bottleneck:** Unstandardized phone prefixes (`27...` without `+` or missing leading zeros) block automated WhatsApp and SMS remarketing tools from reaching these high-value tiers.

### Actionable Recommendations
1. **Launch an Urgent "Slipping VIP" Win-Back Campaign (R517K Opportunity):** Export the **Slipping VIP** segment using the standardized `phone_domestic` list and deploy a personalized WhatsApp/SMS outreach campaign featuring a high-value incentive (e.g., a R150–R200 voucher or free express courier delivery) to recover slipping revenue before permanent churn.
2. **Protect & Upsell Active "VIPs" and "Repeat Buyers" (R305K Base):** Move **VIPs (R149K)** into a non-discounted loyalty tier (early access to new stock, priority support) to protect margins, while nudging **Repeat Buyers (R156K)** with bundle recommendations to graduate them into VIP status.
3. **Automate 15-Minute Checkout Recovery & Cut Ad Waste:** Trigger automated payment retry links for failed checkouts (*3D Secure Abandoned* or *Gateway Timeout*), and exclude **Cooling Off (R23K)** users from expensive paid social retargeting to reallocate ad spend toward retaining **Slipping VIPs**.

---

## Tools
- Python (`pandas`, `re`)
- SQL (Microsoft SQL Server)
- Power BI (DAX)
- Excel

---

## How to Reproduce This Project

1. **Clone the repository:**
   ```bash
   git clone 
   https://github.com/Karabo-ms/sa-ecommerce-checkout-funnel-and-rfm-retention-analysis
   ```
2. **Generate & clean the dataset:**
   ```bash
   pip install pandas
   python scripts/generate_data.py
   python scripts/clean_sa_phones.py
   ```
3. **Execute SQL models:**
   * Load `customers_cleaned.csv` and `checkout_funnel.csv` into Microsoft SQL Server.
   * Run `sql/funnel_and_gateway.sql` and `sql/rfm_segmentation.sql`.
4. **Explore the Power BI Dashboard:**
   * Open `reports/ e-commerce_checkout_funnel_&_rfm_retention_dashboard.pbix` in Power BI Desktop and refresh the data source connections.

---

## Author
**[Karabo Monewe]**  
Aspiring Data Analyst | SQL • Power BI • Excel • Python  
- [[LinkedIn URL](https://www.linkedin.com/in/karabo-monewe-50b62b171/)]
- [[Portfolio / GitHub profile URL](https://github.com/Karabo-ms/sa-ecommerce-checkout-funnel-and-rfm-retention-analysis)]
- [Email](Karabo.monewe@gmail.com)]
