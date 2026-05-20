"""客户数据访问层 — 封装 Customer 模型的数据库操作

所有 Customer 表的 CRUD 操作集中于此，Service 层通过本层访问数据库。
"""
from app.extensions import db
from app.models import Customer


class CustomerRepository:
    """客户仓储 — 数据访问抽象层

    设计原则:
      - 只负责数据库操作，不包含业务逻辑
      - 返回 ORM 对象或原生数据，不做格式转换
      - 异常向上层抛出，由 API 层统一处理
    """

    # ======================== 查询 ========================

    @staticmethod
    def find_by_id(customer_id):
        """按 ID 查询单个客户"""
        return Customer.query.get(customer_id)

    @staticmethod
    def find_all(search="", risk_level="", page=1, per_page=10):
        """分页查询客户列表

        Args:
            search: 按姓名/手机号模糊搜索
            risk_level: 按风险等级筛选（A/B/C/D/E）
            page: 页码
            per_page: 每页条数
        Returns:
            (items, total) 元组
        """
        query = Customer.query

        if search:
            query = query.filter(
                db.or_(
                    Customer.name.contains(search),
                    Customer.phone.contains(search),
                )
            )

        if risk_level and risk_level in "ABCDE":
            query = query.filter(Customer.risk_level == risk_level)

        query = query.order_by(Customer.created_at.desc())

        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        return pagination.items, pagination.total

    @staticmethod
    def find_all_raw():
        """获取全部客户（不分页，供统计使用）"""
        return Customer.query.all()

    @staticmethod
    def count_by_level(level):
        """按风险等级统计数量"""
        return Customer.query.filter_by(risk_level=level).count()

    @staticmethod
    def count_today():
        """统计今日新增"""
        from datetime import datetime
        today = datetime.utcnow().date()
        return Customer.query.filter(
            db.func.date(Customer.created_at) == today
        ).count()

    @staticmethod
    def avg_score():
        """计算平均风险评分"""
        result = db.session.query(db.func.avg(Customer.risk_score)).scalar()
        return round(result, 1) if result else 0

    @staticmethod
    def count_overdue():
        """统计有逾期记录的客户数"""
        return Customer.query.filter(Customer.late_payments > 0).count()

    @staticmethod
    def find_high_risk(limit=10):
        """查询高风险客户（D/E级 + 逾期≥3次）

        Args:
            limit: 最多返回条数
        """
        return Customer.query.filter(
            db.or_(
                Customer.risk_level.in_(["D", "E"]),
                Customer.late_payments >= 3,
            )
        ).order_by(Customer.risk_score.asc()).limit(limit).all()

    @staticmethod
    def find_by_month(month_label):
        """按月份查询客户"""
        return Customer.query.filter(
            db.func.strftime("%Y-%m", Customer.created_at) == month_label
        ).all()

    # ======================== 写操作 ========================

    @staticmethod
    def create(data):
        """创建新客户"""
        customer = Customer(**data)
        db.session.add(customer)
        db.session.commit()
        return customer

    @staticmethod
    def update(customer, data):
        """更新客户字段

        Args:
            customer: Customer ORM 对象
            data: dict，待更新的字段键值对
        """
        for field, value in data.items():
            if hasattr(customer, field):
                setattr(customer, field, value)
        db.session.commit()
        return customer

    @staticmethod
    def delete(customer):
        """删除客户"""
        db.session.delete(customer)
        db.session.commit()

    @staticmethod
    def total_count():
        """客户总数"""
        return Customer.query.count()
