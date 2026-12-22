# Quick Commerce Data Analytics

**Tools Used:** Python, Pandas, MySQL, Power BI, Excel  
**Project Type:** End-to-End Data Analytics  
**Domain:** Quick Commerce / E-commerce  
**Role:** Data Analyst – Portfolio Project

---

## 1. Project Problem Statement

Quick-commerce businesses handle thousands of customer orders, product transactions and deliveries every day. Managing these operations efficiently requires a clear understanding of sales performance, customer behaviour, delivery delays and inventory conditions.

The purpose of this project was to analyse Blinkit's order, sales, delivery and inventory data to understand business performance and identify areas that may need improvement.

I used Python for data cleaning and exploratory analysis, MySQL to answer business-related questions, and Power BI to create an interactive dashboard.

The main goal was to turn raw business data into useful insights that could support better operational and business decisions.

## 2. Business Objectives

The project focused on the following objectives:

1. Understand overall sales performance and revenue trends.
2. Identify the best-selling and highest-revenue-generating products.
3. Analyse customer spending and repeat purchasing behaviour.
4. Measure delivery performance and identify common delays.
5. Examine delivery performance across different distance groups.
6. Analyse product damage and inventory conditions.
7. Identify products that may require replenishment attention.
8. Build an interactive dashboard to present business performance.

## 3. Dataset Description

The project uses five CSV files containing order, product, inventory and delivery information.

| Dataset | Records | Columns | Description |
|---|---:|---:|---|
| Orders | 5,000 | 10 | Customer orders, dates, payment methods and order values |
| Order Items | 5,000 | 4 | Products purchased, quantities and prices |
| Products | 268 | 10 | Product names, categories, brands and pricing |
| Inventory | 75,172 | 4 | Inventory transactions and damaged stock |
| Delivery Performance | 5,000 | 8 | Delivery time, distance and delivery status |

The datasets were connected using common identifiers such as order ID, product ID and customer ID.

## 4. Data Cleaning and Preparation

Before starting the analysis, I inspected the datasets to understand their structure and identify data-quality issues.

The main cleaning activities included:

- Checked dataset dimensions, column names and data types.
- Checked for missing values and duplicate records.
- Verified numerical columns such as quantity, price and order value.
- Converted date and time columns into appropriate formats.
- Handled missing delivery-reason values.
- Corrected inconsistent data types.
- Created calculated columns for revenue and delivery delays.
- Combined relevant datasets for further analysis.

Some important calculated fields included:

**Item Revenue**

Quantity × Unit Price

**Delivery Delay Minutes**

Actual Delivery Time − Promised Delivery Time

**Estimated Profit**

Item Revenue × Margin Percentage / 100

I also created delivery status, damage rate and demand-based replenishment classifications.

The cleaned datasets were prepared for Python analysis, SQL queries and Power BI reporting.

## 5. Python Analysis

I used Python and Pandas to explore the data, perform calculations and identify business patterns.

The analysis covered:

**Sales Analysis**
- Total revenue and order trends.
- Monthly sales performance.
- Category-wise and brand-wise revenue.
- Top-selling products.
- Product-level estimated profit.

**Customer Analysis**
- Total unique customers.
- Customer spending patterns.
- Highest-spending customers.
- Repeat customers.
- Customer purchase behaviour.

**Delivery Analysis**
- On-time and delayed deliveries.
- Average delivery time.
- Delivery delays in minutes.
- Delivery performance by distance.
- Delivery partner performance.
- Common reasons for delays.

**Inventory Analysis**
- Total stock received.
- Damaged stock quantities.
- Inventory damage rate.
- Product demand.
- Products requiring replenishment attention.

The analysis helped identify important performance measures and prepared the data for SQL and Power BI.

## 6. SQL Business Analysis – 15 Questions

I used MySQL to answer business questions from different areas of the quick-commerce business.

| No. | Business Question | Business Purpose |
|---|---|---|
| 1 | What are the total revenue, total orders and average order value? | Understand overall business performance. |
| 2 | Which are the top 10 products by revenue? | Identify major revenue-generating products. |
| 3 | Which product categories and brands generate the highest revenue? | Understand category and brand performance. |
| 4 | How does revenue change month over month? | Identify sales trends and growth patterns. |
| 5 | Who are the top 10 highest-spending customers? | Identify valuable customers. |
| 6 | How many customers place repeat orders? | Measure repeat purchasing behaviour. |
| 7 | How can customers be classified based on spending? | Understand customer value segments. |
| 8 | How many orders does each customer place, and what is their average spending? | Analyse customer purchasing patterns. |
| 9 | What percentage of deliveries are delayed? | Measure delivery efficiency. |
| 10 | Which five delivery partners have the highest average delay? | Identify delivery performance differences. |
| 11 | How do delivery delays vary across distance groups? | Understand the relationship between distance and delivery performance. |
| 12 | What are the most common reasons for delivery delays? | Identify possible operational issues. |
| 13 | Which 10 products have the highest sales quantity? | Identify products with strong demand. |
| 14 | Which products have the highest inventory damage rates? | Identify inventory-related concerns. |
| 15 | Which high-demand products have relatively low estimated profit? | Identify products that may need further profitability analysis. |

### Important SQL Findings

The following findings are supported by the project results established during the analysis:

- The project contains 5,000 orders.
- Revenue is approximately ₹49.7 lakh.
- Average order value is approximately ₹994.
- Customer analysis identified 2,172 unique customers.
- The repeat customer count is 1,492.
- The repeat purchase rate is 68.69%.
- The query using quantity greater than 100 and estimated profit below ₹5,000 returned no records. This showed that the initial thresholds needed further investigation.

The remaining query-specific rankings and numerical results should be taken directly from the final MySQL outputs before publishing them. I have not added unverified figures.

## 7. Power BI Dashboard

I developed a four-page interactive Power BI dashboard to present the findings in a clear and organised way.

### Page 1 – Executive Business Overview

Focus: Overall business performance.

Key KPIs:
- Total Revenue
- Total Orders
- Total Customers
- Average Order Value
- Estimated Profit
- Estimated Profit Margin

Charts:
- Monthly Revenue Trend
- Revenue by Product Category
- Top 10 Products by Revenue
- Orders by Payment Method
- Customer Spending Segmentation
- Revenue by Brand

### Page 2 – Delivery & Operations Performance

Focus: Delivery efficiency and operational performance.

Key KPIs:
- Total Deliveries
- Delayed Deliveries
- On-Time Deliveries
- Delay Rate
- Average Delivery Time
- Average Delay Minutes

Charts:
- Delivery Status Distribution
- Delayed Deliveries by Distance Group
- Delivery Partner Performance
- Delivery Delay Reasons
- Monthly Delivery Delay Rate Trend
- Average Delivery Time Across Distance Groups

### Page 3 – Inventory & Product Insights

Focus: Product demand and inventory performance.

Key KPIs:
- Total Stock Received
- Damaged Stock Units
- Inventory Damage Rate
- Undamaged Stock Received
- Total Products
- Total Units Sold

Charts:
- Stock Health Distribution
- ABC Product Classification
- Monthly Product Demand Trend
- Demand-Based Replenishment Priority
- Top 10 Products by Damaged Stock
- Top 10 Best-Selling Products

### Page 4 – Customer & Sales Insights

Focus: Customer spending and purchasing behaviour.

Key KPIs:
- Total Customers
- Repeat Customers
- Repeat Purchase Rate
- Average Customer Spending
- Total Orders
- Average Order Value

Charts:
- Customer Spending Segmentation
- Top 10 Highest-Spending Customers
- Monthly Order Trend
- New vs Repeat Customer Distribution
- Average Spending by Customer Segment
- Customer Payment Preferences

The dashboard includes slicers and page navigation to make it easier to explore different business areas.

## 8. Key Business Insights

The following are the major findings from the project.

**1. Revenue Performance**

The business generated approximately ₹49.7 lakh in revenue from 5,000 orders, with an average order value of approximately ₹994.

**2. Customer Base**

The analysis identified 2,172 unique customers, showing the size of the customer base covered by the dataset.

**3. Repeat Purchasing**

Out of 2,172 customers, 1,492 placed multiple orders. The repeat purchase rate was 68.69%.

**4. One-Time Customers**

The remaining 680 customers placed only one order during the dataset period. These customers could be considered for future retention campaigns.

**5. Delivery Performance**

The delivery analysis showed a delay rate of approximately 30.6%, while approximately 69.4% of deliveries were on time.

This indicates that delivery efficiency is an area worth investigating.

**6. Inventory Damage**

The inventory analysis identified an estimated damage rate of approximately 14.8% across the valid stock records analysed.

This highlights the importance of monitoring damaged inventory.

**7. Product Profitability**

Estimated profit was calculated using product revenue and margin percentage. This helped compare product-level revenue and estimated profitability.

**8. Product Demand**

Product sales quantities were analysed to identify the best-selling products and understand demand patterns.

**9. Customer Spending**

Customer spending was grouped into High Value, Medium Value and Low Value segments to understand differences in purchasing behaviour.

**10. Operational Improvement Opportunities**

Delivery delays, inventory damage and demand-based replenishment classifications provide useful starting points for further operational investigation.

## 9. Final Business Recommendations

Based on the analysis, I would recommend the following actions:

1. **Improve delivery efficiency:** Investigate delayed orders, delivery partners and distance-related patterns to understand the reasons behind delays.

2. **Monitor inventory damage:** Review products with higher damage rates and examine handling and storage processes.

3. **Strengthen customer retention:** Develop suitable offers and engagement campaigns for customers who have placed only one order.

4. **Focus on high-demand products:** Monitor fast-selling products and plan replenishment based on demand and actual stock availability.

5. **Review product profitability:** Compare revenue, estimated profit and margins before making pricing or promotional decisions.

6. **Track performance regularly:** Use the Power BI dashboard to monitor sales, customer behaviour, delivery performance and inventory metrics.

These recommendations are based on the available dataset. Actual business decisions would require additional operational information and validation.



## 10. GitHub README

### Blinkit Quick Commerce Data Analytics

This project focuses on analysing quick-commerce business data to understand sales performance, customer purchasing behaviour, delivery efficiency and inventory conditions.

**Tools and Technologies**
- Python
- Pandas
- MySQL
- Power BI
- Excel

### Project Structure

```text
Data-Analytics/
│
├── Dataset/
│   ├── blinkit_orders.csv
│   ├── blinkit_order_items.csv
│   ├── blinkit_products.csv
│   ├── blinkit_inventory.csv
│   └── blinkit_delivery_performance.csv
│
├── Python/
│   └── Data_Cleaning_and_Analysis.ipynb
│
├── SQL/
│   └── Business_Analysis_Queries.sql
│
├── PowerBI/
│   └── Blinkit_Dashboard.pbix
│
├── Dashboard_Screenshots/
│   ├── Page_1_Executive_Overview.png
│   ├── Page_2_Delivery_Operations.png
│   ├── Page_3_Inventory_Insights.png
│   └── Page_4_Customer_Insights.png
│
└── README.md
```

### Project Highlights

- Analysed 5,000 orders.
- Examined approximately ₹49.7 lakh in revenue.
- Identified 2,172 unique customers.
- Calculated a 68.69% repeat purchase rate.
- Analysed delivery delays and inventory damage.
- Created 15 SQL business analyses.
- Developed a four-page interactive Power BI dashboard.

### Key Performance Metrics

| Metric | Result |
|---|---:|
| Total Orders | 5,000 |
| Total Revenue | ₹49.7 lakh |
| Average Order Value | ₹994 |
| Total Customers | 2,172 |
| Repeat Customers | 1,492 |
| Repeat Purchase Rate | 68.69% |
| Delivery Delay Rate | Approximately 30.6% |
| Inventory Damage Rate | Approximately 14.8% |

### Conclusion

This project gave me practical experience in working with business datasets, cleaning data, writing SQL queries, analysing business performance and creating interactive dashboards.

It helped me understand how data analytics can support decisions related to sales, customers, delivery operations and inventory management.
