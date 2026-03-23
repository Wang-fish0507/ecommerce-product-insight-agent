export const messages = {
  en: {
    meta: {
      title: "E-commerce Product Insight Agent",
      description: "Agent-first product review intelligence dashboard for merchandising decisions."
    },
    common: {
      language: "Language",
      english: "English",
      chinese: "中文",
      loading: "Loading...",
      error: "Something went wrong."
    },
    nav: {
      dashboard: "Dashboard",
      import: "Import Data",
      compare: "Competitor Compare"
    },
    shell: {
      projectLabel: "Portfolio Project",
      projectTitle: "Insight Agent",
      workflowTitle: "Agent-First Workflow",
      workflowDescription:
        "Import raw reviews, cluster product topics, surface strengths and risks, then produce a merchandising recommendation."
    },
    dashboard: {
      eyebrow: "E-commerce Product Insight Agent",
      title: "Agent-driven review mining for product selection, competitor benchmarking, and risk-aware recommendation.",
      description:
        "This system ingests raw product reviews, orchestrates preprocessing and topic clustering, surfaces selling points and complaint patterns, and outputs a portfolio-ready recommendation with workflow transparency.",
      productsInWorkspace: "Products in workspace",
      analyzedProducts: "Analyzed products",
      averageScore: "Average score",
      products: "Products",
      importedCatalog: "Imported Catalog",
      importMore: "Import more data",
      independentBrand: "Independent brand",
      general: "General",
      pending: "Pending",
      noProducts: "No products yet. Import demo or custom data.",
      recentRuns: "Recent Runs",
      analysisHistory: "Analysis History",
      compareAnalysis: "Compare analysis",
      productAnalysis: "Product analysis",
      awaitingSummary: "Awaiting generated summary.",
      noRuns: "No analysis runs yet.",
      failedToLoad: "Failed to load dashboard.",
      reviewsUnit: "reviews"
    },
    importPage: {
      eyebrow: "Data Ingestion",
      title: "Import product review datasets",
      description:
        "Upload a single-product review file or a multi-product competitor dataset. The backend will normalize fields, upsert products, and skip duplicate comment ids.",
      expectedSchema: "Expected Schema",
      fieldTitle: "CSV / JSON Fields",
      optionalFields:
        "Optional fields like category, brand, and source are also supported. Sample datasets are included in the repository under the data/ directory."
    },
    uploader: {
      defaultStatus: "Select a CSV or JSON file to import review data.",
      missingFile: "Please choose a file first.",
      success: (reviews: number, products: number, duplicates: number) =>
        `Imported ${reviews} reviews across ${products} products. Duplicates skipped: ${duplicates}.`,
      failed: "Import failed.",
      title: "Upload Review Dataset",
      description:
        "Accepts CSV or JSON with fields such as product_id, product_name, comment_id, content, rating, created_at, and sku.",
      importing: "Importing...",
      start: "Start Import"
    },
    compare: {
      failedToLoad: "Failed to load products.",
      selectAtLeastTwo: "Select at least two products.",
      compareFailed: "Comparison failed.",
      eyebrow: "Competitor Analysis",
      title: "Compare multiple products on topic, risk, and recommendation quality",
      description:
        "The agent replays each product workflow, then produces a structured comparison across strengths, weaknesses, audience fit, and downside intensity.",
      selectionEyebrow: "Product Selection",
      selectionTitle: "Choose 2 or more candidates",
      comparing: "Comparing...",
      runComparison: "Run Comparison",
      reviewsUnit: "reviews",
      recommendationScore: "Recommendation Score",
      scoreBoard: "Cross-product score board",
      highlights: "Highlights",
      takeaways: "Key comparison takeaways",
      matrix: "Matrix",
      matrixTitle: "Strength, weakness, and audience differences",
      strengths: "Strengths",
      weaknesses: "Weaknesses",
      audience: "Audience"
    },
    product: {
      failedToLoad: "Failed to load insight.",
      rerunFailed: "Re-analysis failed.",
      loading: "Loading product insight...",
      eyebrow: "Single Product Analysis",
      overallScore: "Overall Score",
      running: "Running...",
      rerun: "Re-run Analysis",
      signals: "Signals",
      snapshot: "Upside and Concern Snapshot",
      topStrengths: "Top selling points",
      topWeaknesses: "Top complaint clusters",
      suitableFor: "Suitable for",
      purchaseConcerns: "Purchase concerns",
      recommendation: "Recommendation",
      rationale: "Decision rationale",
      reasons: "Reasons",
      risks: "Risks",
      actions: "Suggested actions",
      themeDistribution: "Theme Distribution",
      clusterShare: "Cluster Share",
      sentimentStructure: "Sentiment Structure",
      positiveVsNegative: "Positive vs Negative Mix",
      themeClusters: "Theme Clusters",
      topicCards: "Topic Cards",
      representativeComment: "Representative Comment",
      shareChunks: (share: number, count: number) => `${share}% share / ${count} chunks`,
      highRiskIssues: "High Risk Issues",
      escalationSignals: "Escalation Signals",
      noSevereRisk: "No severe risk themes surfaced in the current dataset."
    },
    workflow: {
      title: "Agent Workflow",
      subtitle: "Analysis Process",
      waiting: "Waiting for execution."
    },
    labels: {
      recommend: "Recommend",
      cautious: "Cautious",
      not_recommended: "Not Recommended",
      positive: "Positive",
      neutral: "Neutral",
      negative: "Negative",
      pending: "Pending",
      running: "Running",
      completed: "Completed",
      failed: "Failed",
      data_check: "Data Check",
      preprocess: "Preprocess",
      clustering: "Clustering",
      sentiment_risk: "Sentiment & Risk",
      representatives: "Representative Comments",
      insight_generation: "Insight Generation",
      recommendation: "Recommendation",
      compare: "Comparison"
    }
  },
  zh: {
    meta: {
      title: "电商选品 / 商品评价洞察 Agent",
      description: "面向选品分析场景的 Agent 驱动商品评论洞察平台。"
    },
    common: {
      language: "语言",
      english: "English",
      chinese: "中文",
      loading: "加载中...",
      error: "发生错误。"
    },
    nav: {
      dashboard: "总览面板",
      import: "导入数据",
      compare: "竞品对比"
    },
    shell: {
      projectLabel: "作品集项目",
      projectTitle: "商品洞察 Agent",
      workflowTitle: "Agent 驱动流程",
      workflowDescription: "导入原始评论后，系统会自动完成主题聚类、卖点与风险识别，并给出最终选品建议。"
    },
    dashboard: {
      eyebrow: "电商选品 / 商品评价洞察 Agent",
      title: "面向电商选品场景的评论洞察系统，用 Agent 流程串联清洗、聚类、分析和推荐决策。",
      description:
        "系统会导入原始商品评论，自动完成评论预处理、主题聚类、卖点与槽点识别、风险发现以及竞品对比，并输出结构化选品建议。",
      productsInWorkspace: "当前商品数",
      analyzedProducts: "已分析商品",
      averageScore: "平均评分",
      products: "商品列表",
      importedCatalog: "已导入商品",
      importMore: "继续导入",
      independentBrand: "独立品牌",
      general: "通用类目",
      pending: "待分析",
      noProducts: "当前还没有商品，请先导入示例数据或自定义数据。",
      recentRuns: "最近记录",
      analysisHistory: "分析历史",
      compareAnalysis: "竞品对比分析",
      productAnalysis: "单商品分析",
      awaitingSummary: "等待生成分析摘要。",
      noRuns: "当前还没有分析记录。",
      failedToLoad: "加载总览失败。",
      reviewsUnit: "条评论"
    },
    importPage: {
      eyebrow: "数据导入",
      title: "导入商品评论数据集",
      description:
        "支持上传单商品评论文件或多商品竞品评论数据。后端会自动标准化字段、写入商品信息，并跳过重复评论 ID。",
      expectedSchema: "推荐字段",
      fieldTitle: "CSV / JSON 数据字段",
      optionalFields: "同时支持 category、brand、source 等可选字段。示例数据已放在仓库的 data/ 目录中。"
    },
    uploader: {
      defaultStatus: "请选择一个 CSV 或 JSON 文件来导入评论数据。",
      missingFile: "请先选择文件。",
      success: (reviews: number, products: number, duplicates: number) =>
        `已导入 ${reviews} 条评论，涉及 ${products} 个商品，跳过重复评论 ${duplicates} 条。`,
      failed: "导入失败。",
      title: "上传评论数据集",
      description:
        "支持 CSV 或 JSON，建议包含 product_id、product_name、comment_id、content、rating、created_at 和 sku 等字段。",
      importing: "导入中...",
      start: "开始导入"
    },
    compare: {
      failedToLoad: "加载商品列表失败。",
      selectAtLeastTwo: "请至少选择两个商品。",
      compareFailed: "竞品对比失败。",
      eyebrow: "竞品分析",
      title: "从主题、风险和推荐质量多个维度对比候选商品",
      description:
        "Agent 会逐个重跑商品分析流程，并输出结构化对比结果，包括卖点差异、槽点差异、适配人群与负面问题强度。",
      selectionEyebrow: "商品选择",
      selectionTitle: "选择 2 个或以上候选商品",
      comparing: "对比中...",
      runComparison: "开始对比",
      reviewsUnit: "条评论",
      recommendationScore: "推荐评分",
      scoreBoard: "商品综合评分看板",
      highlights: "核心结论",
      takeaways: "关键对比发现",
      matrix: "对比矩阵",
      matrixTitle: "卖点、槽点与适配人群差异",
      strengths: "卖点",
      weaknesses: "槽点",
      audience: "适配人群"
    },
    product: {
      failedToLoad: "加载商品洞察失败。",
      rerunFailed: "重新分析失败。",
      loading: "商品洞察加载中...",
      eyebrow: "单商品分析",
      overallScore: "综合评分",
      running: "分析中...",
      rerun: "重新分析",
      signals: "核心信号",
      snapshot: "卖点与顾虑概览",
      topStrengths: "主要卖点",
      topWeaknesses: "主要槽点主题",
      suitableFor: "适合人群",
      purchaseConcerns: "购买顾虑",
      recommendation: "推荐结论",
      rationale: "决策依据",
      reasons: "推荐原因",
      risks: "风险项",
      actions: "建议动作",
      themeDistribution: "主题分布",
      clusterShare: "主题簇占比",
      sentimentStructure: "情感结构",
      positiveVsNegative: "正负反馈占比",
      themeClusters: "主题簇列表",
      topicCards: "主题卡片",
      representativeComment: "代表评论",
      shareChunks: (share: number, count: number) => `占比 ${share}% / ${count} 个评论片段`,
      highRiskIssues: "高风险问题",
      escalationSignals: "风险预警信号",
      noSevereRisk: "当前数据中未发现明显高风险主题。"
    },
    workflow: {
      title: "Agent 工作流",
      subtitle: "分析过程",
      waiting: "等待执行。"
    },
    labels: {
      recommend: "推荐",
      cautious: "谨慎",
      not_recommended: "不建议",
      positive: "正向",
      neutral: "中性",
      negative: "负向",
      pending: "待执行",
      running: "执行中",
      completed: "已完成",
      failed: "失败",
      data_check: "数据检查",
      preprocess: "预处理",
      clustering: "主题聚类",
      sentiment_risk: "情感与风险",
      representatives: "代表评论抽取",
      insight_generation: "洞察生成",
      recommendation: "推荐决策",
      compare: "竞品对比"
    }
  }
} as const;

export type Language = keyof typeof messages;
export type MessageSchema = (typeof messages)["en"];
