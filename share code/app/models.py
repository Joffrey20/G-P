from __future__ import annotations

from __future__ import annotations

from datetime import datetime

from flask_login import UserMixin
from sqlalchemy import UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db, login_manager


class Follow(db.Model):
    __tablename__ = "follows"
    follower_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    followed_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, default=datetime.utcnow, nullable=False
    )

    __table_args__ = (
        UniqueConstraint("follower_id", "followed_id", name="uq_follow_pair"),
    )


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(db.String(64), unique=True, nullable=False, index=True)
    email: Mapped[str] = mapped_column(db.String(128), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(db.String(256), nullable=False)
    role: Mapped[str] = mapped_column(db.String(32), default="user", nullable=False)
    avatar: Mapped[str | None] = mapped_column(db.String(256), nullable=True)
    bio: Mapped[str | None] = mapped_column(db.Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )

    notes: Mapped[list["Note"]] = relationship(
        back_populates="author", cascade="all, delete-orphan", lazy="dynamic"
    )
    comments: Mapped[list["Comment"]] = relationship(
        back_populates="author", cascade="all, delete-orphan"
    )

    following: Mapped[list["User"]] = relationship(
        "User",
        secondary="follows",
        primaryjoin=id == Follow.follower_id,
        secondaryjoin=id == Follow.followed_id,
        backref="followers",
        lazy="dynamic",
    )

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class Note(db.Model):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(db.String(200), nullable=False)
    content: Mapped[str | None] = mapped_column(db.Text, nullable=True)
    markdown_content: Mapped[str | None] = mapped_column(db.Text, nullable=True)
    tags: Mapped[str | None] = mapped_column(db.Text, nullable=True)  # 逗号分隔或存储 JSON 字符串
    category: Mapped[str | None] = mapped_column(db.String(64), nullable=True)
    status: Mapped[str] = mapped_column(db.String(32), default="draft", nullable=False)
    is_public: Mapped[bool] = mapped_column(db.Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    author: Mapped["User"] = relationship(back_populates="notes")
    comments: Mapped[list["Comment"]] = relationship(
        back_populates="note", cascade="all, delete-orphan"
    )
    histories: Mapped[list["NoteHistory"]] = relationship(
        back_populates="note", cascade="all, delete-orphan", order_by="NoteHistory.version"
    )

    @property
    def tags_list(self) -> list[str]:
        if not self.tags:
            return []
        return [tag.strip() for tag in self.tags.split(",") if tag.strip()]

    @tags_list.setter
    def tags_list(self, values: list[str]) -> None:
        self.tags = ",".join({tag.strip() for tag in values if tag.strip()})


class Comment(db.Model):
    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(primary_key=True)
    note_id: Mapped[int] = mapped_column(db.Integer, db.ForeignKey("notes.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    content: Mapped[str] = mapped_column(db.Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, default=datetime.utcnow, nullable=False
    )

    note: Mapped["Note"] = relationship(back_populates="comments")
    author: Mapped["User"] = relationship(back_populates="comments")


class NoteHistory(db.Model):
    __tablename__ = "note_histories"

    id: Mapped[int] = mapped_column(primary_key=True)
    note_id: Mapped[int] = mapped_column(db.Integer, db.ForeignKey("notes.id", ondelete="CASCADE"), nullable=False, index=True)
    version: Mapped[int] = mapped_column(db.Integer, nullable=False)
    content: Mapped[str] = mapped_column(db.Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, default=datetime.utcnow, nullable=False
    )

    note: Mapped["Note"] = relationship(back_populates="histories")

    __table_args__ = (
        UniqueConstraint("note_id", "version", name="uq_note_version"),
    )


@login_manager.user_loader
def load_user(user_id: str) -> User | None:
    return User.query.get(int(user_id))

