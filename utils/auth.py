from fastapi import Header, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from crud import users
from config.db_conf import get_db

# 整合 根据Token查询用户，返回用户
async def get_current_user(db: AsyncSession = Depends(get_db), authorization: str = Header(...)):
    # Bearer XXXXX(令牌),所以按空格分割，取第二个元素
    # token = authorization.split(" ")[1]   # 方式1
    # 将授权头中的"Bearer "替换为空字符串，得到令牌
    token = authorization.replace("Bearer ", "")

    user = await users.get_user_by_token(db, token)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的令牌或已经过期的令牌")

    return user