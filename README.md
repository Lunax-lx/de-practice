# de-practice：订单数据管道与指标建模

![数据血缘图](docs/lineage.png)

一个可在本地一键复现的数据工程项目。原始 CSV 经过清洗写入 Postgres 的 staging 层，再由 dbt 建模生成面向业务的 mart 指标表，包含数据质量测试和文档血缘图。

## 技术栈

- Python 3.13：pandas 清洗、psycopg 写入数据库
- Docker + Postgres 16：容器化数据库，数据持久化在命名卷
- dbt-core 1.13 + dbt-postgres 1.11：分层建模、依赖编排、数据测试
- Git：版本管理

## 数据链路

```
data/orders_raw.csv
        │  extract（读取原始文件，不改动数据）
        ▼
transform（类型转换 / 过滤无效值 / 订单去重 / 派生月份列）
        │  load（按 order_id 幂等 upsert）
        ▼
Postgres: staging.orders_clean（清洗后的明细）
        │  dbt models（按依赖顺序建模）
        ▼
Postgres analytics:
  ├── daily_sales        每日销售额、订单数、客单价
  ├── customer_profile    客户订单画像与复购标记
  ├── repeat_rate         复购率
  └── monthly_metrics     月度经营指标
```

## 目录结构

```
de-practice/
├── data/orders_raw.csv      # 原始脏数据（含缺失、重复、负数、混合日期格式）
├── src/
│   ├── config.py            # 数据库连接参数与文件路径，集中管理
│   ├── extract.py           # 第一步：读取 CSV
│   ├── transform.py         # 第二步：清洗规则，逐行打印丢弃数量
│   ├── load.py              # 第三步：幂等写入 Postgres
│   └── run_pipeline.py      # 串联 extract → transform → load，写运行日志
├── models/
│   ├── staging/
│   │   ├── sources.yml      # 声明上游表 staging.orders_clean
│   │   └── stg_orders.sql   # 最薄一层：字段选择
│   └── marts/
│       ├── daily_sales.sql
│       ├── customer_profile.sql
│       ├── repeat_rate.sql
│       ├── monthly_metrics.sql
│       └── schema.yml        # not_null / unique 数据测试
├── sql/                     # 早期手写 mart SQL，留作与 dbt 模型对照
├── docker-compose.yml       # Postgres 服务定义、端口、卷、健康检查
├── requirements.txt
└── docs/                    # 文档截图、血缘图、面试问答
```

## 本地启动

前置条件：已安装 Docker Desktop、Python 3.13。

### 1. 安装依赖

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 2. 配置 dbt 连接

在 `%USERPROFILE%\.dbt\profiles.yml` 写入（连接信息与 docker-compose.yml 对应）：

```yaml
de_pipeline:
  target: dev
  outputs:
    dev:
      type: postgres
      host: localhost
      port: 5432
      user: de_user
      password: de_pass
      dbname: de_db
      schema: analytics
      threads: 4
```

### 3. 启动数据库

```powershell
docker compose up -d
docker compose ps          # 看到 de_postgres Up (healthy) 即可
```

### 4. 运行数据管道

```powershell
python src\run_pipeline.py
```

预期：读到 10 行原始数据，清洗后保留 5 行，`[load] 本次提交 5 行`。

### 5. 运行 dbt 模型与测试

```powershell
dbt run                    # 按依赖顺序构建 5 个模型
dbt test                   # 运行 7 条 not_null / unique 测试
dbt docs generate          # 生成文档站点
dbt docs serve             # 浏览器打开 http://localhost:8080 查看血缘图
```

## 指标口径

| 模型 | 字段 | 计算口径 |
|---|---|---|
| `daily_sales` | order_cnt | 当日订单数 `count(*)` |
| | gmv | 当日成交总额 `sum(amount)` |
| | aov | 当日客单价 `avg(amount)` |
| `customer_profile` | order_cnt | 该客户累计订单数 |
| | total_gmv | 累计成交金额 |
| | is_repeat | 订单数 ≥ 2 标记为复购客户 |
| `repeat_rate` | repeat_rate | 复购客户数 / 总客户数 |
| `monthly_metrics` | active_customers | 当月去重客户数 `count(distinct customer_id)` |

## 清洗规则

1. 金额无法解析为数字（`N/A`、空值）：丢弃；
2. 日期无法解析：丢弃；
3. 金额 ≤ 0（退款、测试单）：丢弃；
4. 同一 `order_id` 重复出现：按日期排序后保留最新一条。

## 设计说明

- **幂等写入**：`order_id` 为主键，`INSERT ... ON CONFLICT DO UPDATE`，同一份数据重复运行不会产生重复行。
- **分层**：staging 只存清洗后的明细，mart 只存面向业务的指标，两层互不混写。
- **可测试**：关键字段在 `schema.yml` 中声明 `not_null`、`unique` 测试，每次 `dbt test` 自动校验。
- **可复现**：连接参数集中在 `config.py` 和 `profiles.yml`，环境由 `docker-compose.yml` 定义。

## 可改进方向

- 接入调度器（Prefect / Airflow）定时跑管道；
- 增量加载：按日期分区，避免每次全量重写；
- 增加数据质量监控（空值率、金额波动告警）；
- 数据量扩大后迁移到 PySpark 分布式处理。
