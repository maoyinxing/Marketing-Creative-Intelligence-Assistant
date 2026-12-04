# 营销素材智能审核与优化助手 - Demo 数据包

本数据包用于项目 V1.0 的本地 Demo。品牌“青屿（QINGYU）”和产品“轻行保温杯”均为虚构设定，不代表真实企业或产品。

## 文件结构

```text
marketing-creative-assistant-data/
├── knowledge_base/
│   ├── brand_profile.md
│   ├── product_info.md
│   ├── marketing_guidelines.md
│   └── marketing_examples.md
└── test_dataset/
    └── marketing_samples.json
```

## 数据规模

- 4 份 Markdown 知识库文件。
- 20 条 JSON 测试素材。
- 测试素材包含 Low、Medium、High 三种预期风险等级。
- 每条测试素材包含预期风险标签、建议动作和人工标注说明。

## 使用建议

1. 将 `knowledge_base/` 下的 Markdown 文件加载到 LangChain 文档加载流程。
2. 对文档进行切分、Embedding，并写入本地 Milvus Lite。
3. 逐条读取 `test_dataset/marketing_samples.json`，把 `content` 作为待审核素材输入 LangGraph。
4. 将模型输出的风险等级和标签与 `expected_risk_level`、`expected_issue_tags` 对比，作为初步测试。
5. 评估时允许模型给出额外解释，但不要把本文件的预期标签当成真实法律结论。

## 字段说明

- `sample_id`：样本唯一编号。
- `platform`：模拟发布平台。
- `content_type`：素材类型。
- `marketing_goal`：营销目标。
- `target_audience`：目标用户。
- `content`：待审核原始素材。
- `expected_risk_level`：人工预设的 Demo 风险等级。
- `expected_issue_tags`：预设问题标签。
- `expected_action`：建议处理动作。
- `annotation_note`：标签判定理由。

## 注意事项

这些样本是为了验证 Demo 工作流而人工构造的，不是行业基准数据集。风险规则是模拟企业内部审核规则，不替代真实法律、平台或企业合规审核。
