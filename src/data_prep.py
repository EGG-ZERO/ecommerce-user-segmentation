"""数据清洗和特征工程：从原始交易数据生成客户级特征表。

时间分割策略：
- 特征窗口: 2024-01-01 ~ 2024-11-30（用这段数据计算RFM等特征）
- 标签窗口: 2024-12-01 ~ 2024-12-31（用这段数据判断是否复购）
- 这样特征和标签没有时间重叠，模型不会出现数据泄露
"""
import os
import numpy as np
import pandas as pd

FEATURE_CUTOFF = pd.Timestamp("2024-12-01")
LABEL_END = pd.Timestamp("2024-12-31")


def load_raw_data():
    data_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "raw", "transactions.csv")
    df = pd.read_csv(data_path, parse_dates=["invoice_date"], encoding="utf-8-sig")
    print(f"原始数据: {len(df):,} 条记录")
    return df


def clean_data(df):
    n_before = len(df)
    df = df.dropna(subset=["customer_id"])
    print(f"  去除customer_id缺失: 删除 {n_before - len(df)} 条")

    df = df.dropna(subset=["quantity", "unit_price"])
    n_after_na = len(df)

    df = df[df["quantity"] > 0]
    df = df[df["unit_price"] > 0]
    print(f"  去除缺失值/退货/异常: 删除 {n_after_na - len(df)} 条")

    df["amount"] = df["quantity"] * df["unit_price"]
    outlier_threshold = df["amount"].quantile(0.999)
    df = df[df["amount"] <= outlier_threshold]

    print(f"清洗后: {len(df):,} 条记录, {df['customer_id'].nunique():,} 个客户")
    return df


def build_features(df):
    """只用特征窗口（< FEATURE_CUTOFF）的数据计算特征。"""
    feature_data = df[df["invoice_date"] < FEATURE_CUTOFF].copy()
    feature_customers = feature_data["customer_id"].unique()
    print(f"特征窗口客户数: {len(feature_customers):,}")

    customer_agg = feature_data.groupby("customer_id").agg(
        recency=("invoice_date", lambda x: (FEATURE_CUTOFF - x.max()).days),
        frequency=("invoice_no", "nunique"),
        monetary=("amount", "sum"),
        avg_order_value=("amount", "mean"),
        total_quantity=("quantity", "sum"),
        num_categories=("category", "nunique"),
        first_purchase_days=("invoice_date", lambda x: (FEATURE_CUTOFF - x.min()).days),
        last_purchase_date=("invoice_date", "max"),
        country=("country", "first"),
    ).reset_index()

    customer_agg["monetary"] = customer_agg["monetary"].round(2)
    customer_agg["avg_order_value"] = customer_agg["avg_order_value"].round(2)
    customer_agg["customer_tenure_days"] = customer_agg["first_purchase_days"]
    customer_agg["purchase_intensity"] = (
        customer_agg["frequency"] / (customer_agg["customer_tenure_days"] + 1) * 30
    ).round(4)

    month_counts = feature_data.groupby("customer_id")["invoice_date"].apply(
        lambda x: x.dt.month.nunique()
    ).reset_index()
    month_counts.columns = ["customer_id", "active_months"]
    customer_agg = customer_agg.merge(month_counts, on="customer_id", how="left")

    recent_60d = feature_data[feature_data["invoice_date"] >= FEATURE_CUTOFF - pd.Timedelta(days=60)]
    recent_active = set(recent_60d["customer_id"].unique())
    customer_agg["is_recent_active"] = customer_agg["customer_id"].isin(recent_active).astype(int)

    return customer_agg


def build_repurchase_label(df):
    """用标签窗口（>= FEATURE_CUTOFF）的购买行为作为复购标签。"""
    label_data = df[(df["invoice_date"] >= FEATURE_CUTOFF) & (df["invoice_date"] <= LABEL_END)]
    repurchased_set = set(label_data["customer_id"].unique())

    feature_data = df[df["invoice_date"] < FEATURE_CUTOFF]
    feature_customers = set(feature_data["customer_id"].unique())

    labels = pd.DataFrame({
        "customer_id": list(feature_customers),
        "repurchased": [1 if c in repurchased_set else 0 for c in feature_customers],
    })
    return labels


def export_to_sqlite(df, features):
    """将数据导入SQLite，展示SQL能力。"""
    import sqlite3
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "ecommerce.db")
    conn = sqlite3.connect(db_path)

    clean_transactions = df[df["invoice_date"] < FEATURE_CUTOFF].copy()
    clean_transactions["invoice_date"] = clean_transactions["invoice_date"].astype(str)
    clean_transactions.to_sql("transactions", conn, if_exists="replace", index=False)

    features_copy = features.copy()
    if "last_purchase_date" in features_copy.columns:
        features_copy["last_purchase_date"] = features_copy["last_purchase_date"].astype(str)
    features_copy.to_sql("customer_features", conn, if_exists="replace", index=False)

    print(f"\nSQL验证查询:")

    print("\n  -- 各品类月度销售额TOP5")
    query1 = """
    SELECT category,
           strftime('%Y-%m', invoice_date) AS month,
           ROUND(SUM(quantity * unit_price), 2) AS revenue
    FROM transactions
    GROUP BY category, month
    ORDER BY revenue DESC
    LIMIT 5
    """
    result1 = pd.read_sql(query1, conn)
    for _, row in result1.iterrows():
        print(f"     {row['category']} | {row['month']} | {row['revenue']:,.0f}")

    print("\n  -- RFM各分位客户的平均消费")
    query2 = """
    SELECT CASE
               WHEN monetary > (SELECT monetary FROM customer_features ORDER BY monetary DESC LIMIT 1 OFFSET
                   (SELECT COUNT(*) / 5 FROM customer_features)) THEN 'Top 20%'
               WHEN monetary > (SELECT monetary FROM customer_features ORDER BY monetary DESC LIMIT 1 OFFSET
                   (SELECT COUNT(*) * 2 / 5 FROM customer_features)) THEN 'Top 40%'
               ELSE 'Bottom 60%'
           END AS tier,
           COUNT(*) AS n_customers,
           ROUND(AVG(monetary), 0) AS avg_monetary,
           ROUND(AVG(frequency), 1) AS avg_frequency
    FROM customer_features
    GROUP BY tier
    """
    result2 = pd.read_sql(query2, conn)
    for _, row in result2.iterrows():
        print(f"     {row['tier']} | {int(row['n_customers'])}人 | 均消费{row['avg_monetary']:,.0f} | 均频次{row['avg_frequency']}")

    conn.close()
    print(f"\n  SQLite数据库: {db_path}")


def main():
    df = load_raw_data()
    df = clean_data(df)

    print(f"\n时间分割:")
    print(f"  特征窗口: {df['invoice_date'].min().date()} ~ {(FEATURE_CUTOFF - pd.Timedelta(days=1)).date()}")
    print(f"  标签窗口: {FEATURE_CUTOFF.date()} ~ {LABEL_END.date()}")

    print("\n构建客户特征（仅用特征窗口数据）...")
    features = build_features(df)

    print("构建复购标签（标签窗口）...")
    labels = build_repurchase_label(df)

    result = features.merge(labels, on="customer_id", how="left")
    result["repurchased"] = result["repurchased"].fillna(0).astype(int)

    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "processed")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "customer_features.csv")
    result.to_csv(output_path, index=False, encoding="utf-8-sig")

    print(f"\n特征工程完成:")
    print(f"  客户数: {len(result):,}")
    print(f"  特征数: {len(result.columns)}")
    print(f"  复购率: {result['repurchased'].mean():.1%}")
    print(f"  R均值: {result['recency'].mean():.0f}天")
    print(f"  F均值: {result['frequency'].mean():.1f}次")
    print(f"  M均值: {result['monetary'].mean():.0f}元")

    export_to_sqlite(df, result)

    print(f"\n  特征CSV: {output_path}")


if __name__ == "__main__":
    main()
