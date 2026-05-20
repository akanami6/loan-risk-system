"""数据访问层 — 统一导出"""
from app.repository.user_repo import UserRepository
from app.repository.customer_repo import CustomerRepository

__all__ = ["UserRepository", "CustomerRepository"]
