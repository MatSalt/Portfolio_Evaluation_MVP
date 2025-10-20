# Phase 8: 거장의 시선 (Investment Masters Guidance) 구현 계획

## 목차
1. [개요](#1-개요)
2. [아키텍처 설계](#2-아키텍처-설계)
3. [백엔드 구현](#3-백엔드-구현)
4. [프론트엔드 구현](#4-프론트엔드-구현)
5. [테스트 전략](#5-테스트-전략)
6. [배포 및 모니터링](#6-배포-및-모니터링)

---

## 1. 개요

### 1.1 기능 목표
- 투자의 거장들의 관점에서 포트폴리오에 대한 인사이트와 방향성 제시
- **Phase 1 MVP**: Warren Buffett (워렌 버핏) 가치투자 관점만 우선 구현
- **Phase 2+**: Peter Lynch, Ray Dalio, Benjamin Graham 추가 예정

### 1.2 핵심 요구사항
- 기존 포트폴리오 분석과 **병렬 처리**로 성능 최적화 (약 40-50% 시간 절약)
- **Two-step LLM 생성 전략**: Step 1 (텍스트 분석) → Step 2 (JSON 구조화)
- Google Search Tool을 활용한 실시간 시장 정보 반영
- Pydantic 모델을 통한 엄격한 데이터 검증
- Graceful degradation: 거장 분석 실패 시에도 기본 분석은 정상 반환
- 5번째 탭으로 UI에 통합

### 1.3 기술 스택
- **백엔드**: Python 3.13, FastAPI, Pydantic, Google Gemini 2.5 Flash API
- **프론트엔드**: Next.js 15, TypeScript, Tailwind CSS, shadcn/ui
- **AI**: Google Search Tool, Structured Output (JSON Schema)

---

## 2. 아키텍처 설계

### 2.1 전체 흐름도

```
사용자 이미지 업로드
         ↓
FastAPI /api/analyze 엔드포인트
         ↓
┌────────────────────────────────────────┐
│   asyncio.gather (병렬 처리)           │
├────────────────┬───────────────────────┤
│ 기본 포트폴리오  │  거장 인사이트 분석    │
│ 분석 (4개 탭)  │  (1개 탭)             │
│                │                       │
│ Step 1: 검색   │  Step 1: 버핏 관점    │
│ Step 2: JSON   │  Step 2: JSON         │
└────────────────┴───────────────────────┘
         ↓
5개 탭 통합 JSON 응답
         ↓
프론트엔드 TabbedAnalysisDisplay
         ↓
InvestmentMastersTab 렌더링
```

### 2.2 데이터 흐름

**Backend Flow:**
```python
# 1. 병렬 처리 시작
async def analyze_with_masters(image_data_list: List[bytes]):
    portfolio_task = analyze_portfolio_structured(image_data_list)
    masters_task = analyze_investment_masters(image_data_list)
    
    # 2. 동시 실행
    portfolio_result, masters_result = await asyncio.gather(
        portfolio_task,
        masters_task,
        return_exceptions=True  # 한 쪽 실패해도 계속 진행
    )
    
    # 3. 결과 통합
    if isinstance(masters_result, Exception):
        logger.warning(f"Masters analysis failed: {masters_result}")
        masters_result = None
    
    # 4. 5번째 탭 추가
    if masters_result:
        portfolio_result.portfolioReport.tabs.append({
            "tabId": "investmentMasters",
            "tabTitle": "거장의 시선",
            "content": masters_result
        })
    
    return portfolio_result
```

**Frontend Flow:**
```typescript
// TabbedAnalysisDisplay.tsx
case 'investmentMasters':
  if (isInvestmentMastersContent(content)) {
    return <InvestmentMastersTab content={content} />;
  }
  break;
```

### 2.3 캐싱 전략

```python
# Step 1 캐시: 이미지 해시 기반
step1_cache_key = f"buffett_step1_{image_hash}"

# Step 2 캐시: Step 1 텍스트 해시 기반
step2_cache_key = f"buffett_step2_{text_hash}"
```

---

## 3. 백엔드 구현

### 3.1 Pydantic 모델 추가 (클린 코드 구조)

**파일 구조**: 단일 책임 원칙(SRP)에 따라 거장의 시선 모델을 별도 파일로 분리

```
backend/models/
├── __init__.py                    # 패키지 진입점
├── portfolio.py                   # 기존 포트폴리오 분석 모델 (307줄 유지)
└── investment_masters.py          # 신규: 거장의 시선 전용 모델 (약 120줄)
```

#### 3.1.1 신규 파일 생성: `models/investment_masters.py`

```python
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
```

#### 3.1.2 패키지 진입점 업데이트: `models/__init__.py`

```python
"""
Portfolio Evaluation MVP - 데이터 모델 패키지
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
```

#### 3.1.3 기존 모델 수정: `models/portfolio.py`

`Tab` 모델의 `content` 필드에 `InvestmentMastersContent` 타입 추가:

```python
from typing import Union, TYPE_CHECKING

# Forward reference로 순환 import 방지
if TYPE_CHECKING:
    from .investment_masters import InvestmentMastersContent

class Tab(BaseModel):
    """탭 데이터"""
    tabId: str = Field(
        ..., description="탭 ID: dashboard, deepDive, allStockScores, keyStockAnalysis, investmentMasters"
    )
    tabTitle: str = Field(..., description="탭 제목")
    content: Union[
        DashboardContent,
        DeepDiveContent,
        AllStockScoresContent,
        KeyStockAnalysisContent,
        "InvestmentMastersContent",  # forward reference
    ] = Field(..., description="탭 컨텐츠")

    @model_validator(mode="before")
    @classmethod
    def infer_content_model_from_tab_id(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data

        tab_id = data.get("tabId")
        content = data.get("content")
        if not (tab_id and isinstance(content, dict)):
            return data

        model_map = {
            "dashboard": DashboardContent,
            "deepDive": DeepDiveContent,
            "allStockScores": AllStockScoresContent,
            "keyStockAnalysis": KeyStockAnalysisContent,
            "investmentMasters": "InvestmentMastersContent",  # forward reference
        }

        if tab_id in model_map:
            # investmentMasters는 런타임에 import
            if tab_id == "investmentMasters":
                from .investment_masters import InvestmentMastersContent
                data["content"] = InvestmentMastersContent.model_validate(content)
            else:
                data["content"] = model_map[tab_id].model_validate(content)

        return data

    @field_validator("tabId")
    @classmethod
    def validate_tab_id(cls, v):
        valid_ids = ["dashboard", "deepDive", "allStockScores", "keyStockAnalysis", "investmentMasters"]
        if v not in valid_ids:
            raise ValueError(f"유효하지 않은 탭 ID: {v}. 허용값: {valid_ids}")
        return v


class PortfolioReport(BaseModel):
    """포트폴리오 리포트"""
    version: str = Field(default="1.0", description="리포트 버전")
    reportDate: str = Field(..., description="리포트 생성 날짜 (YYYY-MM-DD)")
    tabs: List[Tab] = Field(..., min_items=4, max_items=5, description="4-5개 탭 데이터")

    @field_validator("tabs")
    @classmethod
    def validate_tabs(cls, v):
        tab_ids = [tab.tabId for tab in v]
        required_ids = ["dashboard", "deepDive", "allStockScores", "keyStockAnalysis"]
        
        # 필수 4개 탭 확인
        if not all(req_id in tab_ids for req_id in required_ids):
            raise ValueError(
                f"필수 탭 누락. 필요: {required_ids}, 현재: {tab_ids}"
            )
        
        # investmentMasters는 선택적 (Graceful degradation)
        if len(v) == 5 and "investmentMasters" not in tab_ids:
            raise ValueError("5개 탭인 경우 investmentMasters 포함 필요")
        
        return v
```

**구현 시 주의사항:**
- ✅ **단일 책임 원칙**: 각 파일이 명확한 책임 분리
- ✅ **확장성**: Phase 2+에서 추가 거장 구현 시 `investment_masters.py`만 수정
- ✅ **가독성**: 파일당 300줄 이하로 유지
- ✅ **순환 import 방지**: `TYPE_CHECKING`과 forward reference 활용
- ✅ **Graceful degradation**: `PortfolioReport`의 `tabs`는 4-5개 허용 (거장 탭 선택적)

### 3.2 Investment Masters Service 구현 (클린 코드 구조)

**파일 구조**: 단일 책임 원칙(SRP)에 따라 거장 인사이트 서비스를 별도 파일로 분리

```
backend/services/
├── __init__.py
├── gemini_service.py                    # 기본 포트폴리오 분석 (1,151줄 유지)
└── investment_masters_service.py        # 신규: 거장 인사이트 서비스 (약 300줄)
```

#### 3.2.1 신규 파일 생성: `services/investment_masters_service.py`

```python
"""
투자 거장 인사이트 분석 서비스

Phase 1 MVP: Warren Buffett (워렌 버핏) 가치투자 관점
Phase 2+: Peter Lynch, Ray Dalio, Benjamin Graham 추가 예정

이 모듈은 '거장의 시선' 기능을 위한 독립적인 서비스입니다.
gemini_service.py와 분리하여 단일 책임 원칙(SRP)을 준수합니다.
"""

import asyncio
import hashlib
import logging
from typing import List, Optional
from google.genai.types import GenerateContentConfig, Part

from models.investment_masters import InvestmentMastersContent

logger = logging.getLogger(__name__)


class InvestmentMastersService:
    """투자 거장 인사이트 분석 서비스"""
    
    def __init__(self, gemini_service):
        """
        서비스 초기화
        
        Args:
            gemini_service: GeminiService 인스턴스 (컴포지션)
        """
        # GeminiService의 리소스 재사용 (컴포지션 패턴)
        self.gemini = gemini_service
        self.client = gemini_service.client
        self._cache = gemini_service._cache
        self.model_name = gemini_service.model_name
        self.max_retries = gemini_service.max_retries
        
        logger.info("InvestmentMastersService 초기화 완료 (Phase 1: Warren Buffett)")
    
    def _generate_step2_cache_key(self, text: str) -> str:
        """Step 2용 캐시 키 생성"""
        text_hash = hashlib.md5(text.encode('utf-8')).hexdigest()
        return f"buffett_step2_{text_hash}"
    
    def _extract_pure_json(self, raw_json: str) -> str:
        """JSON 텍스트에서 순수 JSON만 추출"""
        # 코드 블록 제거
        if raw_json.startswith("```json"):
            raw_json = raw_json[7:]
        if raw_json.startswith("```"):
            raw_json = raw_json[3:]
        if raw_json.endswith("```"):
            raw_json = raw_json[:-3]
        
        # 앞뒤 공백 제거
        raw_json = raw_json.strip()
        
        # 첫 { 부터 마지막 } 까지 추출
        first_brace = raw_json.find('{')
        last_brace = raw_json.rfind('}')
        if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
            return raw_json[first_brace:last_brace+1]
        
        return raw_json
    
    def _get_buffett_analysis_prompt(self) -> str:
        """Warren Buffett 관점 분석 프롬프트 생성 (Step 1)"""
        return """**역할**
당신은 워렌 버핏입니다. 60년 경력의 가치 투자자로서 포트폴리오를 분석하고 장기적 재구성 방안을 제시합니다. 이모티콘을 사용하지 마세요.

**핵심 질문**
"만약 이 포트폴리오가 나의 것이라면, 현재 시장 환경을 고려하여 어떻게 재구성할 것인가?"

**분석 프로세스**

1단계: 시장 조사 (필수)
web_search로 다음을 조사:
* S&P 500 등 주요 지수 현황
* Fed 금리 및 국채 수익률
* 포트폴리오 내 개별 종목 실적과 전망
* 주요 시장 리스크

최소 3-5회 검색 수행

2단계: 포트폴리오 평가 기준
각 자산을 다음으로 평가 (검색 결과와 데이터 기반):

A. 수익성
* 최근 3-5년 일관된 이익 창출 기록
* ROE 15% 이상 여부
* 적자 기업은 투기 → 매도 후보

B. 경쟁우위 (검색으로 확인)
* 시장 점유율, 브랜드 파워, 규제 진입장벽
* 애널리스트 평가에서 경쟁우위 언급 여부
* 경쟁우위 없음 → 매도/축소 고려

C. 가격 평가
* 현재 PER, PBR이 역사적 평균 대비 어떤가
* 애널리스트 목표가 대비 현재가
* 고평가 → 축소/매도

D. 레버리지 및 구조
* 레버리지 ETF → 즉시 매도
* 통화 헤지 ETF → 불필요한 비용, 매도
* 복잡한 파생상품 → 매도

3단계: 시장 평가
* 고평가: S&P 500 PER > 20, 최근 큰 조정 없이 고점 → 현금 60-80%
* 적정: PER 16-20 수준 → 현금 30-50%
* 저평가: 20% 이상 조정 후 → 현금 10-20%

**작성 원칙**
필수:
✓ 구체적 숫자 (목표가, 금액, 비율)
✓ 검색 결과 인용
✓ 이모지 제거
✓ 직설적 표현
✓ 한국어로 작성
✓ 서론 없이 템플릿으로 바로 시작

금지:
✗ 모호한 조언
✗ 불필요한 면책
✗ 설명 없는 전문용어

**최종 확인**
* 시장 조사 3-5회 완료
* 모든 섹션 포함
* 현금 전략이 시장 평가 반영
* 모든 숫자 구체적으로 제시

**출력 템플릿**

### 1. 포트폴리오 재구성 전략

**Phase 1: 즉시 청산 (SELL)**
* [자산] - 이유 / 손익: +/-$XXX
* [자산] - 이유 / 손익: +/-$XXX

**총 청산 예상 금액: $XX,XXX**

**Phase 2: 보유 및 재평가 (HOLD)**
* [자산] - 현재 X주 → [유지/조정 계획]
* [자산] - 현재 X주 → [유지/조정 계획]

**Phase 3: 현금 운용 전략**
* **시장 판단:** [고평가/적정/저평가]
* **청산 자금 $XX,XXX 배분 계획:**
    * 즉시투자 (20%): $X,XXX → MMF/단기채
    * 조건부 (30%): $X,XXX → 목표가 도달 시
    * 대기 (50%): $X,XXX → 조정 기다림
* **매수 감시 목록 (Watchlist):**
    * [종목]: 목표가 $XX (현재 $YY)

---

### 2. 이 전략이 필요한 이유: 핵심 문제점 3가지

1.  **[문제] - 예: 투기주 보유**
    * **내용:** [ASTS 적자, EPS -$0.98]
    * **버핏:** "적자 기업은 투자 아닌 투기"
2.  **[문제] - 예: 레버리지 ETF**
    * **내용:** [TMF 3배 레버리지, -24% 손실]
    * **버핏:** "레버리지는 똑똑한 사람도 파산시킨다"
3.  **[문제]**
    ...

---

### 3. 현재 시장 진단

* **S&P 500:** [포인트] (YoY +/-X%)
* **금리:** 10Y 국채 X.XX%, Fed X.XX%
* **주요 리스크:** [2-3가지]
* **결론:** [고평가/적정/저평가] - *이 진단이 위 현금 전략의 직접적인 이유가 됩니다.*

---

### 4. 마무리

* **핵심 메시지:**
    [포트폴리오의 가장 큰 문제와 해결책 2-3줄 요약]

"위대한 투자는 복잡하지 않습니다.
단순하지만 쉽지 않을 뿐입니다."

**워렌 버핏**

* **P.S.** [짧은 조언]
"""
    
    async def _generate_buffett_analysis_text(
        self, 
        image_data_list: List[bytes]
    ) -> str:
        """Step 1: Warren Buffett 관점 텍스트 분석 생성 (Google Search 활용)"""
        try:
            # 캐시 키 생성
            cache_key = self.gemini._generate_multiple_cache_key(image_data_list)
            step1_cache_key = f"buffett_step1_{cache_key}"
            
            # 캐시 확인
            if step1_cache_key in self._cache:
                logger.info(f"Warren Buffett Step 1 캐시 히트: {step1_cache_key}")
                return self._cache[step1_cache_key]
            
            logger.info(f"Warren Buffett Step 1 텍스트 생성 시작 (이미지: {len(image_data_list)}개)")
            
            # 이미지 데이터를 Part 객체로 변환
            image_parts = []
            for idx, image_data in enumerate(image_data_list):
                image_parts.append(
                    Part.from_bytes(
                        data=image_data,
                        mime_type="image/jpeg"
                    )
                )
                logger.debug(f"이미지 {idx + 1} 처리 완료")
            
            # 프롬프트 생성
            prompt = self._get_buffett_analysis_prompt()
            
            # Google Search Tool 설정
            from google.genai import types
            grounding_tool = types.Tool(google_search=types.GoogleSearch())
            
            # Gemini API 호출 설정
            config = GenerateContentConfig(
                temperature=0.7,
                top_p=0.95,
                top_k=40,
                max_output_tokens=8192,
                tools=[grounding_tool],  # Google Search 활성화
                # response_mime_type 미지정 (텍스트 응답)
            )
            
            # API 호출
            contents = [prompt] + image_parts
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=config
            )
            
            # 텍스트 추출
            if not response or not response.text:
                raise ValueError("Gemini API에서 빈 응답을 받았습니다.")
            
            buffett_text = response.text.strip()
            logger.info(f"Warren Buffett Step 1 텍스트 생성 완료 (길이: {len(buffett_text)}자)")
            
            # 캐시 저장
            self._cache[step1_cache_key] = buffett_text
            
            return buffett_text
            
        except Exception as e:
            logger.error(f"Warren Buffett Step 1 텍스트 생성 실패: {str(e)}")
            raise
    
    async def _generate_buffett_json(
        self,
        buffett_text: str
    ) -> InvestmentMastersContent:
        """Step 2: Warren Buffett 텍스트를 JSON으로 구조화"""
        try:
            # 캐시 키 생성
            step2_cache_key = self._generate_step2_cache_key(buffett_text)
            
            # 캐시 확인
            if step2_cache_key in self._cache:
                logger.info(f"Warren Buffett Step 2 캐시 히트: {step2_cache_key}")
                cached_json = self._cache[step2_cache_key]
                return InvestmentMastersContent.model_validate_json(cached_json)
            
            logger.info("Warren Buffett Step 2 JSON 구조화 시작")
            
            # JSON 변환 프롬프트
            json_prompt = f"""당신은 데이터 변환 전문가입니다. 아래 Warren Buffett의 분석 결과를 구조화된 JSON으로 변환하세요.

## 입력 데이터:
{buffett_text}

## 출력 JSON 구조:
{{
  "masterInsights": [
    {{
      "masterName": "Warren Buffett",
      "masterNameKo": "워렌 버핏",
      "philosophy": "가치투자",
      "analysis": {{
        "sellPhase": {{
          "assets": [
            {{
              "name": "자산명 (예: Direxion Daily 20+ Year Treasury Bull 3X Shares (TMF))",
              "reason": "매도 이유",
              "profitLoss": "손익 (예: -$3,400.96)"
            }}
          ],
          "totalLiquidation": "$22,946",
          "breakdown": ["TMF: $10,365.74", "ASTS: $3,374.16", ...]
        }},
        "holdPhase": {{
          "assets": [
            {{
              "name": "Broadcom Inc. (AVGO)",
              "currentHolding": "현재 10주",
              "action": "보유",
              "description": "상세 설명",
              "metrics": [
                {{"name": "ROE", "value": "44.77%", "color": "green"}},
                {{"name": "PER", "value": "53.48", "color": "amber"}}
              ]
            }}
          ]
        }},
        "cashStrategy": {{
          "marketJudgment": "고평가",
          "marketJudgmentDescription": "S&P 500의 현재 P/E 비율은 25.90으로...",
          "totalCash": "$22,946",
          "allocations": [
            {{
              "category": "즉시 투자",
              "percentage": "10%",
              "amount": "$2,295",
              "description": "TIGER US S&P 500 ETF (360750.KS) 즉시 매수",
              "color": "blue"
            }}
          ],
          "watchlist": [
            {{
              "name": "Hyundai Motor Company (005380.KS)",
              "targetPrice": "200,000원",
              "currentPrice": "220,000원"
            }}
          ]
        }},
        "coreProblems": [
          {{
            "number": 1,
            "title": "레버리지 ETF 보유라는 치명적 실수",
            "content": "TMF(3배 레버리지) 보유로 현재 약 -$3,400 (-24.7%) 손실 기록.",
            "buffettQuote": "레버리지는 똑똑한 사람도 파산으로 이끄는 가장 빠른 길입니다...",
            "severity": "위험"
          }}
        ],
        "marketDiagnosis": {{
          "items": [
            {{"title": "S&P 500", "content": "P/E 비율 25.90 (YCharts 기준)..."}}
          ],
          "conclusion": "고평가",
          "conclusionDetail": "현재 주식시장은 미래의 성장을 지나치게..."
        }},
        "closing": {{
          "coreMessage": "당신의 포트폴리오는 레버리지, 투기성 주식...",
          "quote": "위대한 투자는 복잡하지 않습니다. 단순하지만 쉽지 않을 뿐입니다.",
          "author": "워렌 버핏",
          "postscript": "시장의 소음에 귀를 닫고..."
        }}
      }}
    }}
  ]
}}

변환 규칙:
1. Phase 1 MVP에서는 Warren Buffett만 포함
2. Step 1의 4개 섹션을 각각 대응되는 JSON 구조로 변환
   - ### 1. 포트폴리오 재구성 전략 → sellPhase, holdPhase, cashStrategy
   - ### 2. 핵심 문제점 3가지 → coreProblems (정확히 3개)
   - ### 3. 현재 시장 진단 → marketDiagnosis
   - ### 4. 마무리 → closing
3. 모든 금액, 비율, 점수는 문자열로 유지
4. color 필드는 UI 테마용 (blue, amber, green, red, yellow)
5. severity는 "위험" 또는 "주의"만 사용
6. 순수 JSON만 출력 (코드 블록 없이)
"""
            
            # Gemini API 호출 설정 (JSON 모드, Tool 없음)
            config = GenerateContentConfig(
                temperature=0.3,  # 낮은 temperature로 일관성 유지
                response_mime_type="application/json",
                response_schema=InvestmentMastersContent,  # Pydantic 스키마
            )
            
            # API 호출
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=json_prompt,
                config=config
            )
            
            # JSON 추출 및 정제
            if not response or not response.text:
                raise ValueError("Gemini API에서 빈 응답을 받았습니다.")
            
            raw_json = response.text.strip()
            
            # 안전한 JSON 추출 (태그 제거)
            json_str = self._extract_pure_json(raw_json)
            
            logger.info(f"Warren Buffett Step 2 JSON 추출 완료 (길이: {len(json_str)}자)")
            
            # Pydantic 검증
            masters_content = InvestmentMastersContent.model_validate_json(json_str)
            
            logger.info(f"Warren Buffett Step 2 Pydantic 검증 완료")
            
            # 캐시 저장
            self._cache[step2_cache_key] = json_str
            
            return masters_content
            
        except Exception as e:
            logger.error(f"Warren Buffett Step 2 JSON 구조화 실패: {str(e)}")
            raise
    
    async def analyze_investment_masters(
        self,
        image_data_list: List[bytes]
    ) -> InvestmentMastersContent:
        """
        투자 거장 인사이트 분석 (Phase 1: Warren Buffett만)
        
        Args:
            image_data_list: 포트폴리오 이미지 바이트 데이터 리스트
            
        Returns:
            InvestmentMastersContent: 거장 인사이트 컨텐츠
            
        Raises:
            ValueError: 분석 실패
        """
        try:
            logger.info(f"투자 거장 인사이트 분석 시작 (Phase 1: Warren Buffett)")
            
            # Step 1: Warren Buffett 텍스트 분석 생성
            buffett_text = await self._generate_buffett_analysis_text(image_data_list)
            
            # Step 2: JSON 구조화
            masters_content = await self._generate_buffett_json(buffett_text)
            
            logger.info(f"투자 거장 인사이트 분석 완료")
            
            return masters_content
            
        except Exception as e:
            logger.error(f"투자 거장 인사이트 분석 실패: {str(e)}")
            raise


# Phase 2+ 확장 예시 (주석 처리)
# class PeterLynchAnalyzer:
#     """Peter Lynch 성장주 투자 분석기"""
#     pass
# 
# class RayDalioAnalyzer:
#     """Ray Dalio 리스크 관리 분석기"""
#     pass
```

#### 3.2.2 기존 파일 수정: `services/gemini_service.py`

기존 `GeminiService` 클래스에 최소한의 통합 메서드만 추가:

```python
# gemini_service.py 파일 끝부분에 추가

async def analyze_with_masters(
    self,
    image_data_list: List[bytes]
) -> StructuredAnalysisResponse:
    """
    기본 포트폴리오 분석 + 투자 거장 인사이트 병렬 처리
    
    Args:
        image_data_list: 이미지 바이트 데이터 리스트
        
    Returns:
        StructuredAnalysisResponse: 5개 탭 통합 응답 (거장 분석 성공 시)
    """
    try:
        start_time = time.time()
        request_id = str(uuid.uuid4())
        
        logger.info(f"병렬 분석 시작 (Request ID: {request_id})")
        
        # InvestmentMastersService 인스턴스 생성 (지연 초기화)
        from services.investment_masters_service import InvestmentMastersService
        masters_service = InvestmentMastersService(gemini_service=self)
        
        # 두 분석을 병렬로 실행
        portfolio_task = self.analyze_portfolio_structured(image_data_list, format_type="json")
        masters_task = masters_service.analyze_investment_masters(image_data_list)
        
        # asyncio.gather로 동시 실행 (한 쪽 실패해도 계속 진행)
        results = await asyncio.gather(
            portfolio_task,
            masters_task,
            return_exceptions=True
        )
        
        portfolio_result, masters_result = results
        
        # 기본 분석 실패 시 에러 발생
        if isinstance(portfolio_result, Exception):
            logger.error(f"기본 포트폴리오 분석 실패: {portfolio_result}")
            raise portfolio_result
        
        # 거장 분석 실패 시 경고만 출력 (Graceful degradation)
        if isinstance(masters_result, Exception):
            logger.warning(f"투자 거장 인사이트 분석 실패 (계속 진행): {masters_result}")
            masters_result = None
        
        # 5번째 탭 추가 (거장 분석 성공 시에만)
        if masters_result:
            # Tab 객체로 변환하여 추가
            from models.portfolio import Tab
            masters_tab = Tab(
                tabId="investmentMasters",
                tabTitle="거장의 시선",
                content=masters_result
            )
            portfolio_result.portfolioReport.tabs.append(masters_tab)
            logger.info("투자 거장 인사이트 탭 추가 완료")
        else:
            logger.warning("투자 거장 인사이트 탭 생략 (분석 실패)")
        
        # 처리 시간 업데이트
        processing_time = time.time() - start_time
        portfolio_result.processing_time = processing_time
        
        logger.info(f"병렬 분석 완료 (총 시간: {processing_time:.2f}초, 탭 수: {len(portfolio_result.portfolioReport.tabs)})")
        
        return portfolio_result
        
    except Exception as e:
        logger.error(f"병렬 분석 실패: {str(e)}")
        raise
```

#### 3.2.3 서비스 패키지 초기화: `services/__init__.py`

```python
"""
Services 패키지

이 패키지는 외부 API 및 비즈니스 로직 서비스를 포함합니다.
"""

from .gemini_service import GeminiService, get_gemini_service
from .investment_masters_service import InvestmentMastersService

__all__ = [
    "GeminiService",
    "get_gemini_service",
    "InvestmentMastersService",
]
```

**구현 시 주의사항:**
- ✅ **단일 책임 원칙**: 각 서비스가 명확한 책임 분리
- ✅ **컴포지션 패턴**: `InvestmentMastersService`가 `GeminiService`를 재사용
- ✅ **지연 초기화**: `analyze_with_masters()`에서만 `InvestmentMastersService` 생성
- ✅ **캐시 공유**: 두 서비스가 동일한 `_cache` 딕셔너리 사용
- ✅ **확장성**: Phase 2+에서 `investment_masters_service.py`에 새 거장 추가
- ✅ **Graceful degradation**: 거장 분석 실패 시에도 기본 4개 탭 반환
- ⚠️ **순환 import 주의**: `analyze_with_masters()`에서만 import (지연 import)

### 3.3 API 엔드포인트 수정 (`api/analyze.py`)


```python
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from typing import List
import logging

from services.gemini_service import GeminiService
from models.portfolio import StructuredAnalysisResponse, AnalysisResponse

logger = logging.getLogger(__name__)
router = APIRouter()

# Gemini 서비스 인스턴스
gemini_service = GeminiService()

@router.post("/analyze", response_model=StructuredAnalysisResponse | AnalysisResponse)
async def analyze_portfolio(
    files: List[UploadFile] = File(..., description="포트폴리오 이미지 파일 (1-5개)"),
    format: str = Query("json", description="출력 형식: json(기본) 또는 markdown")
):
    """
    포트폴리오 이미지 분석 API
    - format=json: 구조화된 JSON 출력 (5개 탭: dashboard, deepDive, allStockScores, keyStockAnalysis, investmentMasters)
    - format=markdown: 마크다운 텍스트 출력
    """
    try:
        logger.info(f"분석 요청 받음 - 파일 수: {len(files)}, 형식: {format}")
        
        # 파일 개수 검증
        if not files or len(files) < 1:
            raise HTTPException(status_code=400, detail="최소 1개 이상의 이미지가 필요합니다.")
        if len(files) > 5:
            raise HTTPException(status_code=400, detail="최대 5개까지만 업로드 가능합니다.")
        
        # 이미지 데이터 읽기
        image_data_list = []
        for file in files:
            contents = await file.read()
            
            # 파일 타입 검증
            if file.content_type not in ["image/png", "image/jpeg", "image/jpg"]:
                raise HTTPException(
                    status_code=400,
                    detail=f"지원하지 않는 파일 형식입니다: {file.content_type}"
                )
            
            image_data_list.append(contents)
            logger.info(f"파일 읽기 완료: {file.filename} ({len(contents)} bytes)")
        
        # 형식에 따라 분석 수행
        if format == "json":
            # JSON 형식 (5개 탭 포함, 병렬 처리)
            result = await gemini_service.analyze_with_masters(image_data_list)
            logger.info(f"JSON 분석 완료 - 탭 수: {len(result.portfolioReport.tabs)}")
            return result
        else:
            # Markdown 형식 (하위 호환성)
            result = await gemini_service.analyze_portfolio_markdown(image_data_list)
            logger.info("Markdown 분석 완료")
            return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"분석 중 오류 발생: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"분석 중 오류가 발생했습니다: {str(e)}")
```

**변경 사항:**
- `/api/analyze` 엔드포인트에서 `format=json` 요청 시 `analyze_with_masters()` 호출
- 기존 `format=markdown`은 하위 호환성 유지
- 에러 핸들링: 거장 분석 실패 시에도 기본 4개 탭은 반환

---

## 4. 프론트엔드 구현

### 4.1 타입 정의 추가 (`types/portfolio.ts`)

```typescript
// 투자 거장 인사이트 타입

// Phase 1: 매도 자산
export interface SellAsset {
  name: string;
  reason: string;
  profitLoss: string;
}

export interface SellPhase {
  assets: SellAsset[];
  totalLiquidation: string;
  breakdown: string[];
}

// Phase 2: 보유 자산
export interface HoldAssetMetrics {
  name: string;
  value: string;
  color: 'green' | 'blue' | 'amber' | 'red';
}

export interface HoldAsset {
  name: string;
  currentHolding: string;
  action: string;
  description: string;
  metrics?: HoldAssetMetrics[];
}

export interface HoldPhase {
  assets: HoldAsset[];
}

// Phase 3: 현금 전략
export interface CashAllocation {
  category: string;
  percentage: string;
  amount: string;
  description: string;
  color: 'blue' | 'amber' | 'green';
}

export interface WatchlistItem {
  name: string;
  targetPrice: string;
  currentPrice: string;
}

export interface CashStrategy {
  marketJudgment: string;
  marketJudgmentDescription: string;
  totalCash: string;
  allocations: CashAllocation[];
  watchlist: WatchlistItem[];
}

// 핵심 문제점
export interface CoreProblem {
  number: number;
  title: string;
  content: string;
  buffettQuote: string;
  severity: '위험' | '주의';
}

// 시장 진단
export interface MarketDiagnosisItem {
  title: string;
  content: string;
}

export interface MarketDiagnosis {
  items: MarketDiagnosisItem[];
  conclusion: string;
  conclusionDetail: string;
}

// 마무리
export interface Closing {
  coreMessage: string;
  quote: string;
  author: string;
  postscript: string;
}

// 거장 분석 통합
export interface BuffettAnalysis {
  sellPhase: SellPhase;
  holdPhase: HoldPhase;
  cashStrategy: CashStrategy;
  coreProblems: CoreProblem[];
  marketDiagnosis: MarketDiagnosis;
  closing: Closing;
}

export interface MasterInsight {
  masterName: string;
  masterNameKo: string;
  philosophy: string;
  analysis: BuffettAnalysis;
}

export interface InvestmentMastersContent {
  masterInsights: MasterInsight[];
}

// Type Guard
export function isInvestmentMastersContent(content: any): content is InvestmentMastersContent {
  return (
    content &&
    typeof content === 'object' &&
    'masterInsights' in content &&
    Array.isArray(content.masterInsights)
  );
}

// 기존 TabContent 타입에 추가
export type TabContent =
  | DashboardContent
  | DeepDiveContent
  | AllStockScoresContent
  | KeyStockAnalysisContent
  | InvestmentMastersContent;
```

### 4.2 TabbedAnalysisDisplay 컴포넌트 수정 (`TabbedAnalysisDisplay.tsx`)

```typescript
'use client';

import React, { useState } from 'react';
import { StructuredAnalysisResponse, TabContent, isDashboardContent, isDeepDiveContent, isAllStockScoresContent, isKeyStockAnalysisContent, isInvestmentMastersContent } from '@/types/portfolio';
import { BarChart3, TrendingUp, Table, FileText, Lightbulb } from 'lucide-react';
import DashboardTab from './tabs/DashboardTab';
import AllStockScoresTab from './tabs/AllStockScoresTab';
import DeepDiveTab from './tabs/DeepDiveTab';
import KeyStockAnalysisTab from './tabs/KeyStockAnalysisTab';
import InvestmentMastersTab from './tabs/InvestmentMastersTab';  // 신규 추가

interface TabbedAnalysisDisplayProps {
  data: StructuredAnalysisResponse;
}

const TAB_ICONS = {
  dashboard: BarChart3,
  deepDive: TrendingUp,
  allStockScores: Table,
  keyStockAnalysis: FileText,
  investmentMasters: Lightbulb,  // 신규 추가
};

export default function TabbedAnalysisDisplay({ data }: TabbedAnalysisDisplayProps) {
  const [activeTabId, setActiveTabId] = useState('dashboard');
  
  const { portfolioReport } = data;
  const activeTab = portfolioReport.tabs.find(tab => tab.tabId === activeTabId);
  
  const renderTabContent = () => {
    if (!activeTab) return null;
    
    const content = activeTab.content as unknown as TabContent;
    switch (activeTab.tabId) {
      case 'dashboard':
        if (isDashboardContent(content)) return <DashboardTab content={content} />;
        break;
      case 'deepDive':
        if (isDeepDiveContent(content)) return <DeepDiveTab content={content} />;
        break;
      case 'allStockScores':
        if (isAllStockScoresContent(content)) return <AllStockScoresTab content={content} />;
        break;
      case 'keyStockAnalysis':
        if (isKeyStockAnalysisContent(content)) return <KeyStockAnalysisTab content={content} />;
        break;
      case 'investmentMasters':  // 신규 추가
        if (isInvestmentMastersContent(content)) return <InvestmentMastersTab content={content} />;
        break;
      default:
        break;
    }
    // 타입 미스매치나 알 수 없는 컨텐츠는 JSON으로 안전 출력
    return (
      <div className="bg-gray-50 rounded-lg p-6">
        <pre className="text-sm overflow-auto">
          {JSON.stringify(activeTab.content, null, 2)}
        </pre>
      </div>
    );
  };
  
  return (
    <div className="w-full max-w-6xl mx-auto">
      {/* 헤더 정보 */}
      <div className="mb-6 text-center">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">
          포트폴리오 분석 결과
        </h2>
        <div className="flex items-center justify-center space-x-4 text-sm text-gray-600">
          <span>{portfolioReport.reportDate}</span>
          <span>•</span>
          <span>{data.images_processed}개 이미지 분석</span>
          <span>•</span>
          <span>{data.processing_time.toFixed(1)}초 소요</span>
        </div>
      </div>
      
      {/* 탭 네비게이션 */}
      <div className="border-b border-gray-200 mb-6">
        <nav className="-mb-px flex space-x-2 overflow-x-auto">
          {portfolioReport.tabs.map((tab) => {
            const Icon = TAB_ICONS[tab.tabId as keyof typeof TAB_ICONS];
            const isActive = activeTabId === tab.tabId;
            
            return (
              <button
                key={tab.tabId}
                onClick={() => setActiveTabId(tab.tabId)}
                className={`
                  flex items-center px-4 py-3 border-b-2 font-medium text-sm whitespace-nowrap transition-colors
                  ${isActive
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }
                `}
              >
                {Icon && <Icon className="h-4 w-4 mr-2" />}
                {tab.tabTitle}
              </button>
            );
          })}
        </nav>
      </div>
      
      {/* 탭 컨텐츠 */}
      <div className="mt-6">
        {renderTabContent()}
      </div>
    </div>
  );
}
```

### 4.3 InvestmentMastersTab 컴포넌트 (`tabs/InvestmentMastersTab.tsx`)


**파일 경로**: `frontend/src/components/tabs/InvestmentMastersTab.tsx`


```typescript
'use client';

import React from 'react';
import { InvestmentMastersContent, BuffettAnalysis } from '@/types/portfolio';
import { 
  Card, 
  CardHeader, 
  CardTitle, 
  CardContent 
} from '@/components/ui/card';
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from '@/components/ui/accordion';
import { Badge } from '@/components/ui/badge';
import { 
  Trash2, 
  Eye, 
  DollarSign, 
  AlertTriangle, 
  ThermometerSun, 
  Quote,
  TrendingUp 
} from 'lucide-react';

interface InvestmentMastersTabProps {
  content: InvestmentMastersContent;
}

export default function InvestmentMastersTab({ content }: InvestmentMastersTabProps) {
  // Phase 1 MVP: Warren Buffett만 렌더링
  const buffettInsight = content.masterInsights[0];
  
  if (!buffettInsight) {
    return (
      <div className="text-center py-12 text-gray-500">
        투자 거장 인사이트를 불러올 수 없습니다.
      </div>
    );
  }
  
  const { analysis } = buffettInsight;
  
  return (
    <div className="space-y-8 max-w-7xl mx-auto">
      {/* 헤더 */}
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          {buffettInsight.masterNameKo}의 시선
        </h1>
        <div className="flex items-center justify-center space-x-2">
          <Badge variant="outline" className="text-sm">
            {buffettInsight.philosophy}
          </Badge>
          <span className="text-sm text-gray-500">
            {buffettInsight.masterName}
          </span>
        </div>
      </div>

      {/* 섹션 1: 포트폴리오 재구성 전략 */}
      <Card className="shadow-lg">
        <CardHeader className="bg-gradient-to-r from-blue-50 to-indigo-50">
          <CardTitle className="flex items-center text-2xl">
            <TrendingUp className="h-6 w-6 mr-2 text-blue-600" />
            포트폴리오 재구성 전략
          </CardTitle>
        </CardHeader>
        <CardContent className="p-6 space-y-6">
          {/* Phase 1: SELL */}
          <Accordion type="single" collapsible className="w-full">
            <AccordionItem value="sell" className="border border-red-200 rounded-lg px-4">
              <AccordionTrigger className="hover:no-underline">
                <div className="flex items-center space-x-3">
                  <Trash2 className="h-5 w-5 text-red-600" />
                  <span className="text-lg font-semibold text-red-600">
                    Phase 1: 즉시 청산 (SELL)
                  </span>
                  <Badge variant="destructive">
                    {analysis.sellPhase.assets.length}개 자산
                  </Badge>
                </div>
              </AccordionTrigger>
              <AccordionContent className="pt-4 space-y-4">
                {/* 매도 자산 리스트 */}
                {analysis.sellPhase.assets.map((asset, idx) => (
                  <div
                    key={idx}
                    className="bg-red-50 border-l-4 border-red-600 p-4 rounded-r-lg"
                  >
                    <div className="flex items-start justify-between mb-2">
                      <h4 className="font-semibold text-gray-900">{asset.name}</h4>
                      <span className={`font-mono text-sm ${asset.profitLoss.startsWith('-') ? 'text-red-600' : 'text-green-600'}`}>
                        {asset.profitLoss}
                      </span>
                    </div>
                    <p className="text-sm text-gray-700">{asset.reason}</p>
                  </div>
                ))}

                {/* 총 청산 금액 */}
                <div className="mt-6 p-4 bg-gray-100 rounded-lg">
                  <div className="flex items-center justify-between mb-3">
                    <span className="text-lg font-semibold text-gray-900">
                      총 청산 예상 금액
                    </span>
                    <span className="text-2xl font-bold text-blue-600">
                      {analysis.sellPhase.totalLiquidation}
                    </span>
                  </div>
                  <div className="space-y-1 text-sm text-gray-600">
                    {analysis.sellPhase.breakdown.map((item, idx) => {
                      const parts = item.split(':');
                      const label = parts[0] || '';
                      const value = parts.length > 1 ? parts.slice(1).join(':').trim() : '';

                      return (
                        <div key={idx} className="flex justify-between">
                          <span>{label}:</span>
                          <span className="font-mono">{value}</span>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </AccordionContent>
            </AccordionItem>
          </Accordion>

          {/* Phase 2: HOLD */}
          <Accordion type="single" collapsible className="w-full">
            <AccordionItem value="hold" className="border border-green-200 rounded-lg px-4">
              <AccordionTrigger className="hover:no-underline">
                <div className="flex items-center space-x-3">
                  <Eye className="h-5 w-5 text-green-600" />
                  <span className="text-lg font-semibold text-green-600">
                    Phase 2: 보유 및 재평가 (HOLD)
                  </span>
                  <Badge className="bg-green-100 text-green-800 hover:bg-green-100">
                    {analysis.holdPhase.assets.length}개 자산
                  </Badge>
                </div>
              </AccordionTrigger>
              <AccordionContent className="pt-4 space-y-4">
                {analysis.holdPhase.assets.map((asset, idx) => (
                  <div
                    key={idx}
                    className="bg-green-50 border-l-4 border-green-600 p-4 rounded-r-lg"
                  >
                    <div className="flex items-start justify-between mb-2">
                      <h4 className="font-semibold text-gray-900">{asset.name}</h4>
                      <Badge className="bg-green-600 text-white hover:bg-green-700">
                        {asset.action}
                      </Badge>
                    </div>
                    <p className="text-sm text-gray-600 mb-2">{asset.currentHolding}</p>
                    <p className="text-sm text-gray-700 mb-3">{asset.description}</p>
                    
                    {/* 메트릭스 그리드 */}
                    {asset.metrics && asset.metrics.length > 0 && (
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mt-3">
                        {asset.metrics.map((metric, midx) => (
                          <div
                            key={midx}
                            className={`p-3 rounded-lg border-2 ${
                              metric.color === 'green' ? 'bg-green-100 border-green-300' :
                              metric.color === 'amber' ? 'bg-amber-100 border-amber-300' :
                              metric.color === 'red' ? 'bg-red-100 border-red-300' :
                              'bg-blue-100 border-blue-300'
                            }`}
                          >
                            <div className="text-xs text-gray-600 mb-1">{metric.name}</div>
                            <div className={`text-lg font-bold ${
                              metric.color === 'green' ? 'text-green-700' :
                              metric.color === 'amber' ? 'text-amber-700' :
                              metric.color === 'red' ? 'text-red-700' :
                              'text-blue-700'
                            }`}>
                              {metric.value}
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </AccordionContent>
            </AccordionItem>
          </Accordion>

          {/* Phase 3: 현금 전략 */}
          <div className="border border-blue-200 rounded-lg p-6 bg-blue-50">
            <div className="flex items-center space-x-3 mb-4">
              <DollarSign className="h-6 w-6 text-blue-600" />
              <h3 className="text-lg font-semibold text-blue-900">
                Phase 3: 현금 운용 전략
              </h3>
            </div>

            {/* 시장 판단 */}
            <div className="mb-6 p-4 bg-white rounded-lg border-2 border-blue-300">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-gray-700">시장 판단</span>
                <Badge 
                  variant={analysis.cashStrategy.marketJudgment === '고평가' ? 'destructive' : 'outline'}
                  className="text-base"
                >
                  {analysis.cashStrategy.marketJudgment}
                </Badge>
              </div>
              <p className="text-sm text-gray-600">
                {analysis.cashStrategy.marketJudgmentDescription}
              </p>
            </div>

            {/* 총 청산 자금 */}
            <div className="mb-4 text-center">
              <div className="text-sm text-gray-600 mb-1">총 청산 자금</div>
              <div className="text-3xl font-bold text-blue-600">
                {analysis.cashStrategy.totalCash}
              </div>
            </div>

            {/* 배분 계획 */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
              {analysis.cashStrategy.allocations.map((allocation, idx) => (
                <div
                  key={idx}
                  className={`p-4 rounded-lg border-2 ${
                    allocation.color === 'blue' ? 'bg-blue-100 border-blue-400' :
                    allocation.color === 'amber' ? 'bg-amber-100 border-amber-400' :
                    'bg-green-100 border-green-400'
                  }`}
                >
                  <div className="text-center mb-2">
                    <div className="text-sm font-medium text-gray-700">{allocation.category}</div>
                    <div className="text-2xl font-bold text-gray-900 my-1">{allocation.percentage}</div>
                    <div className="text-lg font-semibold text-gray-700">{allocation.amount}</div>
                  </div>
                  <p className="text-xs text-gray-600 mt-2">{allocation.description}</p>
                </div>
              ))}
            </div>

            {/* 감시 목록 */}
            <div className="bg-white p-4 rounded-lg border-2 border-blue-300">
              <h4 className="font-semibold text-gray-900 mb-3">매수 감시 목록 (Watchlist)</h4>
              <div className="space-y-2">
                {analysis.cashStrategy.watchlist.map((item, idx) => (
                  <div key={idx} className="flex items-center justify-between py-2 border-b last:border-b-0">
                    <span className="font-medium text-gray-900">{item.name}</span>
                    <div className="text-right">
                      <div className="text-sm text-gray-600">
                        목표가: <span className="font-semibold text-green-600">{item.targetPrice}</span>
                      </div>
                      <div className="text-sm text-gray-600">
                        현재가: <span className="font-semibold">{item.currentPrice}</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* 섹션 2: 핵심 문제점 3가지 */}
      <div className="space-y-4">
        <h2 className="text-2xl font-bold text-gray-900 flex items-center">
          <AlertTriangle className="h-6 w-6 mr-2 text-red-600" />
          핵심 문제점 3가지
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {analysis.coreProblems.map((problem) => (
            <Card 
              key={problem.number}
              className={`shadow-md border-2 ${
                problem.severity === '위험' ? 'border-red-300' : 'border-yellow-300'
              }`}
            >
              <CardHeader className={
                problem.severity === '위험' ? 'bg-red-50' : 'bg-yellow-50'
              }>
                <div className="flex items-start justify-between">
                  <CardTitle className="text-lg">
                    {problem.number}. {problem.title}
                  </CardTitle>
                  <Badge variant={problem.severity === '위험' ? 'destructive' : 'outline'}>
                    {problem.severity}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent className="pt-4">
                <p className="text-sm text-gray-700 mb-4">{problem.content}</p>
                
                {/* 버핏 명언 */}
                <div className="bg-gradient-to-br from-amber-50 to-yellow-50 p-4 rounded-lg border-l-4 border-amber-500">
                  <Quote className="h-5 w-5 text-amber-600 mb-2" />
                  <p className="text-sm italic text-gray-800">"{problem.buffettQuote}"</p>
                  <p className="text-xs text-gray-600 mt-2 text-right">- 워렌 버핏</p>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>

      {/* 섹션 3: 현재 시장 진단 */}
      <Card className="shadow-lg border-2 border-blue-300">
        <CardHeader className="bg-gradient-to-r from-blue-100 to-cyan-100">
          <CardTitle className="flex items-center text-2xl">
            <ThermometerSun className="h-6 w-6 mr-2 text-blue-600" />
            현재 시장 진단
          </CardTitle>
        </CardHeader>
        <CardContent className="p-6 space-y-4">
          {/* 진단 항목들 */}
          {analysis.marketDiagnosis.items.map((item, idx) => (
            <div key={idx} className="pb-4 border-b last:border-b-0">
              <h4 className="font-semibold text-gray-900 mb-2">{item.title}</h4>
              <p className="text-sm text-gray-700">{item.content}</p>
            </div>
          ))}

          {/* 결론 */}
          <div className="mt-6 p-6 bg-gradient-to-br from-blue-100 to-indigo-100 rounded-lg border-2 border-blue-400">
            <div className="flex items-center justify-between mb-3">
              <span className="text-lg font-semibold text-gray-900">결론</span>
              <Badge 
                variant={analysis.marketDiagnosis.conclusion === '고평가' ? 'destructive' : 'outline'}
                className="text-base"
              >
                {analysis.marketDiagnosis.conclusion}
              </Badge>
            </div>
            <p className="text-sm text-gray-800">
              {analysis.marketDiagnosis.conclusionDetail}
            </p>
          </div>
        </CardContent>
      </Card>

      {/* 섹션 4: 마무리 */}
      <Card className="shadow-xl border-0 bg-gradient-to-br from-slate-800 to-slate-900 text-white">
        <CardContent className="p-8">
          <h2 className="text-2xl font-bold mb-6">마무리</h2>
          
          {/* 핵심 메시지 */}
          <p className="text-lg leading-relaxed mb-8">
            {analysis.closing.coreMessage}
          </p>

          {/* 명언 */}
          <div className="bg-gradient-to-r from-amber-600 to-yellow-600 p-6 rounded-lg mb-6">
            <Quote className="h-8 w-8 text-white/80 mb-3" />
            <blockquote className="text-xl italic font-medium text-white mb-2">
              "{analysis.closing.quote}"
            </blockquote>
            <p className="text-sm text-white/90 text-right">— {analysis.closing.author}</p>
          </div>

          {/* P.S. */}
          <div className="border-t border-slate-600 pt-6">
            <p className="text-sm italic text-slate-300">
              <span className="font-semibold">P.S.</span> {analysis.closing.postscript}
            </p>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
```

**구현 시 주의사항:**
- `shadcn/ui` 컴포넌트 사전 설치 필요: Card, Accordion, Badge
- Lucide React 아이콘 패키지 설치: `npm install lucide-react`
- 반응형 디자인: 모바일(1열) → 태블릿/데스크톱(다열) 자동 전환
- 색상 일관성: Tailwind CSS 유틸리티 클래스 사용
- Phase 1 MVP: Warren Buffett만 렌더링 (배열 첫 번째 요소)

### 4.4 필요한 UI 컴포넌트 설치

```bash
# shadcn/ui 컴포넌트 설치
npx shadcn@latest add card
npx shadcn@latest add accordion
npx shadcn@latest add badge

# Lucide React 아이콘 설치
npm install lucide-react
```

---

## 5. 테스트 전략

### 5.1 백엔드 단위 테스트


**파일**: `backend/tests/test_investment_masters.py`

```python
import pytest
import asyncio
from services.gemini_service import GeminiService
from models.portfolio import InvestmentMastersContent, BuffettAnalysis

@pytest.fixture
def gemini_service():
    return GeminiService()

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
    ...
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
    from models import (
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
                            "buffettQuote": "단순함을 유지하라",
                            "severity": "주의"
                        }
                    ],
                    "marketDiagnosis": {
                        "items": [
                            {"title": "S&P 500", "content": "P/E 25.90"},
                            {"title": "금리", "content": "Fed 4.25%"}
                        ],
                        "conclusion": "고평가",
                        "conclusionDetail": "미래 성장 지나치게 낙관"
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
```

### 5.2 프론트엔드 테스트

**파일**: `frontend/src/components/tabs/__tests__/InvestmentMastersTab.test.tsx`

```typescript
import { render, screen } from '@testing-library/react';
import InvestmentMastersTab from '../InvestmentMastersTab';
import { InvestmentMastersContent } from '@/types/portfolio';

const mockMastersContent: InvestmentMastersContent = {
  masterInsights: [
    {
      masterName: 'Warren Buffett',
      masterNameKo: '워렌 버핏',
      philosophy: '가치투자',
      analysis: {
        sellPhase: {
          assets: [
            {
              name: 'TMF',
              reason: '3배 레버리지',
              profitLoss: '-$3,400',
            },
          ],
          totalLiquidation: '$22,946',
          breakdown: ['TMF: $10,365'],
        },
        holdPhase: {
          assets: [
            {
              name: 'AVGO',
              currentHolding: '10주',
              action: '보유',
              description: '우량 기업',
              metrics: [
                { name: 'ROE', value: '44.77%', color: 'green' },
              ],
            },
          ],
        },
        cashStrategy: {
          marketJudgment: '고평가',
          marketJudgmentDescription: 'S&P 500 P/E 25.90',
          totalCash: '$22,946',
          allocations: [
            {
              category: '즉시 투자',
              percentage: '10%',
              amount: '$2,295',
              description: 'S&P 500 ETF',
              color: 'blue',
            },
          ],
          watchlist: [
            {
              name: 'AVGO',
              targetPrice: '$280',
              currentPrice: '$338',
            },
          ],
        },
        coreProblems: [
          {
            number: 1,
            title: '레버리지 ETF',
            content: '3배 레버리지',
            buffettQuote: '레버리지는 위험',
            severity: '위험',
          },
          {
            number: 2,
            title: '적자 기업',
            content: '수익성 없음',
            buffettQuote: '돈을 잃지 마라',
            severity: '위험',
          },
          {
            number: 3,
            title: '복잡한 상품',
            content: '환헤지 ETF',
            buffettQuote: '단순함 유지',
            severity: '주의',
          },
        ],
        marketDiagnosis: {
          items: [
            { title: 'S&P 500', content: 'P/E 25.90' },
            { title: '금리', content: 'Fed 4.25%' },
          ],
          conclusion: '고평가',
          conclusionDetail: '미래 성장 낙관',
        },
        closing: {
          coreMessage: '레버리지, 투기, 파생상품 제거',
          quote: '위대한 투자는 단순하다',
          author: '워렌 버핏',
          postscript: '단순한 자산만 매수',
        },
      },
    },
  ],
};

describe('InvestmentMastersTab', () => {
  it('should render Warren Buffett header', () => {
    render(<InvestmentMastersTab content={mockMastersContent} />);
    expect(screen.getByText('워렌 버핏의 시선')).toBeInTheDocument();
    expect(screen.getByText('가치투자')).toBeInTheDocument();
  });

  it('should render all 4 sections', () => {
    render(<InvestmentMastersTab content={mockMastersContent} />);
    expect(screen.getByText('포트폴리오 재구성 전략')).toBeInTheDocument();
    expect(screen.getByText('핵심 문제점 3가지')).toBeInTheDocument();
    expect(screen.getByText('현재 시장 진단')).toBeInTheDocument();
    expect(screen.getByText('마무리')).toBeInTheDocument();
  });

  it('should render SELL assets', () => {
    render(<InvestmentMastersTab content={mockMastersContent} />);
    expect(screen.getByText('TMF')).toBeInTheDocument();
    expect(screen.getByText('-$3,400')).toBeInTheDocument();
  });

  it('should render HOLD assets', () => {
    render(<InvestmentMastersTab content={mockMastersContent} />);
    expect(screen.getByText('AVGO')).toBeInTheDocument();
    expect(screen.getByText('10주')).toBeInTheDocument();
  });

  it('should render 3 core problems', () => {
    render(<InvestmentMastersTab content={mockMastersContent} />);
    expect(screen.getByText('1. 레버리지 ETF')).toBeInTheDocument();
    expect(screen.getByText('2. 적자 기업')).toBeInTheDocument();
    expect(screen.getByText('3. 복잡한 상품')).toBeInTheDocument();
  });

  it('should render market diagnosis', () => {
    render(<InvestmentMastersTab content={mockMastersContent} />);
    expect(screen.getByText('S&P 500')).toBeInTheDocument();
    expect(screen.getByText('고평가')).toBeInTheDocument();
  });

  it('should render closing message', () => {
    render(<InvestmentMastersTab content={mockMastersContent} />);
    expect(screen.getByText(/레버리지, 투기, 파생상품 제거/)).toBeInTheDocument();
    expect(screen.getByText(/위대한 투자는 단순하다/)).toBeInTheDocument();
  });
});
```

### 5.3 E2E 테스트

**파일**: `frontend/e2e/investment-masters.spec.ts`

```typescript
import { test, expect } from '@playwright/test';

test.describe('Investment Masters Tab', () => {
  test('should display Warren Buffett analysis', async ({ page }) => {
    // 포트폴리오 이미지 업로드
    await page.goto('/');
    const fileInput = page.locator('input[type="file"]');
    await fileInput.setInputFiles('./tests/fixtures/sample_portfolio.jpg');
    
    // 분석 시작
    await page.click('button:has-text("분석하기")');
    
    // 로딩 대기
    await page.waitForSelector('text=포트폴리오 분석 결과', { timeout: 60000 });
    
    // 거장의 시선 탭 클릭
    await page.click('button:has-text("거장의 시선")');
    
    // Warren Buffett 헤더 확인
    await expect(page.locator('text=워렌 버핏의 시선')).toBeVisible();
    await expect(page.locator('text=가치투자')).toBeVisible();
    
    // 4개 섹션 확인
    await expect(page.locator('text=포트폴리오 재구성 전략')).toBeVisible();
    await expect(page.locator('text=핵심 문제점 3가지')).toBeVisible();
    await expect(page.locator('text=현재 시장 진단')).toBeVisible();
    await expect(page.locator('text=마무리')).toBeVisible();
    
    // SELL/HOLD Accordion 펼치기
    await page.click('text=Phase 1: 즉시 청산 (SELL)');
    await expect(page.locator('text=총 청산 예상 금액')).toBeVisible();
    
    await page.click('text=Phase 2: 보유 및 재평가 (HOLD)');
    await expect(page.locator('text=보유')).toBeVisible();
  });

  test('should handle missing masters tab gracefully', async ({ page }) => {
    // 거장 분석 실패 시나리오 테스트
    await page.goto('/');
    
    // Mock API 응답 (거장 탭 없음)
    await page.route('**/api/analyze', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          portfolioReport: {
            version: '1.0',
            reportDate: '2025-10-09',
            tabs: [
              { tabId: 'dashboard', tabTitle: '총괄 요약', content: {} },
              { tabId: 'deepDive', tabTitle: '심층 분석', content: {} },
              { tabId: 'allStockScores', tabTitle: '개별 종목 스코어', content: {} },
              { tabId: 'keyStockAnalysis', tabTitle: '핵심 종목 분석', content: {} },
              // investmentMasters 탭 없음
            ],
          },
          processing_time: 15.0,
          request_id: 'test-123',
          images_processed: 1,
        }),
      });
    });
    
    const fileInput = page.locator('input[type="file"]');
    await fileInput.setInputFiles('./tests/fixtures/sample_portfolio.jpg');
    await page.click('button:has-text("분석하기")');
    
    // 기본 4개 탭은 정상 표시
    await expect(page.locator('button:has-text("총괄 요약")')).toBeVisible();
    await expect(page.locator('button:has-text("심층 분석")')).toBeVisible();
    
    // 거장의 시선 탭은 없음
    await expect(page.locator('button:has-text("거장의 시선")')).not.toBeVisible();
  });
});
```

---

## 6. 배포 및 모니터링

### 6.1 환경 변수 설정

**.env (백엔드)**
```bash
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
GEMINI_TIMEOUT=600
GEMINI_MAX_RETRIES=3
```

**.env.local (프론트엔드)**
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
# 또는 프로덕션
NEXT_PUBLIC_API_URL=https://your-backend-domain.com
```

### 6.2 배포 체크리스트

**백엔드 (Render/Railway)**
- [ ] 환경 변수 설정 (GEMINI_API_KEY)
- [ ] Python 3.13 런타임 설정
- [ ] requirements.txt 의존성 설치
- [ ] 헬스체크 엔드포인트 확인 (/health)
- [ ] 로그 모니터링 설정
- [ ] 타임아웃 설정 (10분)

**프론트엔드 (Vercel)**
- [ ] 환경 변수 설정 (NEXT_PUBLIC_API_URL)
- [ ] Next.js 15 빌드 확인
- [ ] shadcn/ui 컴포넌트 빌드 오류 없음
- [ ] 이미지 최적화 설정
- [ ] 성능 모니터링 (Vercel Analytics)

### 6.3 모니터링 지표

**성능 지표:**
- 병렬 처리 응답 시간: 목표 < 30초
- Step 1 텍스트 생성: 목표 < 15초
- Step 2 JSON 구조화: 목표 < 10초
- 캐시 히트율: 목표 > 40%

**오류 지표:**
- Gemini API 실패율: 목표 < 1%
- Pydantic 검증 실패율: 목표 < 0.5%
- Graceful degradation 발동률: 모니터링 필요

**로깅:**
```python
logger.info(f"병렬 분석 시작 - Request ID: {request_id}")
logger.info(f"Warren Buffett Step 1 완료 - 시간: {elapsed:.2f}초")
logger.info(f"Warren Buffett Step 2 완료 - 시간: {elapsed:.2f}초")
logger.warning(f"거장 분석 실패 (Graceful degradation) - 사유: {error}")
logger.error(f"기본 분석 실패 - Request ID: {request_id}, 오류: {error}")
```

---

## 7. 구현 순서 및 마일스톤

### Phase 1: 백엔드 구현 (Week 1)
1. **Day 1-2**: Pydantic 모델 추가 (`models/portfolio.py`)
2. **Day 3-4**: Gemini Service 메서드 구현 (`services/gemini_service.py`)
   - `_get_buffett_analysis_prompt()`
   - `_generate_buffett_analysis_text()`
   - `_generate_buffett_json()`
   - `analyze_investment_masters()`
   - `analyze_with_masters()`
3. **Day 5**: API 엔드포인트 수정 (`api/analyze.py`)
4. **Day 6**: 백엔드 단위 테스트 작성 및 실행
5. **Day 7**: 통합 테스트 및 버그 수정

### Phase 2: 프론트엔드 구현 (Week 2)
1. **Day 1-2**: 타입 정의 추가 (`types/portfolio.ts`)
2. **Day 3-5**: InvestmentMastersTab 컴포넌트 구현
   - 4개 섹션 UI 구현
   - Accordion, Badge 등 UI 컴포넌트 통합
   - 반응형 디자인 적용
3. **Day 6**: TabbedAnalysisDisplay 수정 및 통합
4. **Day 7**: 프론트엔드 테스트 작성 및 실행

### Phase 3: 통합 및 테스트 (Week 3)
1. **Day 1-2**: E2E 테스트 작성 및 실행
2. **Day 3-4**: 성능 최적화 및 캐싱 검증
3. **Day 5**: Graceful degradation 시나리오 테스트
4. **Day 6**: 사용자 수용 테스트 (UAT)
5. **Day 7**: 버그 수정 및 최종 검토

### Phase 4: 배포 및 모니터링 (Week 4)
1. **Day 1-2**: 스테이징 환경 배포
2. **Day 3-4**: 프로덕션 배포
3. **Day 5-7**: 모니터링 및 피드백 수집

---

## 8. 트러블슈팅 가이드

### 8.1 일반적인 문제

**문제: Gemini API에서 빈 응답**
```python
# 해결책: 타임아웃 증가 및 재시도
config = GenerateContentConfig(
    temperature=0.7,
    timeout=120,  # 2분으로 증가
)
```

**문제: JSON 파싱 실패**
```python
# 해결책: _extract_pure_json() 메서드로 정제
json_str = self._extract_pure_json(raw_json)
# 태그, 코드 블록 제거 후 파싱
```

**문제: Pydantic 검증 실패**
```python
# 해결책: 상세 오류 로그 및 자동 보정
try:
    masters_content = InvestmentMastersContent.model_validate_json(json_str)
except ValidationError as e:
    logger.error(f"Pydantic 검증 실패: {e.errors()}")
    # 필드별 기본값 설정 또는 재시도
```

**문제: 병렬 처리 시 한 쪽 실패**
```python
# 해결책: return_exceptions=True로 Graceful degradation
results = await asyncio.gather(
    portfolio_task,
    masters_task,
    return_exceptions=True  # 예외를 결과로 반환
)
```

### 8.2 성능 최적화

**캐싱 강화:**
```python
# Redis 캐시 도입 (프로덕션)
import redis
redis_client = redis.Redis(host='localhost', port=6379)

def _get_from_cache(key):
    return redis_client.get(key)

def _save_to_cache(key, value, ttl=3600):
    redis_client.setex(key, ttl, value)
```

**타임아웃 조정:**
```python
# Step 1: 15초, Step 2: 10초 타임아웃
config_step1 = GenerateContentConfig(timeout=15)
config_step2 = GenerateContentConfig(timeout=10)
```

---

## 9. Phase 2+ 확장 계획

### 9.1 추가 거장 구현 로드맵

**Peter Lynch (성장주 투자)**
- 프롬프트: 성장주 발굴 기준, PEG 비율 중시
- 분석 구조: 10-bagger 후보, 성장 스토리

**Ray Dalio (리스크 관리)**
- 프롬프트: All Weather 포트폴리오, 리스크 패리티
- 분석 구조: 자산군 분산, 시나리오 분석

**Benjamin Graham (펀더멘털 분석)**
- 프롬프트: 안전마진, 내재가치 계산
- 분석 구조: 재무제표 분석, 배당 수익률

### 9.2 확장 시 고려사항

1. **Pydantic 모델 확장**: 각 거장별 고유 필드 추가
2. **UI 레이아웃 변경**: 단일 카드 → 2x2 그리드
3. **프롬프트 관리**: 거장별 프롬프트 파일 분리
4. **캐싱 전략**: 거장별 독립적인 캐시 키
5. **병렬 처리 확대**: 4명 거장 동시 분석

---

## 10. 최종 체크리스트

### 백엔드
- [ ] Pydantic 모델 12개 추가 완료
- [ ] GeminiService 메서드 5개 추가 완료
- [ ] API 엔드포인트 수정 완료
- [ ] 병렬 처리 `asyncio.gather` 구현 완료
- [ ] Graceful degradation 구현 완료
- [ ] Step 1/Step 2 캐싱 구현 완료
- [ ] 단위 테스트 6개 작성 완료
- [ ] 통합 테스트 2개 작성 완료

### 프론트엔드
- [ ] TypeScript 타입 15개 추가 완료
- [ ] InvestmentMastersTab 컴포넌트 구현 완료
- [ ] TabbedAnalysisDisplay 수정 완료
- [ ] shadcn/ui 컴포넌트 설치 완료
- [ ] Lucide React 아이콘 설치 완료
- [ ] 반응형 디자인 적용 완료
- [ ] 컴포넌트 테스트 7개 작성 완료
- [ ] E2E 테스트 2개 작성 완료

### 배포
- [ ] 환경 변수 설정 완료
- [ ] 백엔드 배포 완료
- [ ] 프론트엔드 배포 완료
- [ ] 로그 모니터링 설정 완료
- [ ] 성능 지표 수집 완료

### 문서화
- [ ] API 문서 업데이트
- [ ] README 업데이트
- [ ] PRD 업데이트 완료
- [ ] Phase 8 계획서 작성 완료

---

**작성자**: AI Assistant  
**작성일**: 2025-10-09  
**버전**: 1.0  
**상태**: 구현 준비 완료

이 문서를 참고하여 단계별로 구현을 진행하시면 '거장의 시선' 기능을 성공적으로 완성할 수 있습니다. 각 단계마다 테스트를 철저히 수행하고, 로그를 꼼꼼히 확인하여 버그를 조기에 발견하고 수정하세요.
