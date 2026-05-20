"""数据统计 API — 风控仪表盘所有数据接口"""
from flask import Blueprint, request
from app.middleware.auth import jwt_required
from app.services.statistics_service import StatisticsService
from app.utils.response import success

stats_bp = Blueprint("statistics", __name__, url_prefix="/api/statistics")


@stats_bp.route("/overview", methods=["GET"])
@jwt_required
def get_overview():
    """系统概览 KPI 数据"""
    return success(StatisticsService.get_overview())


@stats_bp.route("/charts", methods=["GET"])
@jwt_required
def get_charts():
    """多维度图表数据"""
    return success(StatisticsService.get_charts())


@stats_bp.route("/heatmap", methods=["GET"])
@jwt_required
def get_heatmap():
    """风险热力图 — 年龄 × 收入交叉分析"""
    return success(StatisticsService.get_heatmap())


@stats_bp.route("/high-risk", methods=["GET"])
@jwt_required
def get_high_risk():
    """高风险客户列表"""
    limit = request.args.get("limit", 10, type=int)
    return success(StatisticsService.get_high_risk(limit=min(limit, 50)))


@stats_bp.route("/portfolio", methods=["GET"])
@jwt_required
def get_portfolio():
    """资产组合健康度"""
    return success(StatisticsService.get_portfolio())


@stats_bp.route("/export", methods=["GET"])
@jwt_required
def export_data():
    """导出全部客户数据"""
    return success(StatisticsService.export_customers())
