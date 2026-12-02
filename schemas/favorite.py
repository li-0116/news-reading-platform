from datetime import datetime
from enum import auto

from pydantic import BaseModel, Field, ConfigDict

from schemas.base import NewsItemBase


class FavoriteCheckResponse(BaseModel):
    """
    收藏状态响应类
    """
    is_favorite: bool = Field(..., alias="isFavorite")

    model_config = ConfigDict(
        populate_by_name=True,  # alias / 字段兼容
        from_attributes=True  # 允许从ORM对象属性中取值
    )

class FavoriteAddRequest(BaseModel):
    news_id: int = Field(..., alias="newsId")

    model_config = ConfigDict(
        populate_by_name=True,  # alias / 字段兼容
        from_attributes=True  # 允许从ORM对象属性中取值
    )

class FavoriteAddResponse(BaseModel):
    """
    添加收藏响应类
    """
    id: int = Field(..., alias="id")
    news_id: int = Field(..., alias="newsId")
    user_id: int = Field(..., alias="userId")
    created_at: datetime = Field(..., alias="createdTime")

    model_config = ConfigDict(
        populate_by_name=True,  # alias / 字段兼容
        from_attributes=True  # 允许从ORM对象属性中取值
    )

# 新闻模型类 + 收藏模型类
class FavoriteNewsItemResponse(NewsItemBase):
    favorite_id: int = Field(alias="favoriteId")
    favorite_time: datetime = Field(alias="favoriteTime")

    model_config = ConfigDict(
        populate_by_name=True,  # alias / 字段兼容
        from_attributes=True  # 允许从ORM对象属性中取值
    )


class FavoriteListResponse(BaseModel):
    """
    收藏列表响应类
    """
    list: list[FavoriteNewsItemResponse]
    total: int
    has_more: bool = Field(..., alias="hasMore")

    model_config = ConfigDict(
        populate_by_name=True,  # alias / 字段兼容
        from_attributes=True  # 允许从ORM对象属性中取值
    )