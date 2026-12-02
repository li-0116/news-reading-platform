from sqlalchemy.ext.asyncio import AsyncSession
from config.db_conf import get_db
from crud import users
from fastapi import APIRouter, Depends, HTTPException, status

from models.users import User
from schemas.users import UserRequest, UserAuthResponse, UserInfoResponse, UpdateUserRequest, UpdatePasswordRequest
from utils.response import success_response
from utils.auth import get_current_user

router = APIRouter(prefix = "/api/user", tags = ["user"])

# 用户注册
@router.post("/register")
async def register(user_data: UserRequest, db: AsyncSession = Depends(get_db)):
    # 思路：验证用户是否存在 -> 创建用户 -> 生成Token -> 响应结果
    existing_user = await users.get_user_by_username(db, user_data.username)
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户已存在")
    user = await users.create_user(db, user_data)

    token = await users.create_token(db, user.id)

    # return {
    #   "code": 200,
    #   "message": "注册成功",
    #   "data": {
    #     "token": token,
    #     "userInfo": {
    #       "id": user.id,
    #       "username": user.username,
    #       "bio": user.bio,
    #       "avatar": user.avatar
    #     }
    #   }
    # }
    response_data = UserAuthResponse(token = token, userInfo = UserInfoResponse.model_validate(user))

    return success_response(message="注册成功", data = response_data)

# 用户登录
@router.post("/login")
async def login(user_data: UserRequest, db: AsyncSession = Depends(get_db)):
    # 思路：验证用户是否存在 -> 验证密码 -> 生成Token -> 响应结果
    user = await users.authenticate_user(db, user_data)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    token = await users.create_token(db, user.id)
    response_data = UserAuthResponse(token = token, userInfo = UserInfoResponse.model_validate(user))
    return success_response(message="登录成功", data=response_data)

# 获取用户信息
@router.get("/info")
async def get_user_info(user: User = Depends(get_current_user)):
    # 思路：检查令牌是否有效 -> 查询用户信息 -> 响应结果
    return success_response(message="获取用户信息成功", data=UserInfoResponse.model_validate(user))

# 修改用户信息
@router.put("/update")
async def update_user_info(user_data: UpdateUserRequest, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    # 思路：检查令牌是否有效 -> 验证用户是否存在 -> 修改用户信息(用户输入数据提交 -> 请求体参数 -> 定义pydantic模型类) -> 响应结果
    user = await users.update_user_info(db, user_data, user.username)
    return success_response(message="修改用户信息成功", data=UserInfoResponse.model_validate(user))

# 修改密码
@router.put("/password")
async def update_password(password_data: UpdatePasswordRequest, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    # 思路：检查令牌是否有效 -> 验证用户是否存在 -> 验证旧密码 -> 修改密码 -> 响应结果
    update_password_res = await users.update_password(db, password_data, user.username)
    if not update_password_res:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="修改密码失败，请稍后重试！")
    return success_response(message="修改密码成功")