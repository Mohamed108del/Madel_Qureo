"""SQLAlchemy 2.x relational models for M_ADEL_NATIVE."""

import os
import time
from sqlalchemy import (
    Boolean,
    Column,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    create_engine,
)
from sqlalchemy.orm import DeclarativeBase, relationship, sessionmaker


class Base(DeclarativeBase):
    pass


class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    account_code = Column(String(32), unique=True, nullable=False, index=True)
    diamonds = Column(Integer, nullable=False, default=5)
    locale = Column(String(8), nullable=False, default="ar")
    theme = Column(String(24), nullable=False, default="red")
    dark_mode = Column(Boolean, nullable=False, default=True)
    created_at = Column(Integer, nullable=False, default=lambda: int(time.time()))

    entitlements = relationship("Entitlement", back_populates="account", cascade="all, delete-orphan")
    transactions = relationship("WalletTransaction", back_populates="account", cascade="all, delete-orphan")
    orders = relationship("PaymentOrder", back_populates="account", cascade="all, delete-orphan")


class Entitlement(Base):
    __tablename__ = "entitlements"
    __table_args__ = (UniqueConstraint("account_id", "item_id", name="uq_entitlement_account_item"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    account_id = Column(Integer, ForeignKey("accounts.id", ondelete="CASCADE"), nullable=False, index=True)
    item_id = Column(String(32), nullable=False)
    remaining_uses = Column(Integer, nullable=False, default=1)
    source = Column(String(24), nullable=False, default="code")
    updated_at = Column(Integer, nullable=False, default=lambda: int(time.time()))

    account = relationship("Account", back_populates="entitlements")


class WalletTransaction(Base):
    __tablename__ = "wallet_transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    account_id = Column(Integer, ForeignKey("accounts.id", ondelete="CASCADE"), nullable=False, index=True)
    delta = Column(Integer, nullable=False)
    reason = Column(String(120), nullable=False)
    reference_id = Column(String(64), nullable=True)
    created_at = Column(Integer, nullable=False, default=lambda: int(time.time()))

    account = relationship("Account", back_populates="transactions")


class ActivationCode(Base):
    __tablename__ = "activation_codes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(64), unique=True, nullable=False, index=True)
    items_json = Column(Text, nullable=False)
    max_uses = Column(Integer, nullable=False, default=1)
    used_count = Column(Integer, nullable=False, default=0)
    is_active = Column(Boolean, nullable=False, default=True)
    created_by = Column(String(64), nullable=False, default="system")
    created_at = Column(Integer, nullable=False, default=lambda: int(time.time()))


class CodeRedemption(Base):
    __tablename__ = "code_redemptions"
    __table_args__ = (UniqueConstraint("code_id", "account_id", name="uq_code_account"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    code_id = Column(Integer, ForeignKey("activation_codes.id", ondelete="CASCADE"), nullable=False, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id", ondelete="CASCADE"), nullable=False, index=True)
    redeemed_at = Column(Integer, nullable=False, default=lambda: int(time.time()))


class PaymentOrder(Base):
    __tablename__ = "payment_orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(String(32), unique=True, nullable=False, index=True)
    idempotency_key = Column(String(96), unique=True, nullable=False, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id", ondelete="CASCADE"), nullable=False, index=True)
    sender_phone = Column(String(32), nullable=False)
    package_title = Column(String(200), nullable=False)
    items_json = Column(Text, nullable=False)
    amount_egp = Column(Integer, nullable=False)
    screenshot_path = Column(String(255), nullable=True)
    status = Column(String(24), nullable=False, default="pending", index=True)
    review_note = Column(String(255), nullable=True)
    reviewed_by = Column(String(64), nullable=True)
    created_at = Column(Integer, nullable=False, default=lambda: int(time.time()))
    reviewed_at = Column(Integer, nullable=True)

    account = relationship("Account", back_populates="orders")


class JobRecord(Base):
    __tablename__ = "job_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String(40), unique=True, nullable=False, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id", ondelete="CASCADE"), nullable=False, index=True)
    course_key = Column(String(48), nullable=False)
    label = Column(String(160), nullable=False)
    mode = Column(String(24), nullable=False, default="free")
    status = Column(String(24), nullable=False, default="queued", index=True)
    progress_pct = Column(Integer, nullable=False, default=0)
    steps_json = Column(Text, nullable=False, default="[]")
    events_json = Column(Text, nullable=False, default="[]")
    created_at = Column(Integer, nullable=False, default=lambda: int(time.time()))
    finished_at = Column(Integer, nullable=True)


class AdminUser(Base):
    __tablename__ = "admin_users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(32), nullable=False, default="superadmin")
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(Integer, nullable=False, default=lambda: int(time.time()))


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    actor = Column(String(64), nullable=False)
    action = Column(String(64), nullable=False, index=True)
    target_type = Column(String(48), nullable=False)
    target_id = Column(String(64), nullable=False)
    details_json = Column(Text, nullable=False, default="{}")
    created_at = Column(Integer, nullable=False, default=lambda: int(time.time()))


def create_db(database_url: str | None = None):
    url = database_url or os.environ.get("DATABASE_URL", "sqlite:///m_adel_native.db")
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    engine = create_engine(url, connect_args=connect_args, future=True)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    return engine, SessionLocal
