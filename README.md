# Google Play 应用市场机会分析

基于 100,013 条 Google Play 应用快照，从需求规模、供给质量、竞争密度和商业化模式等维度，分析不同应用品类的市场机会。

核心结论：应用市场供给高度集中，头部 1% 应用贡献约 77.5% 的安装量；安装量与评分基本无关；在样本中识别出 20 个“高需求、低口碑”品类，可作为产品选型的优先观察区域。

## 项目内容

- 原始数据探查、字段核对、缺失值与异常值检查
- 数据清洗、指标构建、清洗结果校验
- 市场集中度、规模与口碑、机会矩阵、商业化与活跃度可视化
- 非参数检验、独立性检验、相关性检验和多重比较说明
- MySQL 导入与 Python/SQL 交叉校验示例
- Tableau 工作簿与完整分析报告

## 项目结构

```text
数据分析项目/
├── data/
│   ├── raw/
│   │   └── google_play_apps_2026_sample.csv
│   └── processed/
│       ├── data1.xlsx
│       └── data2.csv
├── notebooks/
│   ├── 01_data_profiling.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_visualization.ipynb
│   └── 04_hypothesis_testing.ipynb
├── dashboards/
│   └── google_play.twb
├── reports/
│   └── 分析报告.md
├── scripts/
│   └── load_to_mysql.py
├── .env.example
├── .gitattributes
├── .gitignore
├── README.md
└── requirements.txt
```

## 快速开始

### 1. 创建环境

建议使用 Python 3.10 或更高版本。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. 运行 Notebook

从项目根目录启动 Jupyter：

```powershell
jupyter lab
```

按以下顺序打开并运行 Notebook：

1. `notebooks/01_data_profiling.ipynb`：原始数据探查
2. `notebooks/02_data_cleaning.ipynb`：清洗数据并生成 `data/processed/` 下的文件
3. `notebooks/03_visualization.ipynb`：市场结构与机会矩阵可视化
4. `notebooks/04_hypothesis_testing.ipynb`：统计假设检验

Notebook 使用 `%store` 在步骤之间传递 `df_clean`。请先运行清洗 Notebook，再运行后续 Notebook。

### 3. MySQL 校验（可选）

复制环境变量模板并填写本地 MySQL 配置：

```powershell
Copy-Item .env.example .env
```

确认目标数据库已经创建，然后运行：

```powershell
python scripts/load_to_mysql.py
```

脚本会把 `data/processed/data2.csv` 写入 `apps` 表，并执行 Python/SQL 交叉校验。`.env` 已加入 `.gitignore`，不会被提交到 GitHub。

### 4. Tableau 工作簿（可选）

使用 Tableau 打开 `dashboards/google_play.twb`。如果 Tableau 没有自动识别相对路径，请将数据源重新连接到 `data/processed/data2.csv`。

## 数据说明

| 文件 | 行数 | 说明 |
| --- | ---: | --- |
| `data/raw/google_play_apps_2026_sample.csv` | 100,013 | 原始单期截面快照，19 个字段 |
| `data/processed/data2.csv` | 100,013 | 清洗后的完整数据，33 个业务字段（CSV 另含索引列） |
| `data/processed/data1.xlsx` | 100 | 从清洗结果中随机抽取的展示样例 |

数据快照日为 2026-06-08，取原始数据 `last_updated` 字段的最大值。安装量是分桶值，分析中使用分桶下界。评分、评分数和评论数存在结构性缺失，分析时通过 `has_rating` 显式过滤，不做无依据填充。

更详细的数据字段、清洗口径和限制见 [`reports/分析报告.md`](reports/分析报告.md)。

## 主要结果

- 头部 1% 应用占据 77.5% 的安装量，头部 10% 占据 97.5%
- 安装量与评分的 Spearman 相关系数约为 -0.12，规模与口碑基本无关
- 43 个样本充足的品类中，20 个处于“高需求、低口碑”象限
- 27.8% 的应用超过一年未更新，游戏类的长期未更新比例低于非游戏类
- 付费应用高分占比更高，但整体规模很小，更适合“小而美”的产品策略

完整结论、建议和局限性见 [`reports/分析报告.md`](reports/分析报告.md)。

## 上传到 GitHub

项目目录已经按仓库结构组织，并在 `数据分析项目` 内初始化了 Git 仓库。首次上传时执行：

```powershell
git add .
git commit -m "Initial commit: Google Play market analysis"
git remote add origin https://github.com/<your-account>/<your-repository>.git
git push -u origin main
```

当前两个 CSV 文件分别约 20 MB 和 26 MB，均低于 GitHub 单文件 100 MB 限制，但 `data2.csv` 超过网页拖拽上传常见的 25 MB 上限。请使用上面的 `git push` 流程上传。如果后续替换为更大数据集，建议改用 Git LFS 或外部数据下载链接。

公开数据前，请确认原始数据集的授权和再分发条件。本项目不包含第三方数据的明示再分发许可。
