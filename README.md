# Marketing Creative Intelligence Assistant

营销素材智能审核与优化工具。当前完成实施方案 V1.2 的 Part 1：本地 Python 环境、集中配置和 FastAPI 基础服务。审核工作流与 `/api/v1/reviews` 接口将在后续阶段实现。

## 本地启动

需要预先安装 [uv](https://docs.astral.sh/uv/) 和 Python 3.12。用 uv 创建虚拟环境，并从 `requirements.txt` 安装依赖：

```bash
uv venv --python 3.12
uv pip install -r requirements.txt
cp .env.example .env
uv run -- python -m uvicorn app.main:app --reload
```

访问 <http://127.0.0.1:8000/health>，应返回 `{"status":"ok"}`。交互式接口文档位于 <http://127.0.0.1:8000/docs>。

配置统一由 `app/config.py` 读取，环境变量使用 `APP_` 前缀，也可以写在 `.env` 中。密钥和 `storage/` 中的本地数据库文件不会提交到 Git。

## 验证

```bash
uv run -- python -m pytest
```

项目实施范围和后续阶段见 [实施方案](Marketing_Creative_Assistant_实施方案_V1.2.md)。
