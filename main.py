from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional

from database import get_db
from auth import hash_password, verify_password, create_access_token, get_current_user
from models import User, Advisor, AdvisorService, Gender, ServiceType, AdvisorStatus
from schemas import (
    UserRegisterIn, UserLoginIn, TokenOut, UserOut, UserUpdateIn,
    AdvisorRegisterIn, AdvisorOut, AdvisorUpdateIn, AdvisorServiceIn,
    AdvisorListQuery
)

app = FastAPI(title="顾问管理系统", version="1.0.0")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/auth/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register_user(user_data: UserRegisterIn, db: Session = Depends(get_db)):
    """用户注册"""
    # 检查邮箱是否已存在
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已被注册"
        )
    
    # 检查手机号是否已存在（如果提供了手机号）
    if user_data.phone:
        existing_phone = db.query(User).filter(User.phone == user_data.phone).first()
        if existing_phone:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="手机号已被注册"
            )
    
    # 创建新用户
    user = User(
        email=user_data.email,
        phone=user_data.phone,
        password_hash=hash_password(user_data.password),
        name=user_data.name,
        gender=Gender.unspecified
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return user

@app.post("/auth/login", response_model=TokenOut)
async def login(login_data: UserLoginIn, db: Session = Depends(get_db)):
    """用户登录"""
    user = db.query(User).filter(
        User.email == login_data.email, 
        User.is_active == True
    ).first()
    
    if not user or not verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="邮箱或密码错误"
        )
    
    access_token = create_access_token(str(user.id))
    
    return TokenOut(accessToken=access_token)

@app.get("/users/me", response_model=UserOut)
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取当前用户信息"""
    return current_user

@app.put("/users/me", response_model=UserOut)
async def update_current_user_info(
    user_data: UserUpdateIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """修改当前用户信息"""
    update_data = user_data.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(current_user, field, value)
    
    db.commit()
    db.refresh(current_user)
    
    return current_user

@app.post("/advisors/register", response_model=AdvisorOut, status_code=status.HTTP_201_CREATED)
async def register_advisor(
    advisor_data: AdvisorRegisterIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """注册成为顾问"""
    if current_user.is_advisor:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户已经是顾问"
        )
    
    # 检查显示名是否已存在
    existing_advisor = db.query(Advisor).filter(
        Advisor.display_name == advisor_data.displayName
    ).first()
    
    if existing_advisor:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="显示名已被使用"
        )
    
    # 创建顾问
    advisor = Advisor(
        user_id=current_user.id,
        display_name=advisor_data.displayName,
        headline=advisor_data.headline,
        about_me=advisor_data.aboutMe,
        work_experience_years=advisor_data.workExperienceYears or 0,
        status=AdvisorStatus.out_of_service
    )
    
    db.add(advisor)
    
    # 更新用户状态
    current_user.is_advisor = True
    
    # 添加服务设置
    if advisor_data.services:
        for service_data in advisor_data.services:
            service = AdvisorService(
                advisor=advisor,
                service_type=service_data.serviceType,
                is_enabled=service_data.isEnabled,
                price_cents=service_data.priceCents
            )
            db.add(service)
    
    db.commit()
    db.refresh(advisor)
    
    return advisor

@app.get("/advisors/me", response_model=AdvisorOut)
async def get_current_advisor_info(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取当前顾问信息"""
    if not current_user.is_advisor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不是顾问"
        )
    
    advisor = db.query(Advisor).filter(Advisor.user_id == current_user.id).first()
    if not advisor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="顾问信息不存在"
        )
    
    return advisor

@app.put("/advisors/me", response_model=AdvisorOut)
async def update_current_advisor_info(
    advisor_data: AdvisorUpdateIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """修改当前顾问信息"""
    if not current_user.is_advisor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不是顾问"
        )
    
    advisor = db.query(Advisor).filter(Advisor.user_id == current_user.id).first()
    if not advisor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="顾问信息不存在"
        )
    
    # 更新基本信息
    update_data = advisor_data.model_dump(exclude_unset=True, exclude={"services"})
    for field, value in update_data.items():
        setattr(advisor, field, value)
    
    # 更新服务设置
    if advisor_data.services is not None:
        # 删除现有服务
        db.query(AdvisorService).filter(AdvisorService.advisor_id == advisor.id).delete()
        
        # 添加新服务
        for service_data in advisor_data.services:
            service = AdvisorService(
                advisor_id=advisor.id,
                service_type=service_data.serviceType,
                is_enabled=service_data.isEnabled,
                price_cents=service_data.priceCents
            )
            db.add(service)
    
    db.commit()
    db.refresh(advisor)
    
    return advisor

@app.get("/advisors", response_model=List[AdvisorOut])
async def list_advisors(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    service_type: Optional[ServiceType] = Query(None, description="服务类型筛选"),
    keyword: Optional[str] = Query(None, description="关键字搜索"),
    status_filter: Optional[AdvisorStatus] = Query(None, description="状态筛选"),
    db: Session = Depends(get_db)
):
    """获取顾问列表"""
    query = db.query(Advisor).filter(Advisor.status == AdvisorStatus.in_service)
    
    # 状态筛选
    if status_filter:
        query = query.filter(Advisor.status == status_filter)
    
    # 关键字搜索
    if keyword:
        like_pattern = f"%{keyword}%"
        query = query.filter(
            (Advisor.display_name.ilike(like_pattern)) |
            (Advisor.headline.ilike(like_pattern)) |
            (Advisor.about_me.ilike(like_pattern))
        )
    
    # 服务类型筛选
    if service_type:
        query = query.join(AdvisorService).filter(
            AdvisorService.service_type == service_type,
            AdvisorService.is_enabled == True
        )
    
    # 分页
    advisors = query.order_by(Advisor.created_at.desc())\
        .offset((page - 1) * page_size)\
        .limit(page_size)\
        .all()
    
    return advisors

@app.get("/")
async def root():
    return {
        "message": "顾问管理系统API",
        "version": "1.0.0",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)