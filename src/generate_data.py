"""生成模拟电商交易数据，模拟真实电商的分布特征。

业务假设来源：
- 退货率5%：服装电商行业平均退货率约15-30%，综合品类电商约5-8%，取下限
- 客户购买频次服从对数正态：头部20%客户贡献80%收入是电商行业共识（帕累托法则）
- 季节性：Q4（双11/双12/圣诞）是电商旺季，Q2偏淡
- 客户流失：年化流失率约30-40%是电商行业中位数，模拟为部分客户年中停止购买
"""
import os
import numpy as np
import pandas as pd

SEED = 42
NUM_CUSTOMERS = 5000
NUM_PRODUCTS = 800
DATE_START = "2024-01-01"
DATE_END = "2024-12-31"
RETURN_RATE = 0.05
MISSING_RATE = 0.03
CHURN_RATE = 0.30

COUNTRIES = ["中国", "美国", "英国", "日本", "德国", "法国", "韩国", "澳大利亚", "加拿大"]
COUNTRY_PROBS = [0.55, 0.12, 0.08, 0.07, 0.05, 0.04, 0.04, 0.03, 0.02]

CATEGORIES = [
    "手机数码", "服装鞋帽", "美妆个护", "食品饮料", "家居家装",
    "母婴用品", "运动户外", "图书文具", "家用电器", "箱包配饰",
]

CATEGORY_PRICE_RANGE = {
    "手机数码": (50, 5000), "服装鞋帽": (30, 800), "美妆个护": (20, 600),
    "食品饮料": (5, 200), "家居家装": (15, 3000), "母婴用品": (20, 500),
    "运动户外": (30, 1500), "图书文具": (5, 150), "家用电器": (100, 8000),
    "箱包配饰": (50, 2000),
}

MONTHLY_SEASONALITY = {
    1: 0.9, 2: 0.7, 3: 0.85, 4: 0.8, 5: 0.85, 6: 0.95,
    7: 0.8, 8: 0.85, 9: 0.95, 10: 1.05, 11: 1.5, 12: 1.3,
}


def main():
    rng = np.random.default_rng(SEED)

    print("生成客户数据...")
    customer_ids = np.array([f"C{i:05d}" for i in range(NUM_CUSTOMERS)])
    customer_countries = rng.choice(COUNTRIES, size=NUM_CUSTOMERS, p=COUNTRY_PROBS)
    base_freq = rng.lognormal(mean=1.2, sigma=0.8, size=NUM_CUSTOMERS)
    base_freq = np.clip(base_freq, 1, 80).astype(int)

    churn_mask = rng.random(NUM_CUSTOMERS) < CHURN_RATE
    churn_month = rng.integers(3, 11, size=NUM_CUSTOMERS)

    late_start_mask = rng.random(NUM_CUSTOMERS) < 0.15
    start_month = np.where(late_start_mask, rng.integers(6, 11, size=NUM_CUSTOMERS), 1)

    print("生成商品数据...")
    product_categories = rng.choice(CATEGORIES, size=NUM_PRODUCTS)
    product_base_prices = np.array([
        round(rng.uniform(*CATEGORY_PRICE_RANGE[cat]), 2)
        for cat in product_categories
    ])

    print("生成交易记录...")
    records = []
    start_date = pd.Timestamp(DATE_START)

    for cust_idx in range(NUM_CUSTOMERS):
        n_orders = base_freq[cust_idx]
        cust_start = pd.Timestamp(f"2024-{start_month[cust_idx]:02d}-01")
        if churn_mask[cust_idx]:
            cust_end = pd.Timestamp(f"2024-{churn_month[cust_idx]:02d}-28")
        else:
            cust_end = pd.Timestamp(DATE_END)

        if cust_start >= cust_end:
            continue

        active_days = (cust_end - cust_start).days
        if active_days <= 0:
            continue

        day_offsets = rng.integers(0, active_days, size=n_orders)
        order_dates = cust_start + pd.to_timedelta(day_offsets, unit="D")

        seasonal_keep = []
        for dt in order_dates:
            month_factor = MONTHLY_SEASONALITY.get(dt.month, 1.0)
            if rng.random() < month_factor / 1.5:
                seasonal_keep.append(dt)

        if not seasonal_keep:
            seasonal_keep = [order_dates[0]]

        for dt in seasonal_keep:
            n_items = rng.choice([1, 1, 1, 2, 2, 3])
            prod_indices = rng.integers(0, NUM_PRODUCTS, size=n_items)
            for pidx in prod_indices:
                qty = int(rng.choice([1, 1, 1, 2, 2, 3, 4, 5]))
                price_jitter = rng.uniform(0.7, 1.4)
                records.append({
                    "invoice_no": None,
                    "product_id": f"P{pidx:04d}",
                    "category": product_categories[pidx],
                    "quantity": qty,
                    "invoice_date": dt,
                    "unit_price": round(product_base_prices[pidx] * price_jitter, 2),
                    "customer_id": customer_ids[cust_idx],
                    "country": customer_countries[cust_idx],
                })

    df = pd.DataFrame(records)
    df = df.sort_values(["customer_id", "invoice_date"]).reset_index(drop=True)

    inv_counter = 100000
    invoice_nos = []
    prev_key = None
    for _, row in df.iterrows():
        key = (row["customer_id"], row["invoice_date"])
        if key != prev_key:
            inv_counter += 1
            prev_key = key
        invoice_nos.append(f"INV{inv_counter}")
    df["invoice_no"] = invoice_nos

    print(f"  原始记录数: {len(df):,}")

    print("注入退货记录...")
    n_returns = int(len(df) * RETURN_RATE)
    return_idx = rng.choice(df.index, size=n_returns, replace=False)
    returns = df.loc[return_idx].copy()
    returns["quantity"] = -returns["quantity"].abs()
    returns["invoice_no"] = "C" + returns["invoice_no"].str[3:]
    returns["invoice_date"] = returns["invoice_date"] + pd.to_timedelta(
        rng.integers(1, 30, size=n_returns), unit="D"
    )
    df = pd.concat([df, returns], ignore_index=True)

    print("注入缺失值...")
    n_missing = int(len(df) * MISSING_RATE)
    cols_to_null = ["customer_id", "unit_price", "quantity"]
    missing_rows = rng.integers(0, len(df), size=n_missing)
    missing_cols = rng.choice(cols_to_null, size=n_missing)
    for r, c in zip(missing_rows, missing_cols):
        df.at[r, c] = np.nan

    df = df.sort_values("invoice_date").reset_index(drop=True)

    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "raw")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "transactions.csv")
    df.to_csv(output_path, index=False, encoding="utf-8-sig")

    print(f"\n数据生成完成:")
    print(f"  总记录数: {len(df):,}")
    print(f"  客户数: {df['customer_id'].dropna().nunique():,}")
    print(f"  退货记录: {(df['quantity'] < 0).sum():,}")
    print(f"  缺失值记录: {df.isnull().any(axis=1).sum():,}")
    print(f"  流失客户: {churn_mask.sum()}")
    print(f"  年中加入客户: {late_start_mask.sum()}")
    print(f"  日期范围: {df['invoice_date'].min()} ~ {df['invoice_date'].max()}")
    print(f"  保存到: {output_path}")


if __name__ == "__main__":
    main()
