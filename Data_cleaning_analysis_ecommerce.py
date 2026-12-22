"""
Dark Store Intelligence Project - 
Sections
  1. Load data
  2. Quality checks
  3. Cleaning and feature creation
  4. Build the combined sales_data table
  5. EDA summaries (29.1 - 29.29)
  6. Validation checks
  7. Final analysis datasets
"""

import os
import numpy as np
import pandas as pd

# ------------------------------------------------------------
# Paths  (change BASE_PATH if you move the project folder)
# ------------------------------------------------------------
BASE_PATH = r"C:\Users\joges\Downloads\Project1"


def p(filename):
    """Full path for a file inside the project folder."""
    return os.path.join(BASE_PATH, filename)


# ============================================================
# 1. LOAD DATA
# ============================================================
orders = pd.read_csv(p("blinkit_orders.csv"))
orders_items = pd.read_csv(p("blinkit_order_items.csv"))
products = pd.read_csv(p("blinkit_products.csv"))
inventory = pd.read_csv(p("blinkit_inventory.csv"))
delivery = pd.read_csv(p("blinkit_delivery_performance.csv"))

datasets = {
    "Orders": orders,
    "Order Items": orders_items,
    "Products": products,
    "Inventory": inventory,
    "Delivery": delivery,
}

print("=== SHAPES ===")
for name, df in datasets.items():
    print(f"{name}: {df.shape}")

print("\n=== COLUMNS ===")
for name, df in datasets.items():
    print(f"{name}: {df.columns.tolist()}")


# ============================================================
# 2. QUALITY CHECKS
# ============================================================
print("\n=== MISSING VALUES ===")
for name, df in datasets.items():
    print(f"\n{name}")
    print(df.isnull().sum())

print("\n=== DUPLICATE ROWS ===")
for name, df in datasets.items():
    print(f"{name}: {df.duplicated().sum()}")

print("\n=== DUPLICATE KEYS ===")
print("Duplicate Orders:", orders["order_id"].duplicated().sum())
print("Duplicate Products:", products["product_id"].duplicated().sum())
print("Duplicate Deliveries:", delivery["order_id"].duplicated().sum())


# ============================================================
# 3. CLEANING AND FEATURE CREATION
# ============================================================
# --- Date conversion (done once) --- Here error="coerce" converts inavlid dates to Nat(not a time)  
orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")
inventory["date"] = pd.to_datetime(inventory["date"], dayfirst=True, errors="coerce")
delivery["promised_time"] = pd.to_datetime(delivery["promised_time"], errors="coerce")
delivery["actual_time"] = pd.to_datetime(delivery["actual_time"], errors="coerce")

print("\n=== DATA TYPES ===")
for name in ["Orders", "Order Items", "Products", "Inventory", "Delivery"]:
    print(f"\n{name}")
    print(datasets[name].dtypes)

# --- Invalid value checks (done once) ---
print("\n=== INVALID VALUE CHECKS ===")
print("Quantity <= 0:", (orders_items["quantity"] <= 0).sum())
print("Unit price < 0:", (orders_items["unit_price"] < 0).sum())
print("Order total < 0:", (orders["order_total"] < 0).sum())
print("Stock received < 0:", (inventory["stock_received"] < 0).sum())
print("Damaged stock < 0:", (inventory["damaged_stock"] < 0).sum())
print("Price <= 0:", (products["price"] <= 0).sum())
print("MRP <= 0:", (products["mrp"] <= 0).sum())
print(
    "Margin outside 0-100:",
    ((products["margin_percentage"] < 0) | (products["margin_percentage"] > 100)).sum(),
)
print("\nDelivery time (minutes):")
print(delivery["delivery_time_minutes"].describe())

# --- Calculated columns ---
orders_items["item_revenue"] = orders_items["quantity"] * orders_items["unit_price"]

#--df.total_seconds - used to convert minutes to seconds and then seconds/60 -> minutes
delivery["delivery_delay_minutes"] = (
    delivery["actual_time"] - delivery["promised_time"]
).dt.total_seconds() / 60

delivery["delay_status"] = np.where(
    delivery["delivery_delay_minutes"] > 0, "Delayed", "On Time"
)

inventory["damage_rate"] = np.where(
    inventory["stock_received"] > 0,
    (inventory["damaged_stock"] / inventory["stock_received"]) * 100,
    0,
)

inventory_summary = (
    inventory.groupby("product_id")
    .agg(
        total_stock_received=("stock_received", "sum"),
        total_damaged_stock=("damaged_stock", "sum"),
    )
    .reset_index()
)
inventory_summary["damage_rate"] = np.where(
    inventory_summary["total_stock_received"] > 0,
    inventory_summary["total_damaged_stock"]
    / inventory_summary["total_stock_received"]
    * 100,
    0,
)


# ============================================================
# 4. BUILD THE COMBINED sales_data TABLE
# ============================================================
sales_data = orders_items.merge(products, on="product_id", how="left")
sales_data = sales_data.merge(orders, on="order_id", how="left")
sales_data = sales_data.merge(
    delivery[
        [
            "order_id",
            "delivery_partner_id",
            "delivery_time_minutes",
            "distance_km",
            "delivery_status",
            "reasons_if_delayed",
            "delivery_delay_minutes",
            "delay_status",
        ]
    ],
    on="order_id",
    how="left",
)

# Rename duplicate columns created by the merges
sales_data.rename(
    columns={
        "delivery_status_x": "order_delivery_status",
        "delivery_status_y": "delivery_status",
        "delivery_partner_id_x": "order_delivery_partner_id",
        "delivery_partner_id_y": "delivery_partner_id",
    },
    inplace=True,
)

sales_data["reasons_if_delayed"] = sales_data["reasons_if_delayed"].fillna("Not Delayed")

# Add inventory totals per product
sales_data = sales_data.merge(inventory_summary, on="product_id", how="left")

print("\n=== FINAL sales_data ===")
print("Shape:", sales_data.shape)
print("Columns:", sales_data.columns.tolist())
print("Missing values:")
print(sales_data.isnull().sum())

sales_data.to_csv(p("dark_store_cleaned_data.csv"), index=False)
print("Clean dataset saved successfully!")


# ============================================================
# 5. EDA SUMMARIES
# ============================================================

# ---- 29.1 Orders & revenue over time ----
monthly_sales = (
    sales_data.groupby(sales_data["order_date"].dt.to_period("M"))
    .agg(total_orders=("order_id", "nunique"), total_revenue=("item_revenue", "sum"))
    .reset_index()
)
monthly_sales["order_date"] = monthly_sales["order_date"].dt.to_timestamp()
print("\nMonthly Orders & Revenue:")
print(monthly_sales)

# ---- 29.2 Revenue by category ----
category_revenue = (
    sales_data.groupby("category")["item_revenue"].sum().sort_values(ascending=False)
)
print("\nRevenue by Category:")
print(category_revenue)

# ---- 29.3 Top 10 products by quantity ----
top_products = (
    sales_data.groupby(["product_id", "product_name"])["quantity"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)
print("\nTop 10 Products by Quantity Sold:")
print(top_products)

# ---- 29.4 Delivery performance ----
delivery_performance = sales_data["delay_status"].value_counts()
print("\nDelivery Performance:")
print(delivery_performance)
print("\nDelivery Performance Percentage:")
print((sales_data["delay_status"].value_counts(normalize=True) * 100).round(2))

# ---- 29.5 Delay vs distance ----
sales_data["distance_group"] = pd.cut(
    sales_data["distance_km"],
    bins=[0, 2, 5, 10, float("inf")],
    labels=["0-2 km", "2-5 km", "5-10 km", "10+ km"],
)
distance_delay = sales_data.groupby("distance_group", observed=False)[
    "delivery_delay_minutes"
].mean()
print("\nAverage Delivery Delay by Distance:")
print(distance_delay.round(2))

# ---- 29.6 Delivery partner performance ----
partner_performance = (
    sales_data.groupby("delivery_partner_id")
    .agg(
        total_orders=("order_id", "nunique"),
        average_delay=("delivery_delay_minutes", "mean"),
    )
    .sort_values("average_delay")
)
print("\nDelivery Partner Performance:")
print(partner_performance.round(2))

# ---- 29.7 Inventory by category ----
inventory_category = products[["product_id", "category"]].merge(
    inventory_summary, on="product_id", how="left"
)
category_inventory = (
    inventory_category.groupby("category")
    .agg(
        total_stock_received=("total_stock_received", "sum"),
        total_damaged_stock=("total_damaged_stock", "sum"),
    )
    .reset_index()
)
category_inventory["damage_rate"] = (
    category_inventory["total_damaged_stock"]
    / category_inventory["total_stock_received"]
    * 100
)
print("\nInventory Analysis by Category:")
print(category_inventory.round(2))

# ---- 29.8 Demand vs stock levels / replenishment priority ----
product_demand = (
    sales_data.groupby("product_id")["quantity"]
    .sum()
    .reset_index()
    .rename(columns={"quantity": "total_quantity_sold"})
)

demand_stock = product_demand.merge(
    products[
        ["product_id", "product_name", "category", "min_stock_level", "max_stock_level"]
    ],
    on="product_id",
    how="left",
)
demand_stock["replenishment_priority"] = np.where(
    demand_stock["total_quantity_sold"] > demand_stock["max_stock_level"],
    "High",
    np.where(
        demand_stock["total_quantity_sold"] > demand_stock["min_stock_level"],
        "Medium",
        "Low",
    ),
)
print("\nReplenishment Priority Summary:")
print(demand_stock["replenishment_priority"].value_counts())

high_priority_products = demand_stock[demand_stock["replenishment_priority"] == "High"]
print("\nHigh Priority Products:")
print(
    high_priority_products[
        [
            "product_id",
            "product_name",
            "category",
            "total_quantity_sold",
            "min_stock_level",
            "max_stock_level",
        ]
    ].sort_values("total_quantity_sold", ascending=False)
)

# ---- 29.9 Store performance ----
store_performance = (
    sales_data.groupby("store_id")
    .agg(total_orders=("order_id", "nunique"), total_revenue=("item_revenue", "sum"))
    .sort_values("total_revenue", ascending=False)
)
print("\nStore Performance:")
print(store_performance.round(2))

# ---- 29.10 Top 10 products by revenue ----
top_revenue_products = (
    sales_data.groupby(["product_id", "product_name"])["item_revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)
print("\nTop 10 Products by Revenue:")
print(top_revenue_products)

# ---- 29.11 Profit & margin ----
sales_data["estimated_profit"] = (
    sales_data["item_revenue"] * sales_data["margin_percentage"] / 100
)

category_profit = (
    sales_data.groupby("category")
    .agg(
        total_revenue=("item_revenue", "sum"),
        estimated_profit=("estimated_profit", "sum"),
        average_margin=("margin_percentage", "mean"),
    )
    .sort_values("estimated_profit", ascending=False)
)
print("\nProfit by Category:")
print(category_profit)

top_profit_products = (
    sales_data.groupby(["product_id", "product_name"])
    .agg(
        total_revenue=("item_revenue", "sum"),
        estimated_profit=("estimated_profit", "sum"),
        average_margin=("margin_percentage", "mean"),
    )
    .sort_values("estimated_profit", ascending=False)
    .head(10)
)
print("\nTop 10 Products by Estimated Profit:")
print(top_profit_products)

top_margin_products = (
    products[["product_id", "product_name", "category", "margin_percentage"]]
    .sort_values("margin_percentage", ascending=False)
    .head(10)
)
print("\nTop 10 Products by Margin:")
print(top_margin_products)

product_profit_analysis = (
    sales_data.groupby(["product_id", "product_name"])
    .agg(
        total_revenue=("item_revenue", "sum"),
        estimated_profit=("estimated_profit", "sum"),
        average_margin=("margin_percentage", "mean"),
        total_quantity_sold=("quantity", "sum"),
    )
    .reset_index()
)

total_revenue = sales_data["item_revenue"].sum()
total_profit = sales_data["estimated_profit"].sum()
overall_margin = (total_profit / total_revenue) * 100

print("\nOVERALL BUSINESS METRICS")
print("Total Revenue:", round(total_revenue, 2))
print("Estimated Profit:", round(total_profit, 2))
print("Overall Margin:", round(overall_margin, 2), "%")

category_profit.to_csv(p("category_profit_analysis.csv"))
product_profit_analysis.to_csv(p("product_profit_analysis.csv"), index=False)

# ---- 29.12 Customer analysis ----
total_customers = sales_data["customer_id"].nunique()
total_orders = sales_data["order_id"].nunique()

customer_orders = (
    sales_data.groupby("customer_id")
    .agg(
        total_orders=("order_id", "nunique"),
        total_quantity=("quantity", "sum"),
        total_spending=("item_revenue", "sum"),
    )
    .reset_index()
)
average_customer_spending = customer_orders["total_spending"].mean()

top_customers = customer_orders.sort_values("total_spending", ascending=False).head(10)
print("\nTop 10 Customers by Spending:")
print(top_customers)

customer_order_frequency = customer_orders["total_orders"].value_counts().sort_index()
print("\nCustomer Order Frequency:")
print(customer_order_frequency)

customer_orders["customer_segment"] = np.where(
    customer_orders["total_orders"] >= 3, "Frequent Customer", "Occasional Customer"
)
print("\nCustomer Segments:")
print(customer_orders["customer_segment"].value_counts())

high_value_customers = customer_orders[
    customer_orders["total_spending"] > customer_orders["total_spending"].quantile(0.75)
]

average_orders_per_customer = total_orders / total_customers

print("\nCUSTOMER KPIs")
print("Total Customers:", total_customers)
print("Total Orders:", total_orders)
print("Average Orders per Customer:", round(average_orders_per_customer, 2))
print("Average Customer Spending:", round(average_customer_spending, 2))
print("High-Value Customers:", len(high_value_customers))

customer_orders.to_csv(p("customer_analysis.csv"), index=False)

# ---- 29.13 Payment method analysis ----
payment_orders = (
    sales_data.groupby("payment_method")
    .agg(total_orders=("order_id", "nunique"), total_revenue=("item_revenue", "sum"))
    .reset_index()
)
payment_orders["order_percentage"] = (
    payment_orders["total_orders"] / payment_orders["total_orders"].sum()
) * 100

# NOTE: order_total repeats on every item row, so this mean is item-weighted
# (kept as in the original script so results stay identical).
aov_by_payment = (
    sales_data.groupby("payment_method")
    .agg(average_order_value=("order_total", "mean"))
    .reset_index()
)

payment_analysis = payment_orders.merge(aov_by_payment, on="payment_method", how="left")
print("\nFinal Payment Analysis:")
print(payment_analysis)

most_used_payment = payment_analysis.loc[payment_analysis["total_orders"].idxmax()]
print("\nMost Used Payment Method:", most_used_payment["payment_method"])
print("Orders:", most_used_payment["total_orders"])
print("Percentage:", round(most_used_payment["order_percentage"], 2), "%")

highest_aov_payment = payment_analysis.loc[payment_analysis["average_order_value"].idxmax()]
print("\nPayment Method with Highest Average Order Value:")
print(highest_aov_payment["payment_method"])
print("Average Order Value:", round(highest_aov_payment["average_order_value"], 2))

payment_analysis.to_csv(p("payment_method_analysis.csv"), index=False)

# ---- 29.14 Delivery delay reason analysis ----
delivery_status_count = sales_data["delay_status"].value_counts()
print("\nDelivery Status:")
print(delivery_status_count)

delayed_df = sales_data[sales_data["delay_status"] == "Delayed"].copy()
print("\nTotal Delayed Orders:", len(delayed_df))

delay_reasons = delayed_df["reasons_if_delayed"].value_counts()
print("\nDelay Reasons:")
print(delay_reasons)
print("\nDelay Reason Percentage:")
print((delayed_df["reasons_if_delayed"].value_counts(normalize=True) * 100).round(2))

average_delay_by_reason = (
    delayed_df.groupby("reasons_if_delayed")["delivery_delay_minutes"]
    .mean()
    .sort_values(ascending=False)
)
print("\nAverage Delay by Reason:")
print(average_delay_by_reason.round(2))

delay_analysis = (
    delayed_df.groupby("reasons_if_delayed")
    .agg(
        delayed_orders=("order_id", "nunique"),
        average_delay_minutes=("delivery_delay_minutes", "mean"),
        average_distance_km=("distance_km", "mean"),
        average_order_value=("order_total", "mean"),
    )
    .reset_index()
)
delay_analysis["delay_percentage"] = (
    delay_analysis["delayed_orders"] / delay_analysis["delayed_orders"].sum()
) * 100
delay_analysis = delay_analysis.sort_values("delayed_orders", ascending=False)
print("\nComplete Delay Analysis:")
print(delay_analysis.round(2))

most_common_reason = delay_analysis.iloc[0]
print("\nMOST COMMON DELAY REASON")
print("Reason:", most_common_reason["reasons_if_delayed"])
print("Delayed Orders:", int(most_common_reason["delayed_orders"]))
print("Percentage:", round(most_common_reason["delay_percentage"], 2), "%")
print("Average Delay:", round(most_common_reason["average_delay_minutes"], 2), "minutes")

most_severe_reason = delay_analysis.sort_values(
    "average_delay_minutes", ascending=False
).iloc[0]
print("\nMOST SEVERE DELAY REASON")
print("Reason:", most_severe_reason["reasons_if_delayed"])
print("Average Delay:", round(most_severe_reason["average_delay_minutes"], 2), "minutes")

total_deliveries = sales_data["order_id"].nunique()
delayed_delivery_count = sales_data[sales_data["delay_status"] == "Delayed"][
    "order_id"
].nunique()
on_time_delivery_count = sales_data[sales_data["delay_status"] == "On Time"][
    "order_id"
].nunique()
delay_rate = delayed_delivery_count / total_deliveries * 100
on_time_rate = on_time_delivery_count / total_deliveries * 100
average_delay = delayed_df["delivery_delay_minutes"].mean()

print("\nDELIVERY KPIs")
print("Total Deliveries:", total_deliveries)
print("Delayed Deliveries:", delayed_delivery_count)
print("On-Time Deliveries:", on_time_delivery_count)
print("Delay Rate:", round(delay_rate, 2), "%")
print("On-Time Rate:", round(on_time_rate, 2), "%")
print("Average Delay:", round(average_delay, 2), "minutes")

delay_analysis.to_csv(p("delivery_delay_analysis.csv"), index=False)

# ---- 29.15 Store x category performance ----
store_category = (
    sales_data.groupby(["store_id", "category"])
    .agg(
        total_orders=("order_id", "nunique"),
        total_quantity=("quantity", "sum"),
        total_revenue=("item_revenue", "sum"),
    )
    .reset_index()
)
print("\nSTEP 29.15 - Top Store-Category Combinations:")
print(store_category.sort_values("total_revenue", ascending=False).head(10))

# ---- 29.16 Average order value ----
order_value = (
    sales_data.groupby("order_id").agg(order_value=("item_revenue", "sum")).reset_index()
)
print("\nSTEP 29.16 - Average Order Value:", round(order_value["order_value"].mean(), 2))

store_aov = sales_data.groupby("store_id").agg(
    total_orders=("order_id", "nunique"), total_revenue=("item_revenue", "sum")
)
store_aov["average_order_value"] = store_aov["total_revenue"] / store_aov["total_orders"]
store_aov = store_aov.sort_values("average_order_value", ascending=False)
print("\nStore AOV:")
print(store_aov)

# ---- 29.17 Price vs quantity sold ----
product_analysis = (
    sales_data.groupby(["product_id", "product_name"])
    .agg(
        price=("price", "first"),
        total_quantity_sold=("quantity", "sum"),
        total_revenue=("item_revenue", "sum"),
    )
    .reset_index()
)
correlation = product_analysis[["price", "total_quantity_sold"]].corr().iloc[0, 1]
print("\nPrice vs Quantity Correlation:", round(correlation, 3))

# ---- 29.18 Discount / MRP analysis ----
sales_data["discount_amount"] = sales_data["mrp"] - sales_data["unit_price"]
sales_data["discount_percentage"] = np.where(
    sales_data["mrp"] > 0,
    (sales_data["discount_amount"] / sales_data["mrp"]) * 100,
    0,
)
discount_analysis = (
    sales_data.groupby("category")
    .agg(
        average_discount=("discount_percentage", "mean"),
        total_quantity=("quantity", "sum"),
        total_revenue=("item_revenue", "sum"),
    )
    .reset_index()
)
print("\nSTEP 29.18 - Discount Analysis")
print(discount_analysis)

# ---- 29.19 Brand performance ----
brand_performance = (
    sales_data.groupby("brand")
    .agg(
        total_orders=("order_id", "nunique"),
        total_quantity=("quantity", "sum"),
        total_revenue=("item_revenue", "sum"),
        average_margin=("margin_percentage", "mean"),
    )
    .sort_values("total_revenue", ascending=False)
)
print("\nSTEP 29.19 - Brand Performance")
print(brand_performance.head(10))

# ---- 29.20 Seasonality ----
sales_data["month"] = sales_data["order_date"].dt.month
sales_data["month_name"] = sales_data["order_date"].dt.month_name()

monthly_demand = (
    sales_data.groupby(["month", "month_name"])
    .agg(
        total_orders=("order_id", "nunique"),
        total_quantity=("quantity", "sum"),
        total_revenue=("item_revenue", "sum"),
    )
    .reset_index()
    .sort_values("month")
)
print("\nSTEP 29.20 - Seasonality Analysis")
print(monthly_demand)
peak_month = monthly_demand.loc[monthly_demand["total_orders"].idxmax(), "month_name"]
print("Peak Demand Month:", peak_month)

# ---- 29.21 Day of week ----
sales_data["day_of_week"] = sales_data["order_date"].dt.day_name()

day_order = (
    sales_data.groupby("day_of_week")
    .agg(total_orders=("order_id", "nunique"), total_revenue=("item_revenue", "sum"))
    .reset_index()
)
day_order["day_number"] = pd.to_datetime(
    day_order["day_of_week"], format="%A"
).dt.dayofweek
day_order = day_order.sort_values("day_number")
print("\nSTEP 29.21 - Day of Week Analysis")
print(day_order)

# ---- 29.22 Order size ----
order_size = (
    sales_data.groupby("order_id")["quantity"].sum().reset_index(name="total_items")
)
print("\nSTEP 29.22 - Order Size Analysis")
print(order_size.describe())
large_order_threshold = order_size["total_items"].quantile(0.75)
large_orders = order_size[order_size["total_items"] >= large_order_threshold]
print("Large Order Threshold:", round(large_order_threshold, 2))
print("Number of Large Orders:", len(large_orders))

# ---- 29.23 Damaged stock vs category ----
damage_category = (
    inventory_category.groupby("category")
    .agg(
        stock_received=("total_stock_received", "sum"),
        damaged_stock=("total_damaged_stock", "sum"),
    )
    .reset_index()
)
damage_category["damage_percentage"] = np.where(
    damage_category["stock_received"] > 0,
    damage_category["damaged_stock"] / damage_category["stock_received"] * 100,
    0,
)
print("\nSTEP 29.23 - Damaged Stock Analysis")
print(damage_category)

# ---- 29.24 Shelf life ----
shelf_life_analysis = (
    products.groupby("category")
    .agg(
        average_shelf_life=("shelf_life_days", "mean"),
        minimum_shelf_life=("shelf_life_days", "min"),
        maximum_shelf_life=("shelf_life_days", "max"),
    )
    .reset_index()
)
print("\nSTEP 29.24 - Shelf Life Analysis")
print(shelf_life_analysis)

# ---- 29.25 High demand + low shelf life ----
demand_shelf = product_demand.merge(
    products[
        [
            "product_id",
            "product_name",
            "category",
            "shelf_life_days",
            "min_stock_level",
            "max_stock_level",
        ]
    ],
    on="product_id",
    how="left",
)
high_demand_limit = demand_shelf["total_quantity_sold"].quantile(0.75)
low_shelf_limit = demand_shelf["shelf_life_days"].quantile(0.25)

high_demand_low_shelf = demand_shelf[
    (demand_shelf["total_quantity_sold"] >= high_demand_limit)
    & (demand_shelf["shelf_life_days"] <= low_shelf_limit)
].sort_values("total_quantity_sold", ascending=False)

print("\nSTEP 29.25 - High Demand + Low Shelf Life")
print(high_demand_low_shelf.head(20))
print("High Demand Limit:", round(high_demand_limit, 2))
print("Low Shelf Life Limit:", round(low_shelf_limit, 2))

# ---- 29.26 Replenishment priority by category ----
replenishment_category = (
    demand_stock.groupby(["category", "replenishment_priority"])
    .size()
    .reset_index(name="product_count")
)
priority_pivot = replenishment_category.pivot(
    index="category", columns="replenishment_priority", values="product_count"
).fillna(0)
print("\nSTEP 29.26 - Replenishment Priority by Category")
print(replenishment_category)

# ---- 29.27 Store delivery performance ----
store_delivery = (
    sales_data.groupby("store_id")
    .agg(
        total_orders=("order_id", "nunique"),
        average_delay=("delivery_delay_minutes", "mean"),
        delayed_orders=("delay_status", lambda x: (x == "Delayed").sum()),
    )
    .reset_index()
)
store_delivery["delay_rate"] = np.where(
    store_delivery["total_orders"] > 0,
    store_delivery["delayed_orders"] / store_delivery["total_orders"] * 100,
    0,
)
print("\nSTEP 29.27 - Store Delivery Performance")
print(store_delivery)

# ---- 29.28 Overall KPI summary ----
total_orders = sales_data["order_id"].nunique()
total_customers = sales_data["customer_id"].nunique()
total_revenue = sales_data["item_revenue"].sum()
total_quantity = sales_data["quantity"].sum()
average_order_value = total_revenue / total_orders
total_products = sales_data["product_id"].nunique()

delayed_orders = sales_data.loc[
    sales_data["delay_status"] == "Delayed", "order_id"
].nunique()
delay_rate = delayed_orders / total_orders * 100

total_stock_received = inventory_summary["total_stock_received"].sum()
total_damaged_stock = inventory_summary["total_damaged_stock"].sum()
overall_damage_rate = total_damaged_stock / total_stock_received * 100

estimated_profit = sales_data["estimated_profit"].sum()
overall_margin = estimated_profit / total_revenue * 100

kpi_summary = pd.DataFrame(
    {
        "KPI": [
            "Total Orders",
            "Total Customers",
            "Total Products",
            "Total Revenue",
            "Total Quantity Sold",
            "Average Order Value",
            "Delayed Orders",
            "Delay Rate %",
            "Total Stock Received",
            "Total Damaged Stock",
            "Overall Damage Rate %",
            "Estimated Profit",
            "Estimated Margin %",
        ],
        "Value": [
            total_orders,
            total_customers,
            total_products,
            total_revenue,
            total_quantity,
            average_order_value,
            delayed_orders,
            delay_rate,
            total_stock_received,
            total_damaged_stock,
            overall_damage_rate,
            estimated_profit,
            overall_margin,
        ],
    }
)
print("\nSTEP 29.28 - Overall Business KPI Summary")
print(kpi_summary)
kpi_summary.to_csv(p("dark_store_kpi_summary.csv"), index=False)

# ---- 29.29 Final business insights ----
top_category = sales_data.groupby("category")["item_revenue"].sum().idxmax()
top_product = sales_data.groupby("product_name")["quantity"].sum().idxmax()
top_store = sales_data.groupby("store_id")["item_revenue"].sum().idxmax()
top_payment = sales_data["payment_method"].value_counts().idxmax()

delayed_data = sales_data[sales_data["delay_status"] == "Delayed"]
if len(delayed_data) > 0:
    top_delay_reason = delayed_data["reasons_if_delayed"].value_counts().idxmax()
else:
    top_delay_reason = "No delayed orders"

highest_damage_category = damage_category.sort_values(
    "damage_percentage", ascending=False
).iloc[0]["category"]

high_priority_products = demand_stock[demand_stock["replenishment_priority"] == "High"]
if len(high_priority_products) > 0:
    high_priority_category = high_priority_products["category"].value_counts().idxmax()
else:
    high_priority_category = "No high-priority products"

print("\n" + "=" * 70)
print("FINAL DARK STORE BUSINESS INSIGHTS")
print("=" * 70)
print("\n1. Top Revenue Category:", top_category)
print("2. Top Product by Quantity Sold:", top_product)
print("3. Top Store by Revenue:", top_store)
print("4. Most Used Payment Method:", top_payment)
print("5. Most Common Delivery Delay Reason:", top_delay_reason)
print("6. Category with Highest Stock Damage:", highest_damage_category)
print("7. Category with Most High-Priority Products:", high_priority_category)
print("8. Average Order Value:", round(average_order_value, 2))
print("9. Delivery Delay Rate:", round(delay_rate, 2), "%")
print("10. Overall Damage Rate:", round(overall_damage_rate, 2), "%")
print("11. Estimated Profit:", round(estimated_profit, 2))
print("12. Estimated Margin:", round(overall_margin, 2), "%")

# ---- Save EDA datasets ----
store_category.to_csv(p("store_category_analysis.csv"), index=False)
store_aov.to_csv(p("store_aov_analysis.csv"))
product_analysis.to_csv(p("product_price_quantity_analysis.csv"), index=False)
discount_analysis.to_csv(p("discount_analysis.csv"), index=False)
brand_performance.to_csv(p("brand_performance.csv"))
monthly_demand.to_csv(p("monthly_demand_analysis.csv"), index=False)
day_order.to_csv(p("day_of_week_analysis.csv"), index=False)
damage_category.to_csv(p("damage_category_analysis.csv"), index=False)
shelf_life_analysis.to_csv(p("shelf_life_analysis.csv"), index=False)
high_demand_low_shelf.to_csv(p("high_demand_low_shelf_products.csv"), index=False)
priority_pivot.to_csv(p("replenishment_priority_category.csv"))
store_delivery.to_csv(p("store_delivery_performance.csv"), index=False)

# NOTE: sales_data was saved again at the end of the original script, now with
# all the extra columns added in the EDA steps (profit, discount, month, ...).
# That final save is done in section 7 below.


# ============================================================
# 6. VALIDATION CHECKS
# ============================================================
print("\n=== VALIDATION ===")
print("Unmatched Products:", (~orders_items["product_id"].isin(products["product_id"])).sum())
print("Unmatched Orders:", (~orders_items["order_id"].isin(orders["order_id"])).sum())
print("Unmatched Deliveries:", (~orders["order_id"].isin(delivery["order_id"])).sum())

print("Missing Promised Time:", delivery["promised_time"].isnull().sum())
print("Missing Actual Time:", delivery["actual_time"].isnull().sum())
print("Missing Delay Minutes:", delivery["delivery_delay_minutes"].isnull().sum())
print(delivery["delay_status"].value_counts(dropna=False))

print("\nOriginal Delivery Status (orders table):")
print(orders["delivery_status"].value_counts())
print("\nCalculated Delivery Status:")
print(delivery["delay_status"].value_counts())
print("\nNegative Delivery Time Records:")
print(
    delivery[delivery["delivery_time_minutes"] < 0][["order_id", "delivery_time_minutes"]]
)

print("\nDistance Statistics:")
print(delivery["distance_km"].describe())
print("\nTotal Delivery Partners:", delivery["delivery_partner_id"].nunique())
print("Orders Per Partner (distribution):")
print(
    delivery.groupby("delivery_partner_id")["order_id"].nunique().value_counts()
)

# Revenue check: order_total vs sum of item revenue
item_revenue = orders_items.groupby("order_id")["item_revenue"].sum()
order_revenue = orders.set_index("order_id")["order_total"]
revenue_check = pd.concat([item_revenue, order_revenue], axis=1)
revenue_check.columns = ["item_revenue", "order_total"]
revenue_check["difference"] = revenue_check["order_total"] - revenue_check["item_revenue"]

print("\nTotal Difference:", revenue_check["difference"].sum())
print("Orders With Revenue Difference:", (revenue_check["difference"].abs() > 0.01).sum())


# ============================================================
# 7. FINAL ANALYSIS DATASETS
# ============================================================
order_level = (
    sales_data.groupby(["order_id", "customer_id", "order_date", "payment_method"])
    .agg(order_revenue=("item_revenue", "sum"), total_items=("quantity", "sum"))
    .reset_index()
)
print("\nOrder-Level Dataset:", order_level.shape)

delivery_analysis = delivery.copy()
delivery_analysis["delivery_delay_minutes"] = (
    delivery_analysis["actual_time"] - delivery_analysis["promised_time"]
).dt.total_seconds() / 60
delivery_analysis["delay_status"] = np.select(
    [
        delivery_analysis["delivery_delay_minutes"].isna(),
        delivery_analysis["delivery_delay_minutes"] > 0,
    ],
    ["Unknown", "Delayed"],
    default="On Time",
)
print("\nDelivery Status (final):")
print(delivery_analysis["delay_status"].value_counts())

inventory_analysis = (
    inventory.groupby("product_id")
    .agg(
        total_stock_received=("stock_received", "sum"),
        total_damaged_stock=("damaged_stock", "sum"),
    )
    .reset_index()
)
inventory_analysis["damage_rate"] = np.where(
    inventory_analysis["total_stock_received"] > 0,
    inventory_analysis["total_damaged_stock"]
    / inventory_analysis["total_stock_received"]
    * 100,
    np.nan,
)

order_level.to_csv(p("final_order_analysis.csv"), index=False)
delivery_analysis.to_csv(p("final_delivery_analysis.csv"), index=False)
inventory_analysis.to_csv(p("inventory_analysis.csv"), index=False)
inventory_analysis.to_csv(p("final_inventory_analysis.csv"), index=False)
delivery_analysis.to_csv(p("delivery_analysis.csv"), index=False)
sales_data.to_csv(p("final_sales_analysis.csv"), index=False)
# The original script also re-saved dark_store_cleaned_data.csv after the
# inventory merge; sales_data at that point had no EDA columns yet, so it is
# saved earlier in section 4 (before EDA columns were added).

# Same as the original's last step: clear delay reasons on "On Time" rows in
# the delivery table and save it to the *current working folder*.
delivery.loc[delivery["delivery_status"] == "On Time", "reasons_if_delayed"] = None
delivery.to_csv("final_delivery_analysis.csv", index=False)

print("\nAll final datasets saved successfully!")
