# Agentic 威胁情报知识图谱 (Agentic TIKG) 项目开发文档

本项目旨在结合大语言模型 (LLM) 与智能体 (Agentic) 模式，通过**自主策略 (Autonomous Strategy)**、**工具使用 (Interleaved Tool Use)** 和**迭代执行 (Iterative Execution)**，构建高准确率、具备自纠错能力的动态威胁情报知识图谱系统。

---

## 一、 核心技术栈选型 (Technology Stack)

在 Agentic 模式下，框架的灵活性（尤其是对状态机和循环执行的支持）以及大模型的 Tool Calling 能力是成败的关键。

### 1. 核心 AI 与编排层
*   **大语言模型 (LLM)：**
    *   *首选：* **GPT-4o / Claude 3.5 Sonnet / Gemini 1.5 Pro** (在复杂 Tool Calling 和 JSON 生成上最稳定)。
    *   *备选 (开源/私有化)：* **Qwen2.5-72B** 或 **Llama-3.1-70B** (经过针对性 Tool Calling 微调的版本)。
*   **多智能体编排框架：**
    *   *强烈推荐：* **LangGraph**。完美契合“迭代执行 (Iterative Execution)”需求。它基于状态机 (State Graph)，原生支持有向环图 (Cyclic Graph)，能轻松实现“抽取 -> 校验 -> 不合格打回 -> 重新抽取”的闭环。
*   **开发语言：** **Python 3.10+**

### 2. 知识图谱与数据存储层
*   **图数据库：** **Neo4j**。社区成熟，与 LangChain 生态 (`langchain-neo4j`) 结合极佳。
*   **图可视化查询工具：** **Neo4j Bloom** (用于图谱审查) 或使用 **Gephi** (离线分析)。
*   **向量数据库 (辅助 RAG)：** **Milvus** 或 **Chroma** (用于存储非结构化原文片段，方便实体溯源和证据校验)。

### 3. 工具库与外部 API (Interleaved Tool Use)
*   **情报富化 API：** VirusTotal API (文件/IP/域名信誉), Shodan API (资产测绘), AlienVault OTX。
*   **标准化知识库：** MITRE ATT&CK STIX 数据源 (用于战术和技术 T-Code 映射)。
*   **联网搜索工具：** **Tavily Search API** 或 DuckDuckGo (专为 Agent 优化的搜索引擎，用于别名查证)。

### 4. 本体论与规范 (Ontology)
*   **图谱 Schema 规范：** **STIX 2.1 (Structured Threat Information Expression)**。强制 Agent 输出符合 STIX 标准的节点 (如 `ThreatActor`, `Malware`, `Vulnerability`, `Indicator`) 和边 (如 `uses`, `targets`, `exploits`)。

---

## 二、 任务拆解与实施路线图 (Task Breakdown)

项目建议分为 5 个阶段（Phase）进行敏捷开发。

### Phase 1: 基础设施与数据基座搭建 (第 1-2 周)
> **目标：** 建立底层数据库环境，定义图谱的数据结构，准备测试数据。

*   **Task 1.1: 定义 TIKG 严格本体论 (Ontology)**
    *   编写 JSON Schema 或 Pydantic Class，严格定义允许抽取的 10-15 种核心实体类型及其合法关系（例如：`Indicator` 只能 `indicates` `Malware`，不能反过来）。
*   **Task 1.2: Neo4j 环境部署与初始化**
    *   部署 Neo4j 实例，创建基础索引 (Index) 和唯一性约束 (Constraint，例如以 CVE ID 或 SHA256 为唯一键)。
*   **Task 1.3: 情报摄入与预处理管道 (Data Ingestion)**
    *   开发文档解析器：使用 PDF 解析库 (如 PyMuPDF) 和网页正文提取工具，将长篇安全报告进行合理的分块 (Chunking)，保留上下文重叠。

### Phase 2: 智能体“武器库”开发 (第 3-4 周) 
> **对应机制：** 工具使用 (Interleaved Tool Use)
> **目标：** 把所有外部数据源封装成 LLM 可以调用的标准 Tool。

*   **Task 2.1: 基础查询 Tools 封装**
    *   开发 `@tool` `search_virustotal(ioc: str)`: 输入 Hash 返回威胁标签。
    *   开发 `@tool` `search_mitre_attack(description: str)`: 语义检索 MITRE 知识库，返回最匹配的 T-Code。
*   **Task 2.2: 图谱交互 Tools 封装**
    *   开发 `@tool` `check_entity_exists(entity_name: str, entity_type: str)`: 让 Agent 在创建新节点前，先去 Neo4j 查一下有没有同名或别名的实体。
*   **Task 2.3: Tool Calling 独立测试**
    *   编写 Prompt 测试 LLM 是否能在对话中准确、适时地调用上述工具，并正确解析返回的 JSON 结果。

### Phase 3: Agentic 核心工作流开发 (第 5-7 周) 
> **对应机制：** 自主策略 (Autonomous Strategy) & 迭代执行 (Iterative Execution)
> **目标：** 使用 LangGraph 串联多 Agent，实现图谱的智能抽取与自我纠错。

*   **Task 3.1: 开发 Planner Agent (策略规划专家)**
    *   **实现 Autonomous Strategy**：读取输入文本，判断情报类型，输出结构化的“抽取指导书”。
*   **Task 3.2: 开发 Extraction Agent (抽取与富化专家)**
    *   结合 Phase 2 的工具，赋予该 Agent 抽取实体、关系以及调用外部工具的能力。强制要求输出包含原文引用的格式 (Source Grounding)。
*   **Task 3.3: 开发 Verification Agent (校验专家)**
    *   编写代码逻辑或使用另一个 LLM 实例，接收抽取的子图 JSON。
    *   执行三层校验：
        1. 格式是否符合 Pydantic 规范？
        2. 关系是否符合本体论定义？
        3. 原文证据是否支撑该关系？
*   **Task 3.4: 编排 LangGraph 状态机**
    *   定义全局 `State` (包括 `current_text`, `extracted_graph`, `validation_errors`, `iteration_count` 等)。
    *   定义边 (Edges) 和条件路由 (Conditional Edges)：如果 Verification Agent 报错，路由回 Extraction Agent，并附带错误提示 **[实现 Iterative Execution]**；如果 `iteration_count` > 3，则抛出异常或进入人工复核队列。

### Phase 4: 图谱消歧与入库 (第 8 周)
> **目标：** 解决“脏数据”问题，确保知识图谱干净、无冗余。

*   **Task 4.1: 实体消歧 (Entity Resolution) 逻辑开发**
    *   使用向量相似度比对或专门的“消歧 Agent”，判断新抽取的 `Lazarus` 和图谱中已有的 `HIDDEN COBRA` 是否为同一实体。
*   **Task 4.2: Cypher 语句自动生成与执行**
    *   开发图谱入库模块，将内存中的 JSON 子图转化为 Neo4j 的 `MERGE` 语句安全写入。

### Phase 5: 评测与 UI 界面 (第 9-10 周)
> **目标：** 量化系统表现，提供可视化交互。

*   **Task 5.1: 构建 Ground Truth 评测集**
    *   人工标注 50 篇不同类型的开源威胁情报报告作为金标准。
*   **Task 5.2: 自动化评测**
    *   计算 Agentic TIKG 抽取的实体和关系与金标准的 Precision (精确率) 和 Recall (召回率)。对比传统单次 Prompt 抽取的提升幅度。
*   **Task 5.3: 前端交互界面 (可选)**
    *   使用 Streamlit 或 Gradio 构建交互界面：用户上传 PDF，页面实时展示 Agent 思考过程、调用的工具、迭代的日志，最终在网页上渲染出抽取的知识图谱。

---

## 三、 避坑经验总结 (Best Practices)

1.  **关于 Pydantic 和 JSON Mode：** LLM 抽取图谱最怕格式错乱。强烈建议在 API 调用时开启 `response_format={ "type": "json_object" }`，或使用 `with_structured_output` 结合 Pydantic 进行严格的数据反序列化校验。
2.  **避免 Prompt 过载：** 不要在 Extraction Agent 的 Prompt 里写几千字的 STIX 标准。使用 RAG 的思想，让 Agent 通过 `query_schema_rules` 工具按需获取图谱本体规则。
3.  **防范图谱污染 (最核心痛点)：** 宁可漏抽（Recall 低），也不要错抽（Precision 低）。在 Verification Agent 环节要设立极其严苛的打回标准，避免错误的关联污染整个 Neo4j 数据库。
4.  **保留“思考痕迹”：** 图谱上的每一条边（关系），建议都加上一个属性 `source_evidence`，存放提取该关系的原文句子。未来复盘或溯源时，这极其重要。