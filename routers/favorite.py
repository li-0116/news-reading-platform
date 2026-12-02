from fastapi import APIRouter, Depends, Query, HTTPException
from starlette import status

from config.db_conf import get_db
from crud import favorite
from models.news import News
from models.users import User
from schemas.favorite import FavoriteCheckResponse, FavoriteAddRequest, FavoriteAddResponse, FavoriteListResponse
from utils.auth import get_current_user
from sqlalchemy.ext.asyncio import AsyncSession

from utils.response import success_response

router = APIRouter(prefix = "/api/favorite", tags = ["favorite"])



# 检查是否已收藏
@router.get("/check")
async def check_favorite(news_id: int = Query(..., alias="newsId"), user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    # 思路：检查令牌是否有效 -> 验证用户是否存在 -> 检查是否已收藏 -> 响应结果
    is_favorite = await favorite.is_news_favorite(db, user.id, news_id)

    return success_response(message="检查收藏成功", data = FavoriteCheckResponse(isFavorite=is_favorite))


# 添加收藏
@router.post("/add")
async def add_favorite(data: FavoriteAddRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    # 思路：检查令牌是否有效 -> 验证用户是否存在 -> 添加收藏 -> 响应结果
    add_favorite_res = await favorite.add_favorite(db, user.id, data.news_id)
    return success_response(message="添加收藏成功", data = FavoriteAddResponse.model_validate(add_favorite_res))


# 取消收藏
@router.delete("/remove")
async def remove_favorite(news_id: int = Query(..., alias="newsId"), user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await favorite.remove_favorite(db, user.id, news_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="收藏记录不存在")
    return success_response(message="取消收藏成功")


# 获取收藏列表
@router.get("/list")
async def get_favorite_list(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    # 思路：检查令牌是否有效 -> 验证用户是否存在 -> 获取收藏列表 -> 响应结果
    rows, total = await favorite.get_favorite_list(db, user.id)
    favorite_list = [{
        "id": news.id,
        "title": news.title,
        "description": news.description,
        "image": news.image,
        "author": news.author,
        "publish_time": news.publish_time,
        "category_id": news.category_id,
        "views": news.views,
        "favorite_time": favorite_time,
        "favorite_id": favorite_id
    } for news, favorite_time, favorite_id in rows]
    has_more = total > len(favorite_list)
    data = FavoriteListResponse(list = favorite_list, total = total, hasMore=has_more)

    return success_response(message="获取收藏列表成功", data = data)


# 清空收藏列表
@router.delete("/clear")
async def clear_favorite_list(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    # 思路：检查令牌是否有效 -> 验证用户是否存在 -> 清空收藏列表 -> 响应结果
    count = await favorite.remove_all_favorite(db, user.id)
    return success_response(message=f"成功删除{count}条收藏记录")







