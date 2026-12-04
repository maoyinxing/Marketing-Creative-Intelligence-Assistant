"""Inputs and evidence-bound structured output for Part 2 copy analysis."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


Fit = Literal["较匹配", "部分匹配", "未体现"]
IssueType = Literal["表达笼统", "信息重复", "需要核实", "受众指向不清", "平台表达不适配"]
EditAction = Literal[
    "保留并突出文案已有的产品信息",
    "调整现有信息的顺序和分段",
    "用文案已有的场景词加强开头",
    "精简笼统或重复的表达",
    "核实文案中的产品事实后再发布",
    "调整语气以适配所选平台",
]


class CopyAnalysisRequest(BaseModel):
    product_name: str = Field(min_length=1)
    platform: str = Field(min_length=1)
    target_audience: str = Field(min_length=1)
    marketing_goal: str = Field(min_length=1)
    content: str = Field(min_length=1)


class CopyIssue(BaseModel):
    model_config = ConfigDict(extra="forbid")

    quote: str = Field(description="A verbatim excerpt from the supplied copy")
    category: IssueType = Field(description="The type of problem in this excerpt")


class CopyAnalysis(BaseModel):
    """All free text fields must be verbatim excerpts of the source copy."""

    model_config = ConfigDict(extra="forbid")

    selling_points: list[str] = Field(description="Verbatim selling-point excerpts from the copy")
    audience_fit: Fit = Field(description="Fit to the stated target audience")
    platform_fit: Fit = Field(description="Fit to the stated platform")
    strengths: list[str] = Field(description="Verbatim excerpts showing strengths of the copy")
    issues: list[CopyIssue] = Field(description="Problematic excerpts with a fixed category")
    suggestions: list[EditAction] = Field(description="Safe editing actions selected from the enum")

