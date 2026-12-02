from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from crud import history
from config.db_conf import get_db
from models.users import User
from schemas.history import HistoryAddRequest, HistoryListResponse
from utils.auth import get_current_user
from utils.response import success_response

router = APIRouter(prefix="/api/history", tags=["history"])

# 添加历史记录
@router.post("/add")
async def add_history(data: HistoryAddRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    history_res = await history.add_history(db, user.id, data.news_id)
    return success_response(message="添加成功", data=history_res)

# 获取历史记录
@router.get("/list")
async def get_history(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows, total = await history.get_history_list(db, user.id)
    history_list = [
        {
            "id": news.id,
            "title": news.title,
            "image": news.image,
            "author": news.author,
            "publishTime": news.publish_time,
            "categoryId": news.category_id,
            "views": news.views,
            "view_time": view_time
        } for news, view_time in rows
    ]
    has_more = total > len(history_list)
    data = HistoryListResponse(list=history_list, total=total, hasMore=has_more)

    return success_response(message="获取成功", data=data)

# 删除单条历史记录
@router.delete("/delete/{history_id}")
async def delete_history(history_id: int, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await history.delete_history(db, user_id=user.id, history_id=history_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="历史记录不存在")
    return success_response(message="删除成功")


# 清空历史记录
@router.delete("/clear")
async def clear_history(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    count = await history.clear_history(db, user.id)
    return success_response(message=f"成功删除{count}条历史记录")

