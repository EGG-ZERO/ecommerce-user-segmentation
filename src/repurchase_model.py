"""复购预测模型：Logistic Regression + Random Forest对比。"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, roc_auc_score, classification_report,
    confusion_matrix, roc_curve,
)


FEATURE_COLS = [
    "recency", "frequency", "monetary", "avg_order_value",
    "total_quantity", "num_categories", "customer_tenure_days",
    "purchase_intensity", "active_months", "is_recent_active",
    "r_score", "f_score", "m_score",
]

FEATURE_NAMES_CN = {
    "recency": "最近购买距今(天)",
    "frequency": "购买频次",
    "monetary": "总消费金额",
    "avg_order_value": "平均客单价",
    "total_quantity": "总购买件数",
    "num_categories": "购买品类数",
    "customer_tenure_days": "客龄(天)",
    "active_months": "活跃月数",
    "is_recent_active": "近60天活跃",
    "purchase_intensity": "月购买强度",
    "r_score": "R评分",
    "f_score": "F评分",
    "m_score": "M评分",
}


def load_data():
    data_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "data", "processed", "customer_rfm.csv"
    )
    df = pd.read_csv(data_path, encoding="utf-8-sig")
    print(f"加载数据: {len(df):,} 条, 复购率: {df['repurchased'].mean():.1%}")
    return df


def prepare_features(df):
    X = df[FEATURE_COLS].copy()
    y = df["repurchased"].copy()
    X = X.fillna(0)
    return X, y


def train_and_evaluate(X_train, X_test, y_train, y_test):
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    lr = LogisticRegression(max_iter=1000, random_state=42)
    lr.fit(X_train_scaled, y_train)
    lr_pred = lr.predict(X_test_scaled)
    lr_proba = lr.predict_proba(X_test_scaled)[:, 1]

    rf = RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42)
    rf.fit(X_train, y_train)
    rf_pred = rf.predict(X_test)
    rf_proba = rf.predict_proba(X_test)[:, 1]

    results = {
        "lr": {
            "model": lr, "scaler": scaler,
            "pred": lr_pred, "proba": lr_proba,
            "accuracy": accuracy_score(y_test, lr_pred),
            "auc": roc_auc_score(y_test, lr_proba),
            "report": classification_report(y_test, lr_pred, output_dict=True),
            "cm": confusion_matrix(y_test, lr_pred),
            "coef": pd.Series(lr.coef_[0], index=FEATURE_COLS).sort_values(ascending=False),
        },
        "rf": {
            "model": rf,
            "pred": rf_pred, "proba": rf_proba,
            "accuracy": accuracy_score(y_test, rf_pred),
            "auc": roc_auc_score(y_test, rf_proba),
            "report": classification_report(y_test, rf_pred, output_dict=True),
            "cm": confusion_matrix(y_test, rf_pred),
            "importance": pd.Series(rf.feature_importances_, index=FEATURE_COLS).sort_values(ascending=False),
        },
    }
    return results


def plot_model_comparison(results, y_test, output_dir):
    fig, axes = plt.subplots(2, 2, figsize=(14, 12))

    # ROC曲线
    ax = axes[0][0]
    for name, label in [("lr", "Logistic Regression"), ("rf", "Random Forest")]:
        fpr, tpr, _ = roc_curve(y_test, results[name]["proba"])
        ax.plot(fpr, tpr, label=f"{label} (AUC={results[name]['auc']:.3f})")
    ax.plot([0, 1], [0, 1], "k--", alpha=0.3)
    ax.set_xlabel("False Positive Rate", fontsize=11)
    ax.set_ylabel("True Positive Rate", fontsize=11)
    ax.set_title("ROC曲线对比", fontsize=13, fontweight="bold")
    ax.legend(fontsize=10)

    # 混淆矩阵 - LR
    ax = axes[0][1]
    sns.heatmap(results["lr"]["cm"], annot=True, fmt="d", cmap="Blues", ax=ax,
                xticklabels=["未复购", "复购"], yticklabels=["未复购", "复购"])
    ax.set_xlabel("预测", fontsize=11)
    ax.set_ylabel("实际", fontsize=11)
    ax.set_title(f"Logistic Regression混淆矩阵\nAcc={results['lr']['accuracy']:.3f}", fontsize=12, fontweight="bold")

    # 特征重要性 - LR系数
    ax = axes[1][0]
    coef = results["lr"]["coef"]
    colors = ["#e74c3c" if v > 0 else "#3498db" for v in coef.values]
    renamed = [FEATURE_NAMES_CN.get(f, f) for f in coef.index]
    ax.barh(renamed, coef.values, color=colors)
    ax.set_xlabel("系数值", fontsize=11)
    ax.set_title("LR特征系数（正=促进复购）", fontsize=12, fontweight="bold")
    ax.axvline(x=0, color="black", linewidth=0.5)

    # 特征重要性 - RF
    ax = axes[1][1]
    imp = results["rf"]["importance"]
    renamed = [FEATURE_NAMES_CN.get(f, f) for f in imp.index]
    ax.barh(renamed, imp.values, color="#2ecc71")
    ax.set_xlabel("重要性", fontsize=11)
    ax.set_title("Random Forest特征重要性", fontsize=12, fontweight="bold")

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "model_comparison.png"), dpi=150, bbox_inches="tight")
    plt.close()


def plot_roi_simulation(results, y_test, output_dir):
    """模拟精准发券 vs 全量发券的ROI差异。"""
    proba = results["lr"]["proba"]
    n_total = len(y_test)
    actual_repurchase = y_test.values

    coupon_cost = 20
    avg_revenue_per_repurchase = 200

    thresholds = np.arange(0.1, 0.95, 0.05)
    records = []
    for t in thresholds:
        targeted = proba >= t
        n_targeted = targeted.sum()
        n_hit = (targeted & (actual_repurchase == 1)).sum()

        cost = n_targeted * coupon_cost
        revenue = n_hit * avg_revenue_per_repurchase
        profit = revenue - cost
        precision = n_hit / n_targeted if n_targeted > 0 else 0
        coverage = n_hit / actual_repurchase.sum() if actual_repurchase.sum() > 0 else 0

        records.append({
            "threshold": round(t, 2),
            "targeted": n_targeted,
            "hit": n_hit,
            "precision": round(precision, 3),
            "coverage": round(coverage, 3),
            "cost": cost,
            "revenue": revenue,
            "profit": profit,
        })

    roi_df = pd.DataFrame(records)

    blanket_cost = n_total * coupon_cost
    blanket_revenue = actual_repurchase.sum() * avg_revenue_per_repurchase
    blanket_profit = blanket_revenue - blanket_cost

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    ax = axes[0]
    ax.plot(roi_df["threshold"], roi_df["precision"], "o-", label="精准率", color="#e74c3c")
    ax.plot(roi_df["threshold"], roi_df["coverage"], "s-", label="覆盖率", color="#3498db")
    ax.set_xlabel("概率阈值", fontsize=11)
    ax.set_ylabel("比率", fontsize=11)
    ax.set_title("精准率 vs 覆盖率", fontsize=13, fontweight="bold")
    ax.legend(fontsize=10)
    ax.grid(alpha=0.3)

    ax = axes[1]
    ax.bar(roi_df["threshold"].astype(str), roi_df["profit"], color="#2ecc71", alpha=0.7, label="精准发券利润")
    ax.axhline(y=blanket_profit, color="#e74c3c", linestyle="--", linewidth=2, label=f"全量发券利润({blanket_profit:,.0f})")
    ax.set_xlabel("概率阈值", fontsize=11)
    ax.set_ylabel("利润(元)", fontsize=11)
    ax.set_title("精准发券 vs 全量发券利润对比", fontsize=13, fontweight="bold")
    ax.legend(fontsize=10)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "roi_simulation.png"), dpi=150, bbox_inches="tight")
    plt.close()

    roi_df.to_csv(os.path.join(output_dir, "roi_simulation.csv"), index=False, encoding="utf-8-sig")
    return roi_df, blanket_profit


def main():
    df = load_data()
    X, y = prepare_features(df)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)
    print(f"训练集: {len(X_train):,}, 测试集: {len(X_test):,}")

    print("\n训练模型...")
    results = train_and_evaluate(X_train, X_test, y_train, y_test)

    print("\n" + "=" * 60)
    print("模型效果对比")
    print("=" * 60)
    for name, label in [("lr", "Logistic Regression"), ("rf", "Random Forest")]:
        r = results[name]
        print(f"\n{label}:")
        print(f"  准确率: {r['accuracy']:.3f}")
        print(f"  AUC:   {r['auc']:.3f}")
        print(f"  精确率(复购): {r['report']['1']['precision']:.3f}")
        print(f"  召回率(复购): {r['report']['1']['recall']:.3f}")

    print("\n\nLogistic Regression特征系数（绝对值Top5）:")
    coef = results["lr"]["coef"]
    for feat, val in coef.abs().sort_values(ascending=False).head(5).items():
        direction = "正向" if coef[feat] > 0 else "负向"
        print(f"  {FEATURE_NAMES_CN.get(feat, feat)}: {coef[feat]:.3f} ({direction})")

    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
    os.makedirs(output_dir, exist_ok=True)

    print("\n生成可视化...")
    plot_model_comparison(results, y_test, output_dir)

    print("模拟ROI...")
    roi_df, blanket_profit = plot_roi_simulation(results, y_test, output_dir)
    best_row = roi_df.loc[roi_df["profit"].idxmax()]
    print(f"\n  全量发券利润: {blanket_profit:,.0f}元")
    print(f"  最优阈值: {best_row['threshold']}")
    print(f"  精准发券利润: {best_row['profit']:,.0f}元")
    print(f"  节省成本: {(1 - best_row['targeted'] / len(y_test)) * 100:.0f}%的发券量")

    print(f"\n产出文件:")
    print(f"  模型对比图: {os.path.join(output_dir, 'model_comparison.png')}")
    print(f"  ROI模拟图: {os.path.join(output_dir, 'roi_simulation.png')}")
    print(f"  ROI数据: {os.path.join(output_dir, 'roi_simulation.csv')}")


if __name__ == "__main__":
    main()
