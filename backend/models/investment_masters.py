"""
투자 거장 인사이트 모델

Phase 1 MVP: Warren Buffett (워렌 버핏) 가치투자 관점
Phase 2+: Peter Lynch, Ray Dalio, Benjamin Graham 추가 예정

이 모듈은 '거장의 시선' 기능을 위한 Pydantic 모델들을 정의합니다.
portfolio.py와 분리하여 단일 책임 원칙(SRP)을 준수합니다.
"""

from pydantic import BaseModel, Field
from typing import List, Optional

# Phase 1: 매도 자산 (SELL)
class SellAsset(BaseModel):
    """매도할 자산"""
    name: str = Field(..., description="자산명 (예: Direxion Daily 20+ Year Treasury Bull 3X Shares (TMF))")
    reason: str = Field(..., description="매도 이유")
    profitLoss: str = Field(..., description="손익 (예: -$3,400.96)")

class SellPhase(BaseModel):
    """Phase 1: 즉시 청산"""
    assets: List[SellAsset] = Field(..., description="매도할 자산 목록")
    totalLiquidation: str = Field(..., description="총 청산 예상 금액 (예: $22,946)")
    breakdown: List[str] = Field(..., description="청산 금액 상세 내역")

# Phase 2: 보유 및 재평가 (HOLD)
class HoldAssetMetrics(BaseModel):
    """보유 자산의 메트릭스"""
    name: str = Field(..., description="메트릭 이름 (예: ROE, PER, PBR)")
    value: str = Field(..., description="메트릭 값 (예: 44.77%)")
    color: str = Field(..., description="색상 (green, blue, amber, red)")

class HoldAsset(BaseModel):
    """보유할 자산"""
    name: str = Field(..., description="자산명")
    currentHolding: str = Field(..., description="현재 보유량 (예: 현재 10주)")
    action: str = Field(..., description="조치 (보유, 보유 및 비중 확대)")
    description: str = Field(..., description="상세 설명")
    metrics: Optional[List[HoldAssetMetrics]] = Field(None, description="주요 메트릭스")

class HoldPhase(BaseModel):
    """Phase 2: 보유 및 재평가"""
    assets: List[HoldAsset] = Field(..., description="보유할 자산 목록")

# Phase 3: 현금 운용 전략
class CashAllocation(BaseModel):
    """현금 배분"""
    category: str = Field(..., description="카테고리 (즉시 투자, 조건부 매수, 대기 현금)")
    percentage: str = Field(..., description="비율 (예: 10%)")
    amount: str = Field(..., description="금액 (예: $2,295)")
    description: str = Field(..., description="설명")
    color: str = Field(..., description="색상 (blue, amber, green)")

class WatchlistItem(BaseModel):
    """감시 목록 종목"""
    name: str = Field(..., description="종목명")
    targetPrice: str = Field(..., description="목표가")
    currentPrice: str = Field(..., description="현재가")

class CashStrategy(BaseModel):
    """Phase 3: 현금 운용 전략"""
    marketJudgment: str = Field(..., description="시장 판단 (고평가/적정/저평가)")
    marketJudgmentDescription: str = Field(..., description="시장 판단 근거")
    totalCash: str = Field(..., description="총 청산 자금 (예: $22,946)")
    allocations: List[CashAllocation] = Field(..., description="배분 계획")
    watchlist: List[WatchlistItem] = Field(..., description="매수 감시 목록")

# 핵심 문제점
class CoreProblem(BaseModel):
    """핵심 문제점"""
    number: int = Field(..., description="문제 번호 (1, 2, 3)")
    title: str = Field(..., description="문제 제목")
    content: str = Field(..., description="문제 내용")
    buffettQuote: str = Field(..., description="워렌 버핏 명언")
    severity: str = Field(..., description="심각도 (위험, 주의)")

# 시장 진단
class MarketDiagnosisItem(BaseModel):
    """시장 진단 항목"""
    title: str = Field(..., description="항목 제목 (S&P 500, 금리, 주요 리스크)")
    content: str = Field(..., description="내용")

class MarketDiagnosis(BaseModel):
    """시장 진단"""
    items: List[MarketDiagnosisItem] = Field(..., description="진단 항목들")
    conclusion: str = Field(..., description="결론")
    conclusionDetail: str = Field(..., description="결론 상세 설명")

# 마무리
class Closing(BaseModel):
    """마무리"""
    coreMessage: str = Field(..., description="핵심 메시지")
    quote: str = Field(..., description="명언")
    author: str = Field(..., description="저자 (워렌 버핏)")
    postscript: str = Field(..., description="P.S. 추가 조언")

# 거장 인사이트 통합
class BuffettAnalysis(BaseModel):
    """워렌 버핏 분석 전체"""
    sellPhase: SellPhase
    holdPhase: HoldPhase
    cashStrategy: CashStrategy
    coreProblems: List[CoreProblem] = Field(..., min_length=3, max_length=3)
    marketDiagnosis: MarketDiagnosis
    closing: Closing

class MasterInsight(BaseModel):
    """개별 투자 거장의 인사이트"""
    masterName: str = Field(..., description="거장 이름 (영문)")
    masterNameKo: str = Field(..., description="거장 이름 (한글)")
    philosophy: str = Field(..., description="투자 철학")
    analysis: BuffettAnalysis = Field(..., description="상세 분석")

class InvestmentMastersContent(BaseModel):
    """거장의 시선 탭 컨텐츠"""
    masterInsights: List[MasterInsight] = Field(
        ..., 
        min_length=1, 
        max_length=4,
        description="투자 거장 인사이트 (Phase 1: Warren Buffett 1명, Phase 2+: 최대 4명)"
    )
