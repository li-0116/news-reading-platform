from typing import List, Dict, Any, Optional

from config.cache_conf import get_json_cache, set_cache

CATEGORIES_KEY = 'news:categories'
NEWS_LIST_PREFIX = 'news:list:'
NEWS_DETAIL_PREFIX = 'news:detail:'
NEWS_RELATED_NEWS_PREFIX = 'news:related_news:'


# 获取新闻缓存数据
async def get_cached_categories():
    return await get_json_cache(CATEGORIES_KEY)


# 写入新闻分类缓存：缓存数据，过期时间
# 分类： 配置 7200； 列表 600； 详情 1800； 验证码 120 -- 数据越稳定，缓存时间越长
async def set_cached_categories(data: List[Dict[str, Any]], expire: int = 7200):
    await set_cache(CATEGORIES_KEY, data, expire)



# 写入缓存-新闻列表 key = 'news:list:{category_id}:页码:每页数量'
async def set_cached_news_list(category_id: Optional[int], page: int, page_size: int, news_list: List[Dict[str, Any]], expire: int = 1800):
    category_part = f'{category_id}:' if category_id else 'all'
    key = f'{NEWS_LIST_PREFIX}{category_part}{page}:{page_size}'
    return await set_cache(key, news_list, expire)

# 获取缓存-新闻列表
async def get_cached_news_list(category_id: Optional[int], page: int, page_size: int):
    category_part = f'{category_id}:' if category_id else 'all'
    key = f'{NEWS_LIST_PREFIX}{category_part}{page}:{page_size}'
    return await get_json_cache(key)


# 写入缓存-新闻详情 key = 'news:detail:{news_id}'
async def set_cached_news_detail(news_id: int, news_detail: Dict[str, Any], expire: int = 1800):
    key = f'{NEWS_DETAIL_PREFIX}{news_id}'
    return await set_cache(key, news_detail, expire)

# 获取缓存-新闻详情
async def get_cached_news_detail(news_id: int):
    key = f'{NEWS_DETAIL_PREFIX}{news_id}'
    return await get_json_cache(key)

# 写入缓存-相关新闻
async def set_cached_related_news(news_id: int, related_news: List[Dict[str, Any]], expire: int = 1800):
    key = f'{NEWS_RELATED_NEWS_PREFIX}{news_id}'
    return await set_cache(key, related_news, expire)

# 获取缓存-相关新闻
async def get_cached_related_news(news_id: int):
    key = f'{NEWS_RELATED_NEWS_PREFIX}{news_id}'
    return await get_json_cache(key)