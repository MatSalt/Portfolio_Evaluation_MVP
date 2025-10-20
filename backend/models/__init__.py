"""
Portfolio Evaluation MVP - 데이터 모델 패키지

이 패키지는 포트폴리오 분석 API의 Pydantic 데이터 모델들을 포함합니다.
"""

from .portfolio import (
    AnalysisStatus,
    AnalysisRequest,
    AnalysisResponse,
    ErrorResponse,
    SAMPLE_MARKDOWN_CONTENT,
    # 구조화된 출력 모델
    StructuredAnalysisResponse,
    PortfolioReport,
    Tab,
    DashboardContent,
    DeepDiveContent,
    AllStockScoresContent,
    KeyStockAnalysisContent,
)

# 신규: 투자 거장 모델
from .investment_masters import (
    InvestmentMastersContent,
    MasterInsight,
    BuffettAnalysis,
    SellPhase,
    HoldPhase,
    CashStrategy,
    CoreProblem,
    MarketDiagnosis,
    Closing,
    # 세부 모델들
    SellAsset,
    HoldAsset,
    HoldAssetMetrics,
    CashAllocation,
    WatchlistItem,
    MarketDiagnosisItem,
)

__all__ = [
    # 기존 포트폴리오 모델
    "AnalysisStatus",
    "AnalysisRequest", 
    "AnalysisResponse",
    "ErrorResponse",
    "SAMPLE_MARKDOWN_CONTENT",
    "StructuredAnalysisResponse",
    "PortfolioReport",
    "Tab",
    "DashboardContent",
    "DeepDiveContent",
    "AllStockScoresContent",
    "KeyStockAnalysisContent",
    # 신규: 투자 거장 모델
    "InvestmentMastersContent",
    "MasterInsight",
    "BuffettAnalysis",
    "SellPhase",
    "HoldPhase",
    "CashStrategy",
    "CoreProblem",
    "MarketDiagnosis",
    "Closing",
    "SellAsset",
    "HoldAsset",
    "HoldAssetMetrics",
    "CashAllocation",
    "WatchlistItem",
    "MarketDiagnosisItem",
]

# Forward reference 해결을 위한 model rebuild
from .portfolio import PortfolioReport, Tab
PortfolioReport.model_rebuild()
Tab.model_rebuild()
