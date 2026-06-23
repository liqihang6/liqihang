"""
01_load_data.py
================
淘宝用户行为数据 - 数据加载

数据集：阿里云天池「User Behavior Data from Taobao for Recommendation」
下载地址：https://tianchi.aliyun.com/dataset/649

字段：
- user_id       : int  (用户ID)
- item_id       : int  (商品ID)
- item_category : int  (商品类目)
- behavior_type : str  ('pv'/'fav'/'cart'/'buy')
- timestamp     : int  (Unix timestamp, second)
"""

import pandas as pd
import numpy as np
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

# ============ 配置 ============
DATA_PATH = Path(r"C:/Users/35111/Desktop/UserBehavior.csv")
OUTPUT_DIR = Path(r"C:/Users/35111/WorkBuddy/2026-06-23-14-37-30/job-search-cases/2026-06-23-default/portfolio/project1-retention/data")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 目标时间窗口（天池数据集的核心时间范围：2017-11-25 ~ 2017-12-03，共 9 天）
TARGET_START = pd.Timestamp("2017-11-25")
TARGET_END = pd.Timestamp("2017-12-03 23:59:59")

# 抽样规模（行数）
SAMPLE_SIZE = 5_000_000

# ============ 1. 流式读取 + 时间窗口过滤 ============
print(f"正在流式读取 {DATA_PATH} ...")
print(f"目标时间窗口：{TARGET_START} ~ {TARGET_END}（共 9 天）")
print(f"将保留所有时间窗口内的数据，然后随机抽样到 {SAMPLE_SIZE:,} 条")

cols = ['user_id', 'item_id', 'item_category', 'behavior_type', 'timestamp']
chunks = []
total_in = 0
total_kept = 0

# 用 chunksize 流式读，避免一次加载 3.5GB
for chunk in pd.read_csv(
    DATA_PATH,
    names=cols,
    dtype={
        'user_id': 'int32',
        'item_id': 'int32',
        'item_category': 'int16',
        'behavior_type': 'category',
        'timestamp': 'int64',
    },
    chunksize=2_000_000,  # 每次读 200 万
):
    total_in += len(chunk)
    chunk['datetime'] = pd.to_datetime(chunk['timestamp'], unit='s')
    mask = (chunk['datetime'] >= TARGET_START) & (chunk['datetime'] <= TARGET_END)
    kept = chunk[mask].drop(columns=['datetime'])
    total_kept += len(kept)
    chunks.append(kept)
    if total_in % 10_000_000 == 0:
        print(f"  进度：已扫描 {total_in:,} 行，命中目标窗口 {total_kept:,} 行")

print(f"扫描完毕：总计 {total_in:,} 行，时间窗口内 {total_kept:,} 行")

# 合并所有 chunk
df = pd.concat(chunks, ignore_index=True)
del chunks
print(f"合并后数据：{len(df):,} 行")

# ============ 2. 随机抽样（如果数据量超过 SAMPLE_SIZE）============
if len(df) > SAMPLE_SIZE:
    print(f"随机抽样到 {SAMPLE_SIZE:,} 条...")
    df = df.sample(n=SAMPLE_SIZE, random_state=42).reset_index(drop=True)

# ============ 3. 时间戳转可读日期 ============
df['datetime'] = pd.to_datetime(df['timestamp'], unit='s')
df['date'] = df['datetime'].dt.date
print(f"\n最终数据集：")
print(f"   - 总行数：{len(df):,}")
print(f"   - 用户数：{df['user_id'].nunique():,}")
print(f"   - 商品数：{df['item_id'].nunique():,}")
print(f"   - 类目数：{df['item_category'].nunique():,}")
print(f"   - 行为类型分布：\n{df['behavior_type'].value_counts().to_string()}")
print(f"\n时间范围：{df['datetime'].min()} ~ {df['datetime'].max()}")
print(f"日期范围：{df['date'].min()} ~ {df['date'].max()}")

# ============ 4. 保存 ============
out_path = OUTPUT_DIR / "01_raw_sampled.parquet"
df.to_parquet(out_path, index=False)
print(f"\n已保存到 {out_path}")
print(f"   - 文件大小：{out_path.stat().st_size / 1024**2:.1f} MB")
