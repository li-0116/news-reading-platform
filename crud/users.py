from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update


from models.users import User, UserToken
from schemas.users import UserRequest, UpdateUserRequest, UpdatePasswordRequest
from utils.security import get_hash_password, verify_password
import uuid


# 根据用户名查询数据库
async def get_user_by_username(db: AsyncSession, username: str):
    query = select(User).where(User.username == username)
    result = await db.execute(query)
    return result.scalar_one_or_none()


# 创建用户
async def create_user(db: AsyncSession, user_data: UserRequest):
    # 先密码加密处理
    hashed_password = get_hash_password(user_data.password)
    user = User(username=user_data.username, password=hashed_password)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


# 生成token
async def create_token(db: AsyncSession, user_id: int):
    # 生成token -> 设置过期时间 -> 查询数据库当前用户是否有Token -> 有：更新；无：创建
    token = str(uuid.uuid4())
    expires_at = datetime.now() + timedelta(days=7)
    query = select(UserToken).where(UserToken.user_id == user_id)
    result = await db.execute(query)
    user_token = result.scalar_one_or_none()
    if user_token:
        user_token.token = token
        user_token.expires_at = expires_at
    else:
        user_token = UserToken(user_id=user_id, token=token, expires_at=expires_at)
        db.add(user_token)
        await db.commit()

    return token


# 验证用户名和密码
async def authenticate_user(db: AsyncSession, user_input: UserRequest):
    user = await get_user_by_username(db, user_input.username)
    if not user:
        return None
    if not verify_password(user_input.password, user.password):
        return None

    return user


# 根据 Token查询用户：验证Token -> 获取用户信息
async def get_user_by_token(db: AsyncSession, token: str):
    query = select(UserToken).where(UserToken.token == token)
    result = await db.execute(query)
    db_token = result.scalar_one_or_none()

    if not db_token or db_token.expires_at < datetime.now():
        return None
    query = select(User).where(User.id == db_token.user_id)
    result = await db.execute(query)
    return result.scalar_one_or_none()


# 更新用户信息: 根据用户名查询用户 -> 验证用户是否存在 -> 更新用户信息 -> 获取更新后的用户信息 -> 响应结果
async def update_user_info(db: AsyncSession, user_data: UpdateUserRequest, username: str):
    # 没有设置值的不更新
    query = update(User).where(User.username == username).values(**user_data.model_dump(
        exclude_unset=True,
        exclude_none=True
    ))
    result = await db.execute(query)
    await db.commit()

    # 检查更新
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 获取更新后用户信息
    update_user = await get_user_by_username(db, username)
    return update_user


# 修改密码：根据用户名查询用户 -> 验证用户是否存在 -> 验证旧密码 -> 修改密码 -> 获取更新后的用户信息 -> 响应结果
async def update_password(db: AsyncSession, password_data: UpdatePasswordRequest, username: str):
    user = await get_user_by_username(db, username)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    if not verify_password(password_data.old_password, user.password):
        raise HTTPException(status_code=400, detail="旧密码错误")
    hashed_new_password = get_hash_password(password_data.new_password)
    query = update(User).where(User.username == username).values(password=hashed_new_password)
    result = await db.execute(query)
    await db.commit()
    return True