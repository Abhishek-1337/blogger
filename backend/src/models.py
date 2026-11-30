from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, Text, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    google_sub: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    email: Mapped[str] = mapped_column(Text, nullable=False, default="")
    name: Mapped[str] = mapped_column(Text, nullable=False, default="")
    picture: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class LlmUsageEvent(Base):
    __tablename__ = "llm_usage_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True, index=True
    )
    search_entry_id: Mapped[int | None] = mapped_column(
        ForeignKey("search_entries.id"), nullable=True, index=True
    )
    query: Mapped[str] = mapped_column(Text, nullable=False, default="")
    stage: Mapped[str] = mapped_column(Text, nullable=False, default="")
    model: Mapped[str] = mapped_column(Text, nullable=False, default="")
    prompt_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    completion_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    latency_ms: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class RegeneratedContent(Base):
    __tablename__ = "regenerated_contents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    search_entry_id: Mapped[int] = mapped_column(
        ForeignKey("search_entries.id"), nullable=False, index=True
    )
    research_brief: Mapped[str] = mapped_column(Text, nullable=False, default="")
    outline: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    sections: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    outline_approved: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    outline_revisions: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    outline_feedback: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    search_entry: Mapped["SearchEntry"] = relationship(back_populates="regenerated_responses")


class BlogContent(Base):
    __tablename__ = "blog_contents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hashed_key: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    query: Mapped[str] = mapped_column(Text, nullable=False)
    research_brief: Mapped[str] = mapped_column(Text, nullable=False, default="")
    outline: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    sections: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    outline_approved: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    outline_revisions: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    outline_feedback: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    last_updated: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class SearchEntry(Base):
    __tablename__ = "search_entries"
    __table_args__ = (
        UniqueConstraint("user_id", "content_id", name="uq_search_entries_user_content"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True, index=True
    )
    content_id: Mapped[int] = mapped_column(
        ForeignKey("blog_contents.id"), nullable=False, index=True
    )
    query: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    content: Mapped[BlogContent] = relationship(lazy="joined")
    regenerated_responses: Mapped[list["RegeneratedContent"]] = relationship(
        back_populates="search_entry", cascade="all, delete-orphan"
    )
