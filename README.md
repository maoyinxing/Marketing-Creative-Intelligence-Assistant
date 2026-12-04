# Marketing Creative Intelligence Assistant

营销素材智能审核与优化工具。已完成实施方案 V1.2 的 Part 1（本地基础架构）和 Part 2（LangChain 调用 Qwen 分析单段文案并返回结构化结果）。RAG、审核工作流与 `/api/v1/reviews` 接口在后续阶段实现。

## 本地启动

需要 Python 3.12。创建虚拟环境并从 `requirements.txt` 安装依赖：

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
.venv/bin/python -m uvicorn app.main:app --reload
```

访问 <http://127.0.0.1:8000/health>，应返回 `{"status":"ok"}`。交互式接口文档位于 <http://127.0.0.1:8000/docs>。

配置统一由 `app/config.py` 读取，环境变量使用 `APP_` 前缀，也可以写在 `.env` 中。密钥和 `storage/` 中的本地数据库文件不会提交到 Git。

## 分析一段营销文案（Part 2）

在 `.env` 中设置真实的 `APP_QWEN_API_KEY`。默认使用北京地域的旧版兼容地址和 `qwen3.8-flash`；如果密钥属于其他地域，或你有工作空间专属域名，请相应设置 `APP_QWEN_BASE_URL`。可用 `APP_QWEN_MODEL` 更换支持 JSON Schema 结构化输出的模型。

```bash
.venv/bin/python -m app.llm.analyzer \
  --product "轻行保温杯" \
  --platform "小红书" \
  --audience "20-35岁职场人群" \
  --goal "日常产品种草" \
  --text "通勤包里带上轻行保温杯，500ml容量，采用304不锈钢内胆。"
```

命令返回 `selling_points`、`audience_fit`、`platform_fit`、`strengths`、`issues` 和 `suggestions` 六个字段。卖点、优点和问题均引用原文片段；问题类型和修改建议只从预设选项中选择。这一步仅分析输入文案，不核实产品事实或给出审核结论。

## 验证

```bash
.venv/bin/python -m pytest
```

项目实施范围和后续阶段见 [实施方案](Marketing_Creative_Assistant_实施方案_V1.2.md)。
