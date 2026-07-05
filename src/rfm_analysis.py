"""RFM用户分层分析：打分、分群、画像、运营策略建议。"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
import seaborn as sns


SEGMENT_RULES = {
    "冠军用户": {"r": (4, 5), "f": (4, 5), "m": (4, 5)},
    "忠诚用户": {"r": (3, 5), "f": (3, 5), "m": (3, 5)},
    "潜力用户": {"r": (3, 5), "f": (1, 3), "m": (1, 3)},
    "新用户":   {"r": (4, 5), "f": (1, 1), "m": (1, 5)},
    "沉睡用户": {"r": (2, 3), "f": (2, 5), "m": (2, 5)},
    "流失风险": {"r": (1, 2), "f": (3, 5), "m": (3, 5)},
    "已流失":   {"r": (1, 2), "f": (1, 2), "m": (1, 5)},
}

STRATEGY = {
    "冠军用户": "专属VIP权益、新品优先试用、生日礼遇、社群KOC培养",
    "忠诚用户": "会员积分加倍、交叉推荐高毛利品类、满减券提升客单价",
    "潜力用户": "品类推荐扩展购买面、限时折扣刺激复购频次",
    "新用户":   "新客礼包、首单好评返现、引导关注店铺/加购物车",
    "沉睡用户": "唤醒短信/push、专属回归优惠券、热销品推荐",
    "流失风险": "高面额回归券、电话回访VIP客户、流失原因调研",
    "已流失":   "低成本触达（短信/邮件）、大促节点集中唤醒、控制唤醒预算",
    "其他":     "观察期用户，按近期行为变化动态归类，暂不做专项投入",
}


def assign_rfm_scores(df):
    df = df.copy()
    df["r_score"] = pd.qcut(df["recency"], q=5, labels=[5, 4, 3, 2, 1]).astype(int)
    df["f_score"] = pd.qcut(df["frequency"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    df["m_score"] = pd.qcut(df["monetary"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    df["rfm_label"] = df["r_score"].astype(str) + df["f_score"].astype(str) + df["m_score"].astype(str)
    return df


def assign_segment(row):
    r, f, m = row["r_score"], row["f_score"], row["m_score"]
    for seg_name, rules in SEGMENT_RULES.items():
        r_range = rules["r"]
        f_range = rules["f"]
        m_range = rules["m"]
        if r_range[0] <= r <= r_range[1] and f_range[0] <= f <= f_range[1] and m_range[0] <= m <= m_range[1]:
            return seg_name
    return "其他"


def build_segment_profile(df):
    profiles = df.groupby("segment").agg(
        客户数=("customer_id", "count"),
        平均R=("recency", "mean"),
        平均F=("frequency", "mean"),
        平均M=("monetary", "mean"),
        平均客单价=("avg_order_value", "mean"),
        复购率=("repurchased", "mean"),
    ).round(1)
    profiles["占比"] = (profiles["客户数"] / profiles["客户数"].sum() * 100).round(1)
    profiles["运营策略"] = profiles.index.map(STRATEGY)
    profiles = profiles.sort_values("平均M", ascending=False)
    return profiles


def plot_segment_distribution(df, output_dir):
    seg_counts = df["segment"].value_counts()
    colors = sns.color_palette("Set2", len(seg_counts))

    fig, axes = plt.subplots(1, 2, figsize=(16, 7))

    axes[0].pie(
        seg_counts.values, labels=seg_counts.index, autopct="%1.1f%%",
        colors=colors, startangle=90, textprops={"fontsize": 11},
    )
    axes[0].set_title("用户分群分布", fontsize=14, fontweight="bold")

    seg_monetary = df.groupby("segment")["monetary"].sum().reindex(seg_counts.index)
    axes[1].pie(
        seg_monetary.values, labels=seg_monetary.index, autopct="%1.1f%%",
        colors=colors, startangle=90, textprops={"fontsize": 11},
    )
    axes[1].set_title("各分群消费金额占比", fontsize=14, fontweight="bold")

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "segment_distribution.png"), dpi=150, bbox_inches="tight")
    plt.close()


def plot_rfm_scatter(df, output_dir):
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    segments = df["segment"].unique()
    colors = dict(zip(segments, sns.color_palette("Set2", len(segments))))

    for seg in segments:
        mask = df["segment"] == seg
        axes[0].scatter(df.loc[mask, "recency"], df.loc[mask, "frequency"],
                        alpha=0.4, s=15, c=[colors[seg]], label=seg)
    axes[0].set_xlabel("Recency (天)", fontsize=12)
    axes[0].set_ylabel("Frequency (次)", fontsize=12)
    axes[0].set_title("R vs F", fontsize=13, fontweight="bold")
    axes[0].legend(fontsize=8, loc="upper right")

    for seg in segments:
        mask = df["segment"] == seg
        axes[1].scatter(df.loc[mask, "frequency"], df.loc[mask, "monetary"],
                        alpha=0.4, s=15, c=[colors[seg]], label=seg)
    axes[1].set_xlabel("Frequency (次)", fontsize=12)
    axes[1].set_ylabel("Monetary (元)", fontsize=12)
    axes[1].set_title("F vs M", fontsize=13, fontweight="bold")

    for seg in segments:
        mask = df["segment"] == seg
        axes[2].scatter(df.loc[mask, "recency"], df.loc[mask, "monetary"],
                        alpha=0.4, s=15, c=[colors[seg]], label=seg)
    axes[2].set_xlabel("Recency (天)", fontsize=12)
    axes[2].set_ylabel("Monetary (元)", fontsize=12)
    axes[2].set_title("R vs M", fontsize=13, fontweight="bold")

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "rfm_scatter.png"), dpi=150, bbox_inches="tight")
    plt.close()


def plot_segment_radar(df, output_dir):
    seg_means = df.groupby("segment")[["r_score", "f_score", "m_score"]].mean()
    categories = ["R (近期活跃)", "F (购买频次)", "M (消费金额)"]
    n_cats = len(categories)
    angles = np.linspace(0, 2 * np.pi, n_cats, endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    colors = sns.color_palette("Set2", len(seg_means))

    for i, (seg, row) in enumerate(seg_means.iterrows()):
        values = row.tolist() + [row.iloc[0]]
        ax.plot(angles, values, "o-", linewidth=2, label=seg, color=colors[i])
        ax.fill(angles, values, alpha=0.1, color=colors[i])

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=11)
    ax.set_ylim(0, 5)
    ax.set_title("各分群RFM雷达图", fontsize=14, fontweight="bold", pad=20)
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1), fontsize=9)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "rfm_radar.png"), dpi=150, bbox_inches="tight")
    plt.close()


def main():
    data_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "processed", "customer_features.csv")
    df = pd.read_csv(data_path, encoding="utf-8-sig")
    print(f"加载客户数据: {len(df):,} 条")

    print("计算RFM评分...")
    df = assign_rfm_scores(df)

    print("分配用户分群...")
    df["segment"] = df.apply(assign_segment, axis=1)

    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
    os.makedirs(output_dir, exist_ok=True)

    print("生成分群画像...")
    profiles = build_segment_profile(df)
    print("\n" + "=" * 80)
    print("用户分群画像")
    print("=" * 80)
    for seg, row in profiles.iterrows():
        print(f"\n【{seg}】 {int(row['客户数'])}人 ({row['占比']}%)")
        print(f"  R={row['平均R']:.0f}天  F={row['平均F']:.1f}次  M={row['平均M']:,.0f}元")
        print(f"  复购率: {row['复购率']:.1%}")
        print(f"  策略: {row['运营策略']}")

    profiles.to_csv(os.path.join(output_dir, "segment_profiles.csv"), encoding="utf-8-sig")

    print("\n生成可视化图表...")
    plot_segment_distribution(df, output_dir)
    plot_rfm_scatter(df, output_dir)
    plot_segment_radar(df, output_dir)

    processed_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "processed", "customer_rfm.csv")
    df.to_csv(processed_path, index=False, encoding="utf-8-sig")

    print(f"\n分析完成，产出文件:")
    print(f"  分群画像: {os.path.join(output_dir, 'segment_profiles.csv')}")
    print(f"  分群分布图: {os.path.join(output_dir, 'segment_distribution.png')}")
    print(f"  RFM散点图: {os.path.join(output_dir, 'rfm_scatter.png')}")
    print(f"  雷达图: {os.path.join(output_dir, 'rfm_radar.png')}")
    print(f"  客户RFM数据: {processed_path}")


if __name__ == "__main__":
    main()
