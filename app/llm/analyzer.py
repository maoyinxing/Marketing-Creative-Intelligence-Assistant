"""Run a standalone LangChain analysis of one marketing copy sample."""

import argparse

from langchain_openai import ChatOpenAI

from app.config import Settings, get_settings
from app.prompts.templates import COPY_ANALYSIS_PROMPT
from app.schemas.review import CopyAnalysis, CopyAnalysisRequest


def create_qwen_model(settings: Settings) -> ChatOpenAI:
    api_key = settings.qwen_api_key
    if api_key is None or not api_key.get_secret_value().strip():
        raise ValueError("请先在 .env 中设置 APP_QWEN_API_KEY")

    return ChatOpenAI(
        model=settings.qwen_model,
        base_url=settings.qwen_base_url,
        api_key=api_key,
        temperature=0,
        timeout=60,
        max_retries=2,
    )


def analyze_copy(
    request: CopyAnalysisRequest,
    *,
    model: ChatOpenAI | None = None,
    settings: Settings | None = None,
) -> CopyAnalysis:
    """Ask Qwen for a schema-validated analysis of the supplied copy."""
    if model is None:
        model = create_qwen_model(settings or get_settings())

    structured_model = model.with_structured_output(
        CopyAnalysis, method="json_schema", strict=True
    )
    result = (COPY_ANALYSIS_PROMPT | structured_model).invoke(request.model_dump())
    analysis = CopyAnalysis.model_validate(result)
    # The model can still ignore prompt instructions. Keep only excerpts that
    # appear verbatim in the submitted copy before returning the analysis.
    return CopyAnalysis(
        selling_points=[
            point for point in analysis.selling_points if point.strip() and point in request.content
        ],
        audience_fit=analysis.audience_fit,
        platform_fit=analysis.platform_fit,
        strengths=[
            point for point in analysis.strengths if point.strip() and point in request.content
        ],
        issues=[
            issue
            for issue in analysis.issues
            if issue.quote.strip()
            and issue.quote in request.content
            and (issue.category != "信息重复" or request.content.count(issue.quote) >= 2)
        ],
        suggestions=analysis.suggestions,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="分析一段营销文案并输出结构化 JSON")
    parser.add_argument("--product", required=True, help="产品名称")
    parser.add_argument("--platform", required=True, help="发布平台")
    parser.add_argument("--audience", required=True, help="目标用户")
    parser.add_argument("--goal", required=True, help="营销目标")
    parser.add_argument("--text", required=True, help="待分析文案")
    args = parser.parse_args()

    request = CopyAnalysisRequest(
        product_name=args.product,
        platform=args.platform,
        target_audience=args.audience,
        marketing_goal=args.goal,
        content=args.text,
    )
    print(analyze_copy(request).model_dump_json(indent=2))


if __name__ == "__main__":
    main()
