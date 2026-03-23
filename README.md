# E-commerce Product Insight Agent

电商选品 / 商品评价洞察 Agent。一个从 0 到 1 搭建的全栈作品集项目，用 Agent orchestrator 驱动评论导入、清洗、聚类、洞察提取、竞品对比与最终选品建议。

## 项目亮点

- Agent-first workflow：不是单 prompt 总结器，而是显式的多步骤分析流水线。
- 可运行的全栈工程：FastAPI + SQLite + Next.js + Tailwind CSS。
- 可插拔模型设计：默认支持 `DeepSeek`，同时提供本地降级路径。
- 真实业务输出：卖点、槽点、高风险问题、代表评论、竞品差异、选品建议。
- 作品集观感：现代控制台式前端，展示分析过程与主题图表。

## 核心能力

1. 评论导入：支持 CSV / JSON，本地示例数据开箱即用。
2. 评论预处理：清洗噪声、过滤无意义评论、切分长评论。
3. 主题发现：基于向量化 + KMeans 聚类生成主题簇。
4. 情感与风险识别：结合评分与规则词典得到 sentiment / risk score。
5. 代表评论抽取：按簇中心相似度抽出代表性片段。
6. 商品洞察生成：卖点、槽点、关注点、适合人群、优化方向。
7. 竞品对比：支持多个商品横向比较，输出结构化结论。
8. 推荐决策：输出 `recommend / cautious / not_recommended` 与 0-100 分。

## 技术栈

### Backend

- Python 3.11+
- FastAPI
- Pydantic v2
- SQLAlchemy
- SQLite
- scikit-learn
- sentence-transformers（可选）
- DeepSeek（默认）
- OpenAI（可选，保留扩展接口）

### Frontend

- Next.js 14
- TypeScript
- Tailwind CSS
- Recharts
- lucide-react

## 目录结构

```text
ecommerce-product-insight-agent/
  backend/
    app/
      agents/
      api/
      core/
      db/
      ml/
      models/
      repositories/
      schemas/
      services/
      utils/
      main.py
    tests/
    requirements.txt
    Dockerfile
  frontend/
    app/
    components/
    lib/
    types/
    package.json
    Dockerfile
  data/
    sample_reviews.csv
    sample_competitor_reviews.csv
  docker-compose.yml
  Makefile
  .env.example
  README.md
```

## Agent Workflow

`ProductInsightAgent` 按以下步骤显式执行：

1. `data_check`：检查商品评论量是否满足最小分析要求。
2. `preprocess`：评论清洗、情感初判、切分 review chunks。
3. `clustering`：文本向量化、KMeans 聚类、主题命名、关键词抽取。
4. `sentiment_risk`：聚合主题倾向与高风险词命中。
5. `representatives`：抽取每个 cluster 的代表评论。
6. `insight_generation`：生成卖点、槽点、人群与优化建议。
7. `recommendation`：给出最终分数与推荐等级。
8. `compare`：多商品对比时追加执行。

## 后端 API

### Reviews

- `POST /api/reviews/import`

### Analysis

- `POST /api/analyze/product`
- `POST /api/analyze/compare`
- `GET /api/analyze/runs`

### Products

- `GET /api/products`
- `GET /api/products/{id}/insights`

## 数据模型

- `Product`
- `Review`
- `ReviewChunk`
- `AnalysisRun`
- `InsightResult`
- `ClusterResult`

## Embedding / LLM 策略

默认情况下项目可以不依赖任何外部 API 直接运行：

- 默认使用 DeepSeek chat 做主题命名和商品洞察总结（当 `.env` 配置 `LLM_PROVIDER=deepseek` 且有 key 时）
- DeepSeek 未在本项目中接入官方 embedding 通道，因此评论向量化默认走 `sentence-transformers`，不可用时再降级到 `TF-IDF`
- 仍保留 OpenAI 扩展接口，后续可以继续接入 OpenAI embeddings / chat
- 否则尝试使用 `sentence-transformers`
- 若本地模型不可用，则自动降级到 `TF-IDF`

这让项目在作品集展示和本地演示之间取得更好的平衡。

## 快速开始

### 1. 配置环境变量

```bash
cp .env.example .env
```

如果你使用 DeepSeek，可以直接保持 `LLM_PROVIDER=deepseek` 并配置 `DEEPSEEK_API_KEY`。
如果只是纯本地演示，也可以改成 `LLM_PROVIDER=mock`。

### 2. 启动后端

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

启动时会自动建表并导入 `data/` 目录中的 demo reviews。

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

访问：

- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`
- API Docs: `http://localhost:8000/docs`

### 4. 一键命令

```bash
make install
make backend-dev
make frontend-dev
make test
```

## Docker

```bash
cp .env.example .env
docker compose up --build
```

## 示例数据说明

- `data/sample_reviews.csv`：主商品评论
- `data/sample_competitor_reviews.csv`：竞品评论，包含两个商品

每个商品都包含足够数量的评论，便于直接触发分析与对比。

## 测试

当前包含核心逻辑单元测试：

- 评论清洗
- 聚类服务
- 推荐服务

运行：

```bash
cd backend
pytest
```

## 作品集展示建议

- 首页重点展示 Agent workflow 与“不是简单评论总结器”的设计差异。
- 单商品页展示 recommendation、cluster share、sentiment mix、代表评论。
- 竞品页展示 score board、差异矩阵和推荐结论。
- README 可直接作为项目说明页，适合放进 GitHub / Notion / 简历链接。

## 下一步可扩展方向

1. 接入异步任务队列（Celery / Dramatiq）支持大批量分析。
2. 接入真正的 HDBSCAN、UMAP 和 BERTopic 提升主题质量。
3. 引入多语言检测、翻译与跨境电商评论支持。
4. 增加时间序列趋势分析和差评预警。
5. 增加登录、项目空间、分析历史筛选与导出报告。
6. 将 recommendation 解释升级为更强的 LLM structured output。
