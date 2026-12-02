from datetime import datetime
from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, String
from sqlalchemy import Index
from typing import Optional
from sqlalchemy import Text
from models.base import Base

class TimeStampedBase(Base):
    __abstract__ = True  # 表示这是一个抽象类，不会被创建为表

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")


class Category(TimeStampedBase):
    __tablename__ = "news_category"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="分类ID")
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="分类名称")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="排序")

    def __repr__(self):
        return f"<Category(id={self.id}, name={self.name}, sort_order={self.sort_order})>"


class News(TimeStampedBase):
    __tablename__ = "news"
    __table_args__ = (
        Index('fk_news_category_idx', 'category_id'), # 高频查询场景
        Index('idx_publish_time', 'publish_time'), # 按发布时间排序
    )

    content: Mapped[str] = mapped_column(Text, nullable=False, comment="新闻内容")
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="新闻ID")
    author: Mapped[Optional[str]] = mapped_column(String(50), comment="作者")
    views: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="浏览量")
    image: Mapped[Optional[str]] = mapped_column(String(255), comment="封面图片URL")
    title: Mapped[str] = mapped_column(String(255), nullable=False, comment="新闻标题")
    description: Mapped[Optional[str]] = mapped_column(String(500), comment="新闻摘要")
    category_id: Mapped[int] = mapped_column(Integer, ForeignKey('news_category.id'), comment="分类ID")
    publish_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="发布时间")

    def __repr__(self):
        return f"<News(id={self.id}, title='{self.title}', views={self.views})>"
