"""
03_retention.ipynb
==================
淘宝用户行为数据 - 用户留存率分析

定义：
- 留存：在 T 日有过行为（pv/fav/cart/buy 任一）的用户，在 T+1/T+3/T+7 日还回来
- 留存率 = 第 N 日留存用户数 / T 日新用户数

方法：
- 取每个用户的「首次行为日」作为 D0
- 统计 D0+D 日还有行为的用户数
- 留存率 = 该用户数 / 首次行为用户总数
"""

import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']  # 中文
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
print(f"   - {len(df):,} 行")

# ============ 2. 找每个用户的「首次行为日」 ============
print("\n🔍 计算每个用户的首次行为日（D0）...")
first_action = df.groupby('user_id')['date'].min().reset_index()
first_action.columns = ['user_id', 'd0']
print(f"   - 独立用户数：{len(first_action):,}")

# ============ 3. 合并到原始数据 ============
print("\n🔍 合并 D0 到每条记录...")
df_merged = df.merge(first_action, on='user_id', how='left')
df_merged['d_offset'] = (pd.to_datetime(df_merged['date']) - pd.to_datetime(df_merged['d0'])).dt.days

# ============ 4. 留存率 = 在 D+offset 仍有行为的用户数 / D0 时的用户数 ============
print("\n📊 计算留存率...")
# 每个 (D0, offset) 上有过行为的用户数
cohort = df_merged.groupby(['d0', 'd_offset'])['user_id'].nunique().reset_index()
cohort.columns = ['d0', 'offset', 'n_users']

# 计算每个 D0 cohort 的初始用户数
cohort_size = first_action.groupby('d0').size().reset_index()
cohort_size.columns = ['d0', 'size']

# 合并并算留存率
cohort = cohort.merge(cohort_size, on='d0')
cohort['retention'] = cohort['n_users'] / cohort['size']

# ============ 5. 按 offset 聚合平均留存率 ============
avg_retention = cohort.groupby('offset')['retention'].mean().reset_index()
avg_retention.columns = ['day_offset', 'avg_retention']
print("\n📈 平均留存率（所有 D0 cohort 平均）：")
print(avg_retention.head(10))

# ============ 6. 提取关键节点 ============
key_days = [0, 1, 3, 7, 9]  # 9 天数据最多到 D+9
key_retention = avg_retention[avg_retention['day_offset'].isin(key_days)]
print("\n🔑 关键节点留存率：")
for _, row in key_retention.iterrows():
    print(f"   D+{int(row['day_offset']):>2} 日留存率：{row['avg_retention']*100:.2f}%")

# ============ 7. 出图 ============
fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(avg_retention['day_offset'], avg_retention['avg_retention'] * 100, marker='o', linewidth=2, color='#2E86AB')
ax.fill_between(avg_retention['day_offset'], avg_retention['avg_retention'] * 100, alpha=0.2, color='#2E86AB')
ax.set_xlabel('D+ 天数（自首次行为日）', fontsize=12)
ax.set_ylabel('留存率 (%)', fontsize=12)
ax.set_title('淘宝用户留存曲线（基于阿里云天池数据）', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)
ax.set_xticks(key_days)

# 标注关键点
for _, row in key_retention.iterrows():
    ax.annotate(f"{row['avg_retention']*100:.1f}%",
                xy=(row['day_offset'], row['avg_retention']*100),
                xytext=(5, 8), textcoords='offset points',
                fontsize=10, fontweight='bold', color='#A23B72')

plt.tight_layout()
fig_path = FIG_DIR / "01_retention_curve.png"
plt.savefig(fig_path, dpi=144, bbox_inches='tight')
print(f"\n💾 留存曲线已保存到 {fig_path}")

# ============ 8. 保存留存率结果 ============
avg_retention.to_csv(DATA_DIR / "03_avg_retention.csv", index=False)
print(f"💾 留存率数据已保存到 {DATA_DIR / '03_avg_retention.csv'}")

print("\n" + "=" * 50)
print("✅ 留存分析完成")
print("=" * 50)
