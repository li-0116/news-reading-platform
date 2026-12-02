from datetime import datetime
from unittest import result
from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession
from models.history import History
from models.news import News

# 添加历史记录
async def add_history(db: AsyncSession, user_id: int, news_id: int):
    query = select(History).where(History.user_id == user_id, History.news_id == news_id)
    result = await db.execute(query)
    existing_history = result.scalar_one_or_none()

    # 如果浏览记录存在，则更新时间，不存在则加入到浏览记录中
    if existing_history:
        existing_history.view_time = datetime.now()
        db.add(existing_history)
        await db.commit()
        await db.refresh(existing_history)
        return existing_history
    else:
        history = History(user_id = user_id, news_id = news_id)
        db.add(history)
        await db.commit()
        await db.refresh(history)
        return history

# 获取历史记录列表
async def get_history_list(db: AsyncSession, user_id: int, page: int = 1, page_size: int = 10):
    # 计算总量
    count_query = select(func.count()).where(History.user_id == user_id)
    count_result = await db.execute(count_query)
    total = count_result.scalar_one()

    # 联表查询
    offset = (page - 1) * page_size
    query = (select(News, History.view_time)
             .join(History, News.id == History.news_id)
             .where(History.user_id == user_id)
             .order_by(History.view_time.desc())
             .offset(offset).limit(page_size)
             )
    result = await db.execute(query)
    return result.all(), total

# 删除单条历史记录
async def delete_history(db: AsyncSession, user_id: int, history_id: int):
    stmt = delete(History).where(History.user_id == user_id, History.id == history_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0

# 清空历史记录
async def clear_history(db: AsyncSession, user_id: int):
    stmt = delete(History).where(History.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()
    count = result.rowcount

    return count or 0
