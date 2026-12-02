from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update

from cache.news_cache import get_cached_categories, set_cached_categories, get_cached_news_list, set_cached_news_list, \
    get_cached_news_detail, set_cached_news_detail, get_cached_related_news, set_cached_related_news
from models.news import Category, News

async def get_categories(db:AsyncSession, skip: int = 0, limit: int = 100):
    # 先从缓存中获取数据
    cached_categories = await get_cached_categories()
    if cached_categories:
        return cached_categories

    stmt = select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    categories = result.scalars().all()

    # 写入缓存
    if categories:
        categories = jsonable_encoder(categories)
        await set_cached_categories(categories)

    # 返回数据
    return categories

async def get_news_list(
        db: AsyncSession,
        category_id: int,
        skip: int = 0,
        limit: int = 10
):
    # 先从缓存中获取数据
    page = (skip // limit) + 1
    cached_news_list = await get_cached_news_list(category_id, page, limit)
    if cached_news_list:
        # 需要ORM格式
        return [News(**news) for news in cached_news_list]

    # 查询指定分类下所有新闻
    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    result = await db.execute(stmt)
    news_list = result.scalars().all()

    # 写入缓存
    if news_list:
        news_list = jsonable_encoder(news_list)
        await set_cached_news_list(category_id, page, limit, news_list)

    return news_list

async def get_news_count(
        db: AsyncSession,
        category_id: int
):
    stmt = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stmt)
    return result.scalar_one() # 只能有一个结果，否则报错

async def get_news_detail(
        db: AsyncSession,
        news_id: int
):
    news_detail = await get_cached_news_detail(news_id)
    if news_detail:
        return News(**news_detail)
    stmt = select(News).where(News.id == news_id)
    result = await db.execute(stmt)
    news_detail = result.scalar_one_or_none()
    if news_detail:
        news_detail_json = jsonable_encoder(news_detail)
        await set_cached_news_detail(news_id, news_detail_json)
    return news_detail

async def increase_news_views(
        db: AsyncSession,
        news_id: int
):
    stmt = update(News).where(News.id == news_id).values(views=News.views + 1)
    result = await db.execute(stmt)
    await db.commit()

    # 更新 -> 检查数据库是否命中了数据 -> 命中就返回Ture
    return result.rowcount > 0

async def get_related_news(
        db: AsyncSession,
        news_id: int,
        category_id: int,
        limit: int = 5
):
    # 先从缓存中获取数据
    cached_related_news = await get_cached_related_news(news_id)
    if cached_related_news:
       related_news = [News(**news) for news in cached_related_news]
    else:
        # order_by排序 -> 按时间和浏览量排序
        stmt = select(News).where(News.id != news_id, News.category_id == category_id).order_by(News.views.desc(), News.publish_time.desc()).limit(limit)
        result = await db.execute(stmt)
        # return result.scalars().all()
        related_news = result.scalars().all()
    # 写入缓存
    if related_news:
        related_news_json = jsonable_encoder(related_news)
        await set_cached_related_news(news_id, related_news_json)
    # 列表推导式，推导出新闻核心数据，然后再return
    related_news =  [{
        "id": news_detail.id,
        "title": news_detail.title,
        "content": news_detail.content,
        "image": news_detail.image,
        "author": news_detail.author,
        "publishTime": news_detail.publish_time,
        "categoryId": news_detail.category_id,
        "views": news_detail.views
      } for news_detail in related_news]


    return related_news