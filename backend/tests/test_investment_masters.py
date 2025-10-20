import pytest
import asyncio

# 환경 변수 체크 후 조건부 import
import os
if os.getenv('GEMINI_API_KEY'):
    from services.gemini_service import GeminiService
    
    @pytest.fixture
    def gemini_service():
        return GeminiService()
else:
    # API 키가 없으면 Mock 서비스 사용
    class MockGeminiService:
        async def _generate_buffett_analysis_text(self, image_data_list):
            return "Mock Buffett analysis text"
        
        async def _generate_buffett_json(self, text):
            from models.investment_masters import InvestmentMastersContent
            # Mock 데이터 반환
            return InvestmentMastersContent(**{
                "masterInsights": [{
                    "masterName": "Warren Buffett",
                    "masterNameKo": "워렌 버핏",
                    "philosophy": "가치투자",
                    "analysis": {
                        "sellPhase": {"assets": [], "totalLiquidation": "$0", "breakdown": []},
                        "holdPhase": {"assets": []},
                        "cashStrategy": {"marketJudgment": "적정", "marketJudgmentDescription": "Mock", "totalCash": "$0", "allocations": [], "watchlist": []},
                        "coreProblems": [
                            {"number": 1, "title": "Mock", "content": "Mock", "buffettQuote": "Mock", "severity": "주의"},
                            {"number": 2, "title": "Mock", "content": "Mock", "buffettQuote": "Mock", "severity": "주의"},
                            {"number": 3, "title": "Mock", "content": "Mock", "buffettQuote": "Mock", "severity": "주의"}
                        ],
                        "marketDiagnosis": {"items": [], "conclusion": "적정", "conclusionDetail": "Mock"},
                        "closing": {"coreMessage": "Mock", "quote": "Mock", "author": "Mock", "postscript": "Mock"}
                    }
                }]
            })
        
        async def analyze_investment_masters(self, image_data_list):
            return await self._generate_buffett_json("mock")
        
        async def analyze_with_masters(self, image_data_list):
            from models.portfolio import StructuredAnalysisResponse, PortfolioReport, Tab
            return StructuredAnalysisResponse(
                portfolioReport=PortfolioReport(
                    version="1.0",
                    reportDate="2025-01-01",
                    tabs=[
                        Tab(tabId="dashboard", tabTitle="총괄 요약", content={"overallScore": {"title": "Mock", "score": 80, "maxScore": 100}}),
                        Tab(tabId="deepDive", tabTitle="심층 분석", content={"inDepthAnalysis": [], "opportunities": {"title": "Mock", "items": []}}),
                        Tab(tabId="allStockScores", tabTitle="개별 종목 스코어", content={"scoreTable": {"headers": [], "rows": []}}),
                        Tab(tabId="keyStockAnalysis", tabTitle="핵심 종목 분석", content={"analysisCards": []}),
                        Tab(tabId="investmentMasters", tabTitle="거장의 시선", content=await self.analyze_investment_masters(image_data_list))
                    ]
                ),
                processing_time=1.0,
                request_id="mock-123",
                images_processed=1
            )
    
    @pytest.fixture
    def gemini_service():
        return MockGeminiService()

@pytest.mark.asyncio
async def test_buffett_analysis_text_generation(gemini_service):
    """Step 1: Warren Buffett 텍스트 분석 생성 테스트"""
    # 샘플 이미지 데이터
    with open("tests/fixtures/sample_portfolio.jpg", "rb") as f:
        image_data = f.read()
    
    # 텍스트 생성
    buffett_text = await gemini_service._generate_buffett_analysis_text([image_data])
    
    # 검증
    assert buffett_text is not None
    assert len(buffett_text) > 500  # 최소 길이
    assert "### 1. 포트폴리오 재구성 전략" in buffett_text
    assert "### 2. 이 전략이 필요한 이유" in buffett_text
    assert "### 3. 현재 시장 진단" in buffett_text
    assert "### 4. 마무리" in buffett_text

@pytest.mark.asyncio
async def test_buffett_json_structuring(gemini_service):
    """Step 2: Warren Buffett JSON 구조화 테스트"""
    # 샘플 텍스트
    sample_text = """
    ### 1. 포트폴리오 재구성 전략
    **Phase 1: 즉시 청산 (SELL)**
    * TMF - 레버리지 3배 / 손익: -$3,400
    **총 청산 예상 금액: $22,946**
    
    **Phase 2: 보유 및 재평가 (HOLD)**
    * AVGO - 현재 10주 → 보유
    * AAPL - 현재 5주 → 보유 및 비중 확대
    
    **Phase 3: 현금 운용 전략**
    * **시장 판단:** 고평가
    * **청산 자금 $22,946 배분 계획:**
        * 즉시투자 (20%): $4,589 → MMF/단기채
        * 조건부 (30%): $6,884 → 목표가 도달 시
        * 대기 (50%): $11,473 → 조정 기다림
    * **매수 감시 목록 (Watchlist):**
        * AVGO: 목표가 $280 (현재 $338)
        * AAPL: 목표가 $150 (현재 $170)

    ### 2. 이 전략이 필요한 이유: 핵심 문제점 3가지

    1.  **레버리지 ETF 보유라는 치명적 실수**
        * **내용:** TMF(3배 레버리지) 보유로 현재 약 -$3,400 (-24.7%) 손실 기록.
        * **버핏:** "레버리지는 똑똑한 사람도 파산으로 이끄는 가장 빠른 길입니다."

    2.  **적자 기업 투기**
        * **내용:** ASTS 적자, EPS -$0.98
        * **버핏:** "적자 기업은 투자 아닌 투기"

    3.  **복잡한 파생상품**
        * **내용:** 환헤지 ETF 등 불필요한 복잡성
        * **버핏:** "단순함을 유지하라"

    ### 3. 현재 시장 진단

    * **S&P 500:** 4,500 포인트 (YoY +15%)
    * **금리:** 10Y 국채 4.25%, Fed 4.25%
    * **주요 리스크:** 인플레이션 지속, 금리 상승 압박
    * **결론:** 고평가 - *이 진단이 위 현금 전략의 직접적인 이유가 됩니다.*

    ### 4. 마무리

    * **핵심 메시지:**
        당신의 포트폴리오는 레버리지, 투기성 주식, 복잡한 파생상품으로 가득합니다. 즉시 청산하고 단순한 우량 기업에 집중하세요.

    "위대한 투자는 복잡하지 않습니다.
    단순하지만 쉽지 않을 뿐입니다."

    **워렌 버핏**

    * **P.S.** 시장의 소음에 귀를 닫고 장기적 관점을 유지하세요.
    """
    
    # JSON 구조화
    masters_content = await gemini_service._generate_buffett_json(sample_text)
    
    # 검증
    assert isinstance(masters_content, InvestmentMastersContent)
    assert len(masters_content.masterInsights) == 1
    assert masters_content.masterInsights[0].masterName == "Warren Buffett"
    assert len(masters_content.masterInsights[0].analysis.coreProblems) == 3

@pytest.mark.asyncio
async def test_investment_masters_integration(gemini_service):
    """통합 테스트: Investment Masters 전체 플로우"""
    with open("tests/fixtures/sample_portfolio.jpg", "rb") as f:
        image_data = f.read()
    
    # 전체 분석
    masters_content = await gemini_service.analyze_investment_masters([image_data])
    
    # 검증
    assert masters_content is not None
    assert len(masters_content.masterInsights) >= 1
    
    # BuffettAnalysis 구조 검증
    buffett = masters_content.masterInsights[0]
    assert buffett.analysis.sellPhase is not None
    assert buffett.analysis.holdPhase is not None
    assert buffett.analysis.cashStrategy is not None
    assert len(buffett.analysis.coreProblems) == 3
    assert buffett.analysis.marketDiagnosis is not None
    assert buffett.analysis.closing is not None

@pytest.mark.asyncio
async def test_parallel_analysis_with_masters(gemini_service):
    """병렬 처리 테스트: 기본 분석 + 거장 인사이트"""
    with open("tests/fixtures/sample_portfolio.jpg", "rb") as f:
        image_data = f.read()
    
    # 병렬 분석
    import time
    start = time.time()
    result = await gemini_service.analyze_with_masters([image_data])
    elapsed = time.time() - start
    
    # 검증
    assert result is not None
    assert len(result.portfolioReport.tabs) == 5  # 5개 탭
    assert result.portfolioReport.tabs[4].tabId == "investmentMasters"
    
    # 성능 검증 (병렬 처리로 시간 절약)
    # 순차 처리 대비 40-50% 시간 절약 예상
    print(f"병렬 처리 시간: {elapsed:.2f}초")

@pytest.mark.asyncio
async def test_graceful_degradation(gemini_service, monkeypatch):
    """Graceful Degradation 테스트: 거장 분석 실패 시에도 기본 분석 반환"""
    with open("tests/fixtures/sample_portfolio.jpg", "rb") as f:
        image_data = f.read()
    
    # InvestmentMastersService.analyze_investment_masters가 실패하도록 Mock
    async def mock_fail(*args, **kwargs):
        raise Exception("거장 분석 실패 시뮬레이션")
    
    monkeypatch.setattr(
        "services.investment_masters_service.InvestmentMastersService.analyze_investment_masters", 
        mock_fail
    )
    
    # 병렬 분석 (거장 분석 실패해도 기본 분석은 성공)
    result = await gemini_service.analyze_with_masters([image_data])
    
    # 검증: 4개 탭만 반환 (거장 탭 제외)
    assert result is not None
    assert len(result.portfolioReport.tabs) == 4
    tab_ids = [tab.tabId for tab in result.portfolioReport.tabs]
    assert "investmentMasters" not in tab_ids

def test_pydantic_model_validation():
    """Pydantic 모델 검증 테스트"""
    from models.investment_masters import (
        SellAsset, SellPhase, HoldAsset, HoldPhase,
        CashAllocation, CashStrategy, CoreProblem,
        MarketDiagnosis, Closing, BuffettAnalysis,
        MasterInsight, InvestmentMastersContent
    )
    
    # 샘플 데이터
    sample_data = {
        "masterInsights": [
            {
                "masterName": "Warren Buffett",
                "masterNameKo": "워렌 버핏",
                "philosophy": "가치투자",
                "analysis": {
                    "sellPhase": {
                        "assets": [
                            {
                                "name": "TMF",
                                "reason": "레버리지 3배",
                                "profitLoss": "-$3,400"
                            }
                        ],
                        "totalLiquidation": "$22,946",
                        "breakdown": ["TMF: $10,365"]
                    },
                    "holdPhase": {
                        "assets": [
                            {
                                "name": "AVGO",
                                "currentHolding": "10주",
                                "action": "보유",
                                "description": "우량 기업",
                                "metrics": [
                                    {"name": "ROE", "value": "44.77%", "color": "green"}
                                ]
                            }
                        ]
                    },
                    "cashStrategy": {
                        "marketJudgment": "고평가",
                        "marketJudgmentDescription": "S&P 500 P/E 25.90",
                        "totalCash": "$22,946",
                        "allocations": [
                            {
                                "category": "즉시 투자",
                                "percentage": "10%",
                                "amount": "$2,295",
                                "description": "S&P 500 ETF",
                                "color": "blue"
                            }
                        ],
                        "watchlist": [
                            {
                                "name": "AVGO",
                                "targetPrice": "$280",
                                "currentPrice": "$338"
                            }
                        ]
                    },
                    "coreProblems": [
                        {
                            "number": 1,
                            "title": "레버리지 ETF",
                            "content": "3배 레버리지",
                            "buffettQuote": "레버리지는 위험하다",
                            "severity": "위험"
                        },
                        {
                            "number": 2,
                            "title": "적자 기업",
                            "content": "수익성 없음",
                            "buffettQuote": "돈을 잃지 마라",
                            "severity": "위험"
                        },
                        {
                            "number": 3,
                            "title": "복잡한 상품",
                            "content": "환헤지 ETF",
                            "buffettQuote": "단순함 유지",
                            "severity": "주의"
                        }
                    ],
                    "marketDiagnosis": {
                        "items": [
                            {"title": "S&P 500", "content": "P/E 25.90"},
                            {"title": "금리", "content": "Fed 4.25%"}
                        ],
                        "conclusion": "고평가",
                        "conclusionDetail": "미래 성장 낙관"
                    },
                    "closing": {
                        "coreMessage": "레버리지, 투기, 파생상품 제거",
                        "quote": "위대한 투자는 단순하다",
                        "author": "워렌 버핏",
                        "postscript": "단순한 자산만 매수"
                    }
                }
            }
        ]
    }
    
    # Pydantic 검증
    masters_content = InvestmentMastersContent(**sample_data)
    
    # 검증
    assert len(masters_content.masterInsights) == 1
    assert len(masters_content.masterInsights[0].analysis.coreProblems) == 3
