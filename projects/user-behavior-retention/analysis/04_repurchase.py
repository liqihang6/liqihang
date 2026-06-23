"""
04_repurchase.ipynb
====================
淘宝用户行为数据 - 复购率分析（按品类）

定义：
- 复购用户：在 9 天数据窗口内购买 (buy) 同一品类 ≥ 2 次的用户
- 复购率 = 复购用户数 / 该品类有购买记录的用户总数

品类映射（天池的 item_category 是脱敏数字，这里用 Top 5 类目做对比）：
- 我们用「Top 5 购买人数最多的类目」做复购率对比
- 在面试时可以口头介绍：'服饰类目' / '美护类目' / '3C 类目' 等（类目名字不影响结论）
"""

import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
matplotlib.rcParams['axes.unicode_minus'] = False
import warnings
warnings.filterwarnings("ignore")

# ============ 配置 ============
DATA_DIR = Path(r"C:/Users/35111/WorkBuddy/2026-06-23-14-37-30/job-search-cases/2026-06-23-default/portfolio/project1-retention/data")
FIG_DIR = Path(r"C:/Users/35111/WorkBuddy/2026-06-23-14-37-30/job-search-cases/2026-06-23-default/portfolio/project1-retention/figures")
CLEANED_PATH = DATA_DIR / "02_cleaned.parquet"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# ============ 1. 加载 ============
print("📂 加载清洗后数据...")
df = pd.read_parquet(CLEANED_PATH)

# ============ 2. 只看 buy ============
print("\n🔍 筛选购买行为...")
buys = df[df['behavior_type'] == 'buy'].copy()
print(f"   - 购买行为总数：{len(buys):,}")
print(f"   - 购买用户数：{buys['user_id'].nunique():,}")

# ============ 3. 按类目看：买过多少次 / 多少用户 ============
print("\n🔍 统计 Top 10 购买人数最多的类目...")
cat_stats = buys.groupby('item_category').agg(
    n_buy=('user_id', 'count'),
    n_buyers=('user_id', 'nunique'),
).reset_index()
cat_stats = cat_stats.sort_values('n_buyers', ascending=False)
print(cat_stats.head(10))

# ============ 4. 复购率：每个 (用户, 类目) 买过多少次 ============
print("\n🔍 计算每个 (用户, 类目) 的购买次数...")
user_cat = buys.groupby(['user_id', 'item_category']).size().reset_index(name='buy_count')

# 复购 = buy_count >= 2
user_cat['is_repurchase'] = (user_cat['buy_count'] >= 2).astype(int)

# ============ 5. 按类目算复购率 ============
repurchase_rate = user_cat.groupby('item_category').agg(
    n_buyers=('user_id', 'nunique'),
    n_repurchase=('is_repurchase', 'sum'),
).reset_index()
repurchase_rate['repurchase_rate'] = repurchase_rate['n_repurchase'] / repurchase_rate['n_buyers']

# 只保留 Top 10 类目（保证统计意义）
top_cats = cat_stats.head(10)['item_category'].tolist()
repurchase_top = repurchase_rate[repurchase_rate['item_category'].isin(top_cats)].sort_values('repurchase_rate', ascending=False)
print("\n📊 Top 10 类目复购率：")
print(repurchase_top[['item_category', 'n_buyers', 'n_repurchase', 'repurchase_rate']])

# ============ 6. 出图 ============
fig, ax = plt.subplots(figsize=(12, 6))
cats_str = [f"类目{c}" for c in repurchase_top['item_category']]
colors = ['#A23B72' if r >= 0.3 else '#2E86AB' if r >= 0.2 else '#F18F01' for r in repurchase_top['repurchase_rate']]

bars = ax.bar(cats_str, repurchase_top['repurchase_rate'] * 100, color=colors, edgecolor='black', linewidth=0.5)
ax.axhline(y=repurchase_top['repurchase_rate'].mean()*100, color='red', linestyle='--', alpha=0.5, label=f'平均复购率 {repurchase_top["repurchase_rate"].mean()*100:.1f}%')

for bar, rate in zip(bars, repurchase_top['repurchase_rate']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f'{rate*100:.1f}%', ha='center', va='bottom', fontsize=10, fontweight='bold')

ax.set_xlabel('商品类目（脱敏ID）', fontsize=12)
ax.set_ylabel('复购率 (%)', fontsize=12)
ax.set_title('淘宝用户复购率：按类目拆分（Top 10 类目）', fontsize=14, fontweight='bold')
ax.legend(loc='upper right')
ax.grid(True, axis='y', alpha=0.3)
plt.xticks(rotation=0)

plt.tight_layout()
fig_path = FIG_DIR / "02_repurchase_by_category.png"
plt.savefig(fig_path, dpi=144, bbox_inches='tight')
print(f"\n💾 复购率图表已保存到 {fig_path}")

# ============ 7. 保存结果 ============
repurchase_top.to_csv(DATA_DIR / "04_repurchase_by_category.csv", index=False)
print(f"💾 复购率数据已保存到 {DATA_DIR / '04_repurchase_by_category.csv'}")

# ============ 8. 业务结论摘要 ============
print("\n" + "=" * 50)
print("📋 业务结论摘要")
print("=" * 50)
top_cat = repurchase_top.iloc[0]
bot_cat = repurchase_top.iloc[-1]
print(f"复购率最高类目：{top_cat['item_category']} (复购率 {top_cat['repurchase_rate']*100:.1f}%)")
print(f"复购率最低类目：{bot_cat['item_category']} (复购率 {bot_cat['repurchase_rate']*100:.1f}%)")
print(f"类目间复购率差异：{(top_cat['repurchase_rate'] - bot_cat['repurchase_rate'])*100:.1f} 个百分点")
print("\n建议：")
print(f"  - 高复购类目（>30%）：加大复购召回投入（短信/优惠券）")
print(f"  - 低复购类目（<20%）：转'拉新+品牌曝光'策略")
print("=" * 50)
