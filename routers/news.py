from sqlalchemy.ext.asyncio import AsyncSession
from config.db_conf import get_db
from crud import news_cache
from fastapi import APIRouter, Depends, Query, HTTPException

router = APIRouter(prefix = "/api/news", tags = ["news"])

# 接口实现流程
# 1.模块化路由 -> API 接口规范文档
# 2.定义模型类 -> 数据库表(数据库设计文档)
# 3.在crud文件夹里创建文件，封装操作数据库的方法
# 4.在路由处理函数里面调用crud封装好的方法，响应结果



# 获取新闻分类
@router.get("/categories")
async def get_categories(db: AsyncSession = Depends(get_db), skip: int = 0, limit: int = 100):
    # 先获取新闻分类数据 -> 先定义模型类 -> 封装查询数据方法
    categories = await news_cache.get_categories(db, skip, limit)
    return {
        "code":200,
        "message":"success",
        "data":categories
    }



# 获取新闻列表
@router.get("/list")
async def get_news_list(
        db: AsyncSession = Depends(get_db),
        category_id: int = Query(..., alias="categoryId"),
        page: int = 1,
        page_size: int = Query(10, alias="pageSize", le=100),
):
    # 处理分页规则 -> 查询新闻列表 -> 计算总量 -> 计算是否还有更多 -> 响应结果
    offset = (page - 1) * page_size
    news_list = await news_cache.get_news_list(db, category_id, offset, page_size)
    total = await news_cache.get_news_count(db, category_id)
    has_more = (offset + len(news_list)) < total
    return {
        "code":200,
        "message":"success",
        "data":{
            "list":news_list,
            "total":total,
            "hasMore":has_more
        }
    }



# 获取新闻详情
@router.get("/detail")
async def get_news_detail(
        db: AsyncSession = Depends(get_db),
        news_id: int = Query(..., alias="id"),
):
    news_detail = await news_cache.get_news_detail(db, news_id)
    if not news_detail:
        raise HTTPException(status_code=404, detail="新闻不存在")

    views_res = await news_cache.increase_news_views(db, news_detail.id)
    if not views_res:
        raise HTTPException(status_code=404, detail="新闻不存在")

    related_news = await news_cache.get_related_news(db, news_detail.id, news_detail.category_id)

    return {
      "code": 200,
      "message": "success",
      "data": {
        "id": news_detail.id,
        "title": news_detail.title,
        "content": news_detail.content,
        "image": news_detail.image,
        "author": news_detail.author,
        "publishTime": news_detail.publish_time,
        "categoryId": news_detail.category_id,
        "views": news_detail.views,
        "relatedNews": related_news
      }
    }