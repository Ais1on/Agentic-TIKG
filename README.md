# Agentic TIKG

基于 `doc.md` 的 Agentic 威胁情报知识图谱项目骨架，覆盖以下核心模块：

- 本体模型与关系约束（STIX 风格）
- Agent 工具层（VirusTotal / MITRE / Neo4j 查询接口）
- 规划-抽取-校验的迭代工作流（支持 LangGraph 与本地回退执行器）
- Neo4j 入库模块（`MERGE` 安全写入）
- 评测模块（Precision / Recall）

## 快速开始

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
cp .env.example .env
```

运行一次本地流程（不依赖真实 LLM，使用框架内默认组件）：

```bash
agentic-tikg run --text "Lazarus exploited CVE-2024-12345 and used malware BeaconX."
```

从文件读取：

```bash
agentic-tikg run --text-file ./sample_report.txt
```

## 目录结构

```text
src/agentic_tikg/
  agents/        # Planner / Extractor / Verifier
  evaluation/    # 自动化评测指标
  graphdb/       # Neo4j 客户端与写入器
  ingestion/     # 文档加载与分块
  models/        # 本体与图谱数据模型
  tools/         # Tool Calling 接口
  workflow/      # 状态机与迭代执行
  cli.py         # 命令行入口
```

## 后续落地建议

- 将 `agents/` 中的启发式逻辑替换为真实 LLM 调用（建议结构化 JSON 输出）。
- 将 `tools/` 中的占位逻辑接入真实 API。
- 在 Neo4j 初始化阶段执行索引和唯一约束创建脚本。
