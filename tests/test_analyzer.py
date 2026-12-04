import pytest
from langchain_core.runnables import RunnableLambda
from pydantic import ValidationError

from app.config import Settings
from app.llm.analyzer import analyze_copy, create_qwen_model
from app.schemas.review import CopyAnalysis, CopyAnalysisRequest


def sample_request() -> CopyAnalysisRequest:
    return CopyAnalysisRequest(
        product_name="轻行保温杯",
        platform="小红书",
        target_audience="20-35岁职场人群",
        marketing_goal="日常产品种草",
        content="通勤包里带上轻行保温杯，500ml容量。",
    )


class RecordingModel:
    def __init__(self) -> None:
        self.schema = None
        self.kwargs = None
        self.messages = None

    def with_structured_output(self, schema, **kwargs):
        self.schema = schema
        self.kwargs = kwargs

        def respond(prompt):
            self.messages = prompt.to_messages()
            return {
                "selling_points": ["500ml容量", "12小时保温", ""],
                "audience_fit": "较匹配",
                "platform_fit": "部分匹配",
                "strengths": ["通勤包里带上", "单手开盖"],
                "issues": [
                    {"quote": "500ml容量", "category": "需要核实"},
                    {"quote": "500ml容量", "category": "信息重复"},
                    {"quote": "防漏性能", "category": "需要核实"},
                ],
                "suggestions": ["核实文案中的产品事实后再发布"],
            }

        return RunnableLambda(respond)


def test_analysis_keeps_only_source_excerpts() -> None:
    model = RecordingModel()

    analysis = analyze_copy(sample_request(), model=model)

    assert isinstance(analysis, CopyAnalysis)
    assert analysis.selling_points == ["500ml容量"]
    assert analysis.strengths == ["通勤包里带上"]
    assert [issue.quote for issue in analysis.issues] == ["500ml容量"]
    assert analysis.suggestions == ["核实文案中的产品事实后再发布"]
    assert model.schema is CopyAnalysis
    assert model.kwargs == {"method": "json_schema", "strict": True}
    assert "逐字摘录" in model.messages[0].content
    assert "小红书" in model.messages[1].content
    assert "通勤包里带上轻行保温杯" in model.messages[1].content


def test_request_rejects_empty_copy() -> None:
    with pytest.raises(ValidationError):
        CopyAnalysisRequest.model_validate({**sample_request().model_dump(), "content": ""})


def test_output_rejects_unapproved_suggestion() -> None:
    with pytest.raises(ValidationError):
        CopyAnalysis.model_validate(
            {
                "selling_points": [],
                "audience_fit": "较匹配",
                "platform_fit": "部分匹配",
                "strengths": [],
                "issues": [],
                "suggestions": ["建议承诺12小时保温"],
            }
        )


def test_model_requires_api_key() -> None:
    with pytest.raises(ValueError, match="APP_QWEN_API_KEY"):
        create_qwen_model(Settings(_env_file=None, qwen_api_key=None))
