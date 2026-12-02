from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from schemas.base import NewsItemBase


class HistoryAddRequest(BaseModel):
    news_id: int = Field(..., alias="newsId")


class HistoryNewsItemResponse(NewsItemBase):
    view_time: datetime = Field(alias="viewTime")

    model_config = ConfigDict(
        populate_by_name=True,  # alias / 字段兼容
        from_attributes=True  # 允许从ORM对象属性中取值
    )


class HistoryListResponse(BaseModel):
    """
    浏览记录列表响应类
    """
    list: list[HistoryNewsItemResponse]
    total: int
    has_more: bool = Field(..., alias="hasMore")

    model_config = ConfigDict(
        populate_by_name=True,  # alias / 字段兼容
        from_attributes=True  # 允许从ORM对象属性中取值
    )