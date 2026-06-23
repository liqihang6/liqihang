# 数据说明

本项目使用的原始数据**不直接放在仓库**中（parquet 单文件约 100MB+）。

## 数据来源

- 数据集：阿里云天池「User Behavior Data from Taobao for Recommendation」
- 公开链接：https://tianchi.aliyun.com/dataset/649
- 字段：`user_id` / `item_id` / `item_category` / `behavior_type` / `timestamp`

## 复现方式

1. 从天池下载 `UserBehavior.csv.zip`（约 350MB），解压
2. 放到本机任意位置，例如 `C:\Users\35111\Desktop\UserBehavior.csv`
3. 修改 `analysis/01_load_data.py` 中的 `INPUT_PATH`
4. 依次执行：

```bash
python analysis/01_load_data.py   # 抽样写出 parquet
python analysis/02_cleaning.py    # 清洗
python analysis/03_retention.py   # 留存分析
python analysis/04_repurchase.py  # 品类复购分析
```

## 已上传到 GitHub 的数据（轻量）

| 文件 | 大小 | 内容 |
|------|------|------|
| `03_avg_retention.csv` | <1KB | D+0 ~ D+8 平台整体留存率 |
| `04_repurchase_by_category.csv` | <1KB | TOP10 品类的复购率 |

> 注：CSV 中 `item_category` 为脱敏 ID。原始类目含义请以数据集官方说明为准。
