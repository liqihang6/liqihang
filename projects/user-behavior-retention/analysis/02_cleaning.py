"""
02_cleaning.ipynb
=================
淘宝用户行为数据 - 数据清洗

清洗策略：
1. 去掉 timestamp 转换为日期后超出原始时间范围（2017-11-25 ~ 2017-12-03）的脏数据
2. 去掉行为类型不在 [pv, fav, cart, buy] 中的脏数据
3. 去掉 user_id 或 item_id 为空的行
4. 去掉重复行
5. 过滤机器人用户（单日操作 > 200 次视为异常用户）
"""

import pandas as pd
import numpy as np
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

# ============ 配置 ============
DATA_DIR = Path(r"C:/Users/35111/WorkBuddy/2026-06-23-14-37-30/job-search-cases/2026-06-23-default/portfolio/project1-retention/data")
RAW_PATH = DATA_DIR / "01_raw_sampled.parquet"
OUT_PATH = DATA_DIR / "02_cleaned.parquet"

# 原始时间范围（基于天池数据集说明）
START_DATE = pd.Timestamp("2017-11-25")
END_DATE = pd.Timestamp("2017-12-03 23:59:59")

# 行为白名单
VALID_BEHAVIORS = {'pv', 'fav', 'cart', 'buy'}

# 机器人阈值：单日操作次数上限
ROBOT_THRESHOLD = 200

# ============ 1. 加载 ============
print("📂 加载原始抽样数据...")
df = pd.read_parquet(RAW_PATH)
n0 = len(df)
print(f"   - 原始：{n0:,} 行")

# ============ 2. 时间范围过滤 ============
print("\n🔍 过滤时间范围外数据...")
mask_date = (df['datetime'] >= START_DATE) & (df['datetime'] <= END_DATE)
df = df[mask_date]
n1 = len(df)
print(f"   - 过滤后：{n1:,} 行（删除 {n0-n1:,} 行，占 {(n0-n1)/n0*100:.2f}%）")

# ============ 3. 行为类型过滤 ============
print("\n🔍 过滤非法行为类型...")
n2 = len(df)
df = df[df['behavior_type'].isin(VALID_BEHAVIORS)]
n3 = len(df)
print(f"   - 过滤后：{n3:,} 行（删除 {n2-n3:,} 行）")

# ============ 4. 空值过滤 ============
print("\n🔍 过滤 user_id / item_id 为空的行...")
n4 = len(df)
df = df.dropna(subset=['user_id', 'item_id'])
n5 = len(df)
print(f"   - 过滤后：{n5:,} 行（删除 {n4-n5:,} 行）")

# ============ 5. 去重 ============
print("\n🔍 去重...")
n6 = len(df)
df = df.drop_duplicates()
n7 = len(df)
print(f"   - 过滤后：{n7:,} 行（删除 {n6-n7:,} 行）")

# ============ 6. 过滤机器人用户 ============
print(f"\n🔍 过滤机器人用户（单日操作 > {ROBOT_THRESHOLD} 次视为异常）...")
n8 = len(df)
user_day_count = df.groupby(['user_id', 'date']).size()
abnormal_users = user_day_count[user_day_count > ROBOT_THRESHOLD].index.get_level_values(0).unique()
print(f"   - 识别出异常用户：{len(abnormal_users):,} 个")

abnormal_set = set(abnormal_users)
df = df[~df['user_id'].isin(abnormal_set)]
n9 = len(df)
print(f"   - 过滤后：{n9:,} 行（删除 {n8-n9:,} 行，占 {(n8-n9)/n8*100:.2f}%）")

# ============ 7. 统计 ============
print("\n" + "=" * 50)
print("📊 清洗后数据概况")
print("=" * 50)
print(f"总行数：{len(df):,}")
print(f"用户数：{df['user_id'].nunique():,}")
print(f"商品数：{df['item_id'].nunique():,}")
print(f"类目数：{df['item_category'].nunique():,}")
print(f"\n行为类型分布：")
print(df['behavior_type'].value_counts())
print(f"\n时间范围：{df['datetime'].min()} ~ {df['datetime'].max()}")
print(f"日期范围：{df['date'].min()} ~ {df['date'].max()}")

# ============ 8. 保存 ============
df.to_parquet(OUT_PATH, index=False)
print(f"\n💾 已保存到 {OUT_PATH}")
print(f"   - 文件大小：{OUT_PATH.stat().st_size / 1024**2:.1f} MB")
