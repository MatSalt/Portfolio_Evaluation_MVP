네, 좋습니다. 이전 논의를 종합하여 개발자("Cursor"와 같은 AI 어시스턴트 포함)가 바로 이해하고 작업을 시작할 수 있도록, **이미지 분석 기반 포트폴리오 추출 MVP**에 대한 상세 PRD(제품 요구사항 명세서)를 작성해 드리겠습니다.

-----

## **PRD: AI 포트폴리오 추출 MVP**

  * **제품명:** 포트폴리오 스코어 (Portfolio Score) - 추출 기능 MVP
  * **버전:** 0.3 (탭 기반 UI, 구조화된 출력 및 투자 거장 인사이트 지원)
  * **목표:** 사용자가 포트폴리오 화면 캡처(단일 또는 다중)를 업로드하면, AI Vision 모델로 보유 종목 데이터를 추출하고 이를 기반으로 **구조화된 JSON 데이터**를 생성하여 **5개 탭으로 구성된 인터랙티브 UI**에 표시한다. 추가로 **투자의 거장들의 관점**에서 포트폴리오 방향성을 제시하는 독립적인 분석도 병렬로 제공한다.

-----

### ## 1. 사용자 플로우 (User Flow)

1.  **[진입]** 메인 페이지 진입 → 업로드 영역 표시.
2.  **[업로드]** 스크린샷 업로드(버튼/드래그 앤 드롭, 최대 5개 이미지 지원).
3.  **[처리]** 프론트엔드가 이미지(단일/다중)를 백엔드 `/api/analyze`로 전송, 로딩 인디케이터 표시.
4.  **[병렬 AI 분석]** 백엔드에서 두 가지 분석을 **병렬로** 수행:
    - **기본 포트폴리오 분석**: 구조화된 JSON 데이터 생성 (4개 탭용)
    - **투자 거장 인사이트 분석**: 투자의 거장들의 관점에서 방향성 제시 (1개 탭용)
5.  **[AI 분석 출력]** 백엔드 분석 완료 후, **구조화된 JSON 데이터**를 받아 **5개 탭으로 구성된 인터랙티브 UI**에 표시.

### ## 2. 핵심 기능 명세 (Core Feature Specifications)

#### **2.1. 프론트엔드 (Frontend - Next.js)**

  * **개발 가이드라인:** Next.js 관련 코드 작성 시 항상 공식 문서 참고 필수
      * 공식 문서: https://nextjs.org/docs
      * GitHub 저장소: https://github.com/vercel/next.js
      * **Next.js LLMS 상세 정보**: `/Users/choongheon/Desktop/Rinia/projects/Portfolio_Evaluation_MVP/Docs/nextjs-llms-full.txt`

  * **페이지 구성:** 단일 페이지 애플리케이션 (SPA)

      * `src/app/page.tsx`: 메인 페이지 컴포넌트

  * **컴포넌트 명세:**

      * **`ImageUploader.tsx`**

          * **기능:** 이미지 파일을 입력받고 상태를 관리한다.
          * **요구사항:**
              * `<input type="file" accept="image/png, image/jpeg" multiple />`를 포함해야 한다.
              * 드래그 앤 드롭 기능을 지원해야 한다 (다중 파일 지원).
              * 파일이 선택되면 이미지 썸네일을 미리 보여줘야 한다 (최대 5개).
              * 상태 관리: `idle`, `loading`, `success`, `error` 4가지 상태를 가져야 한다.
          * **API 호출:**
              * '분석하기' 버튼 클릭 시 `loading` 상태로 변경.
              * 단일/다중 이미지 모두 백엔드의 `/api/analyze` 엔드포인트로 `multipart/form-data` 형식의 `POST` 요청을 보낸다.

      * **`TabbedAnalysisDisplay.tsx`** (신규)

          * **기능:** LLM이 생성한 구조화된 JSON 데이터를 5개 탭으로 나누어 표시한다.
          * **요구사항:** 
              * **탭 1: 총괄 요약 (Dashboard)** - 종합 점수, 핵심 기준 점수, 강점/약점
              * **탭 2: 포트폴리오 심층 분석 (Deep Dive)** - 각 기준별 상세 분석, 기회 및 개선 방안
              * **탭 3: 개별 종목 스코어 (All Stock Scores)** - 모든 종목의 점수 테이블
              * **탭 4: 핵심 종목 상세 분석 (Key Stock Analysis)** - 주요 종목들의 상세 분석 카드
              * **탭 5: 거장의 시선 (Investment Masters)** - 투자의 거장들의 관점에서 포트폴리오 방향성 제시
              * 탭 전환 시 부드러운 애니메이션 효과
              * 반응형 디자인으로 모바일/데스크톱 모두 지원
              * 점수 시각화 (프로그레스 바, 차트 등)
          
      * **`tabs/InvestmentMastersTab.tsx`** (신규)

          * **기능:** 투자의 거장의 관점에서 포트폴리오에 대한 인사이트와 방향성을 표시한다.
          * **MVP 범위** (Phase 1): 
              * **Warren Buffett (워렌 버핏)** - 가치투자 관점만 우선 구현
          * **향후 확장 예정** (Phase 2+):
              * Peter Lynch (피터 린치) - 성장주 투자 관점
              * Ray Dalio (레이 달리오) - 리스크 관리 및 분산투자 관점
              * Benjamin Graham (벤자민 그레이엄) - 펀더멘털 분석 관점
          * **UI 구조**: 4개 섹션으로 구성 (첨부된 `PortfolioAnalysisReport.tsx` 참조)
              * **섹션 1: 포트폴리오 재구성 전략**
                  * Phase 1 (SELL): Accordion 형태로 매도 자산 리스트
                    - 각 자산별 이름, 손익, 매도 이유
                    - 총 청산 예상 금액 및 상세 내역
                  * Phase 2 (HOLD): Accordion 형태로 보유 자산 리스트
                    - 각 자산별 이름, 현재 보유량, 조치, 상세 설명
                    - 메트릭스 (ROE, PER, PBR 등) 그리드 표시
                  * Phase 3 (현금 전략): 
                    - 시장 판단 Badge (고평가/적정/저평가)
                    - 3단계 현금 배분 계획 (즉시/조건부/대기) 색상별 카드
                    - 감시 목록 (Watchlist) 카드
              * **섹션 2: 핵심 문제점 3가지**
                  * 3개의 Card 컴포넌트
                  * 각 카드: 제목, Badge (위험/주의), 내용, 버핏 명언 (인용구 스타일)
              * **섹션 3: 현재 시장 진단**
                  * S&P 500, 금리, 주요 리스크 항목별 표시
                  * 결론 (고평가) 강조 박스
              * **섹션 4: 마무리**
                  * 다크 테마 그라데이션 Card
                  * 핵심 메시지
                  * 명언 (인용구 스타일, 금색 강조)
                  * P.S. 추가 조언
          * **UI 컴포넌트**:
              * Card, CardHeader, CardTitle, CardContent (shadcn/ui)
              * Accordion, AccordionContent, AccordionItem, AccordionTrigger
              * Badge (variant: destructive, outline)
              * Lucide React Icons (Trash2, Eye, DollarSign, AlertTriangle, ThermometerSun, Quote, TrendingUp)
          * **색상 테마**:
              * SELL: 빨간색 (text-red-600, bg-red-50, border-red-200)
              * HOLD: 녹색 (text-green-600, bg-green-50)
              * 현금 전략: 파란색/주황/녹색 (blue, amber, green)
              * 문제점: 빨간색/노란색 (destructive, yellow)
              * 시장 진단: 파란색 (blue)
              * 마무리: 다크 슬레이트 그라데이션 (from-slate-800 to-slate-900)
          * **반응형**: 
              * 데스크톱: 전체 너비, 그리드 레이아웃
              * 모바일: 1열 스택 레이아웃

      * **`AnalysisDisplay.tsx`** (기존 - 하위 호환성 유지)

          * **기능:** LLM이 생성한 최종 분석 리포트(마크다운)를 화면에 렌더링한다. `format=markdown` 쿼리 파라미터로 요청 시 사용된다.
          * **요구사항:** 
              * `react-markdown` 라이브러리를 사용하여 API로부터 받은 마크다운 텍스트를 HTML로 변환한다.
              * `expected_result.md` 예시와 같이 테이블, 리스트, 강조 등 마크다운 요소가 올바르게 스타일링되어야 한다.
              * 코드 블록이나 복잡한 시각화 없이 텍스트 중심으로 렌더링한다.

#### **2.2. 백엔드 (Backend - Python/FastAPI)**

  * **개발 가이드라인:** FastAPI 관련 코드 작성 시 항상 공식 문서 참고 필수
      * 공식 문서: https://fastapi.tiangolo.com/reference/
      * GitHub 저장소: https://github.com/fastapi/fastapi

  * **엔드포인트 명세:**
      * **`POST /api/analyze`** (단일/다중 이미지 통합)
          * **요청 (Request):**
              * **Content-Type:** `multipart/form-data`
              * **Body:** `files` (이미지 파일 배열, 1-5개)
              * **Query Parameter:** `format` (선택사항: `markdown` 또는 `json`, 기본값: `json`)
      * **처리 로직 (Processing Logic):**
            1.  요청으로부터 이미지 파일 배열(`List[UploadFile]`)을 받는다.
            2.  이미지 파일들을 메모리에서 읽어 **Base64**로 인코딩한다.
            3.  **병렬 처리:** 두 가지 분석을 동시에 수행 (`asyncio.gather` 사용)
               - **3.1 기본 포트폴리오 분석** (2-Step 파이프라인):
                  - 3.1.1 [스텝1: 검색·그라운딩] Google Search Tool 활성화, 마크다운/플레인텍스트로 최신 정보와 사실(facts), 출처(sources), 표(table rows)를 추출한다. `response_mime_type` 미지정.
                  - 3.1.2 [스텝2: 구조화 JSON] 스텝1 산출물(facts/sources/rows)을 컨텍스트로 주고 툴 없이 `response_mime_type="application/json"`으로 순수 JSON을 생성한다. 필요 시 `<JSON_START>/<JSON_END>` 태그 지시와 서버측 안전 추출로 노이즈 제거.
               - **3.2 투자 거장 인사이트 분석** (2-Step 파이프라인):
                  - 3.2.1 [스텝1: 거장 관점 텍스트 분석] Google Search Tool 활성화, Warren Buffett 관점에서 포트폴리오를 평가한 마크다운 텍스트 생성. 핵심 조언, 실행 방안, 적합도 점수 포함. (Phase 1 MVP)
                  - 3.2.2 [스텝2: 구조화 JSON] 스텝1의 텍스트 분석을 `InvestmentMastersContent` JSON 스키마로 변환.
                  - **Phase 2+**: Peter Lynch, Ray Dalio, Benjamin Graham 추가 예정
            4.  서버에서 **Pydantic**으로 JSON을 검증한다(범위·필수 필드·스키마 일치).
            5.  실패 시 1회 자동 보정 재시도(누락 필드·범위 오류만 수정 유도). 최종 실패면 사용자 친화적 400 응답.
            6.  성공 시, 상태 코드 `200 OK`와 함께 **구조화된 JSON 데이터** (5개 탭 포함)를 반환한다.
          * **에러 핸들링 (Error Handling):**
              * 이미지 파일이 아닐 경우: `400 Bad Request`
              * 파일 개수가 1-5개 범위를 벗어날 경우: `400 Bad Request`
              * LLM API 호출 실패 시: `503 Service Unavailable`
              * LLM 응답 형식 오류 시: `500 Internal Server Error`
          * **응답 (Response):** 아래 **3. 데이터 요구사항** 참조

### ## 3. 데이터 요구사항 (Data & API Specification)

#### **3.1. Gemini API 통합 및 구조화된 출력 (Gemini API Integration & Structured Output)**

백엔드가 Google Gen AI Python SDK를 사용하여 Gemini 모델을 호출할 때 사용할 구조화된 출력 설정입니다. [공식 문서](https://ai.google.dev/gemini-api/docs/structured-output?hl=ko#generating-json)를 참고하여 Pydantic 모델을 사용한 스키마 정의를 적용합니다.

**Two-step 생성 전략(권장):**

1) 스텝1: 검색·그라운딩 호출 (Tool 사용)
- 목적: 최신 정보/사실 수집, 표준화된 facts/sources/rows 생성
- 설정: Google Search Tool 활성화, `response_mime_type` 미지정(텍스트 응답)
- 출력 예: `{ facts: [...], sources: [...], rows: [...] }` 텍스트(또는 마크다운)

2) 스텝2: 구조화 JSON 생성 (Tool 미사용)
- 목적: Pydantic 스키마에 100% 일치하는 순수 JSON 생성
- 설정: `response_mime_type: application/json`, Tool 비활성화
- 프롬프트: 스키마 필드별 채우기, 0–100 정수 범위 강제, 한국어, 추가 텍스트 금지, 필요 시 `<JSON_START>/<JSON_END>` 태그 지시
- 서버는 태그·코드블록 제거/브레이스 매칭으로 JSON만 추출 후 Pydantic 검증

이 방식은 Tool과 `application/json` 동시 사용 제한을 우회하면서 최신성(검색)과 스키마 정확성(JSON)을 모두 만족합니다.

**병렬 분석 전략 (Parallel Analysis Strategy):** 🆕

Version 0.3부터는 두 가지 독립적인 분석을 병렬로 수행하여 성능을 최적화합니다:

1) **기본 포트폴리오 분석** (Two-step 파이프라인)
   - Step 1: 검색·그라운딩으로 최신 시장 정보 수집
   - Step 2: 4개 탭 구조화 JSON 생성 (dashboard, deepDive, allStockScores, keyStockAnalysis)

2) **투자 거장 인사이트 분석** (Two-step 파이프라인) 🆕
   - Step 1: 투자 거장 관점에서 텍스트 분석 생성
     - **Phase 1 MVP**: Warren Buffett (가치투자)만 우선 구현
     - **Phase 2+**: Peter Lynch (성장주), Ray Dalio (리스크 관리), Benjamin Graham (펀더멘털) 추가
     - Google Search로 거장의 최신 투자 철학 및 시장 관점 반영
   - Step 2: `investmentMasters` 탭 구조화 JSON 생성

**병렬 처리 구현:**
```python
import asyncio

async def analyze_with_masters(image_data_list: List[bytes]):
    # 두 분석을 병렬로 실행
    portfolio_task = analyze_portfolio_structured(image_data_list)
    masters_task = analyze_investment_masters(image_data_list)
    
    # 동시 실행 및 결과 수집
    portfolio_result, masters_result = await asyncio.gather(
        portfolio_task, 
        masters_task
    )
    
    # 5번째 탭으로 결과 통합
    portfolio_result.portfolioReport.tabs.append({
        "tabId": "investmentMasters",
        "tabTitle": "거장의 시선",
        "content": masters_result
    })
    
    return portfolio_result
```

**병렬 처리의 장점:**
- **성능 향상**: 두 분석을 동시에 처리하여 전체 응답 시간 단축 (약 40-50% 시간 절약)
- **독립성**: 한 분석이 실패해도 다른 분석은 계속 진행 가능
- **확장성**: 향후 추가 분석 모듈을 쉽게 병렬로 추가 가능

**Google Gen AI Python SDK 구조화된 출력 사용법(예시):**
```python
from google import genai
from pydantic import BaseModel

# Pydantic 모델 정의
class PortfolioReport(BaseModel):
    version: str = "1.0"
    reportDate: str
    tabs: List[Tab]

class ApiResponse(BaseModel):
    portfolioReport: PortfolioReport
    processing_time: float
    request_id: str
    images_processed: int

# API 키 설정
client = genai.Client(api_key='YOUR_GEMINI_API_KEY')

# 구조화된 출력 설정
config = {
    "response_mime_type": "application/json",
    "response_schema": PortfolioReport,
    "tools": [{"google_search": {}}]  # Google Search 통합
}

# 이미지와 프롬프트로 포트폴리오 분석 요청
response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=[prompt_text, image_data],
    config=config
)

# 구조화된 응답 받기
structured_data = response.parsed
```

**구조화된 출력의 장점:**
- **일관된 데이터 형식**: JSON 스키마를 통해 항상 동일한 구조의 데이터 보장
- **타입 안전성**: Pydantic 모델을 통한 자동 검증 및 타입 체크
- **프론트엔드 최적화**: 탭 기반 UI에 바로 사용 가능한 구조화된 데이터
- **확장성**: 새로운 필드나 탭 추가 시 스키마만 수정하면 됨

**Google Search 기능 특징:**
- **실시간 정보 검색**: 최신 시장 동향, 뉴스, 재무 정보를 실시간으로 검색
- **정확성 향상**: 웹 기반 최신 데이터로 분석의 정확성과 신뢰성 향상
- **출처 제공**: 검색된 정보의 출처를 자동으로 포함하여 투명성 확보
- **환각 현상 방지**: 실제 웹 데이터 기반으로 응답하여 부정확한 정보 생성 방지

**참고 자료**: 
- Gemini API 상세 정보: `/Users/choongheon/Desktop/Rinia/projects/Portfolio_Evaluation_MVP/Docs/gemini_llms.txt`
- 구조화된 출력: https://ai.google.dev/gemini-api/docs/structured-output?hl=ko#generating-json
- Google Search 통합: https://ai.google.dev/gemini-api/docs/google-search?hl=ko

#### **3.2. 구조화된 JSON 스키마 (Structured JSON Schema)**

**Pydantic 모델 정의 (추가):** 🆕

투자 거장 인사이트를 위한 새로운 Pydantic 모델:

```python
from pydantic import BaseModel, Field
from typing import List, Optional

# Phase 1: 즉시 청산 (SELL)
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

# Phase 1 MVP: Warren Buffett만 포함
# Phase 2+: Peter Lynch, Ray Dalio, Benjamin Graham 추가 예정
```

**포트폴리오 리포트 JSON 구조:**
```json
{
  "portfolioReport": {
    "version": "1.0",
    "reportDate": "2025-09-30",
    "tabs": [
      {
        "tabId": "dashboard",
        "tabTitle": "총괄 요약",
        "content": {
          "overallScore": {
            "title": "포트폴리오 종합 스코어",
            "score": 72,
            "maxScore": 100
          },
          "coreCriteriaScores": [
            {
              "criterion": "성장 잠재력",
              "score": 88,
              "maxScore": 100
            },
            {
              "criterion": "안정성 및 방어력",
              "score": 55,
              "maxScore": 100
            },
            {
              "criterion": "전략적 일관성",
              "score": 74,
              "maxScore": 100
            }
          ],
          "strengths": [
            "선구적인 미래 기술 투자",
            "명확하고 일관된 투자 테마",
            "높은 잠재 수익률"
          ],
          "weaknesses": [
            "극심한 변동성 노출",
            "기술 섹터 집중 리스크",
            "재무적 안정성 부족"
          ]
        }
      },
      {
        "tabId": "deepDive",
        "tabTitle": "포트폴리오 심층 분석",
        "content": {
          "inDepthAnalysis": [
            {
              "title": "성장 잠재력 분석: 미래 기술에 대한 강력한 베팅",
              "score": 88,
              "description": "문영님의 포트폴리오는 '기술 잠재력' 및 'CEO/리더십' 인덱스 점수가 매우 높은 종목들에 집중적으로 투자되어 있어..."
            },
            {
              "title": "안정성 및 방어력 분석: 기술주 특유의 변동성 노출",
              "score": 55,
              "description": "포트폴리오의 안정성 및 방어력 점수는 55점으로 상대적으로 낮은 수준입니다..."
            },
            {
              "title": "전략적 일관성 분석: 명확한 테마 속 집중도 리스크",
              "score": 74,
              "description": "문영님의 포트폴리오는 '양자 컴퓨팅'과 'AI'라는 명확한 투자 테마를 중심으로 구성되어 있어..."
            }
          ],
          "opportunities": {
            "title": "기회 및 개선 방안",
            "items": [
              {
                "summary": "안정적인 '핵심' 자산 추가",
                "details": "현재 포트폴리오에는 변동성을 상쇄할 강력한 '핵심' 자산이 부족합니다..."
              },
              {
                "summary": "What-if 시나리오",
                "details": "만약 TIGER 미국S&P500 ETF 비중을 현재 5백만원대에서 1천만원대로 높인다면..."
              },
              {
                "summary": "유사 테마 내 분산 투자",
                "details": "양자 컴퓨팅 및 AI 테마는 유지하되, 관련 산업 내에서도 서로 다른 세부 기술 분야나 지역에 분산 투자하여..."
              },
              {
                "summary": "리스크 관리 전략 도입",
                "details": "시장의 변동성에 대비하여 일정 비율의 현금을 보유하거나, 방어적인 섹터의 ETF를 소액 편입하는 등의 전략을..."
              }
            ]
          }
        }
      },
      {
        "tabId": "allStockScores",
        "tabTitle": "개별 종목 스코어",
        "content": {
          "scoreTable": {
            "headers": ["주식", "Overall", "펀더멘탈", "기술 잠재력", "거시경제", "시장심리", "CEO/리더십"],
            "rows": [
              {"주식": "팔란티어 (PLTR)", "Overall": 78, "펀더멘탈": 70, "기술 잠재력": 95, "거시경제": 75, "시장심리": 85, "CEO/리더십": 85},
              {"주식": "브로드컴 (AVGO)", "Overall": 82, "펀더멘탈": 85, "기술 잠재력": 80, "거시경제": 80, "시장심리": 80, "CEO/리더십": 85}
              // ... 이하 모든 종목 데이터
            ]
          }
        }
      },
      {
        "tabId": "keyStockAnalysis",
        "tabTitle": "핵심 종목 상세 분석",
        "content": {
          "analysisCards": [
            {
              "stockName": "팔란티어 테크놀로지스 (PLTR)",
              "overallScore": 78,
              "detailedScores": [
                { "category": "펀더멘탈", "score": 70, "analysis": "꾸준한 매출 성장과 최근 GAAP 기준 흑자 전환 성공은 긍정적이나..." },
                { "category": "기술 잠재력", "score": 95, "analysis": "빅데이터 분석 및 AI 분야 독보적인 기술력으로 고담(정부) 및 AIP(상업) 플랫폼 모두에서..." },
                { "category": "거시경제", "score": 75, "analysis": "전 세계적인 AI 도입 가속화의 직접 수혜주..." },
                { "category": "시장심리", "score": 85, "analysis": "CEO의 적극적인 소통과 AI 시장 성장에 대한 기대로 개인 투자자들의 높은 지지를 받습니다..." },
                { "category": "CEO/리더십", "score": 85, "analysis": "독특한 비전과 강력한 리더십으로 혁신을 주도하고 있습니다..." }
              ]
            }
            // ... 이하 다른 핵심 종목 카드
          ]
        }
      },
      {
        "tabId": "investmentMasters",
        "tabTitle": "거장의 시선",
        "content": {
          "masterInsights": [
            {
              "masterName": "Warren Buffett",
              "masterNameKo": "워렌 버핏",
              "philosophy": "가치투자",
              "analysis": {
                "sellPhase": {
                  "assets": [
                    {
                      "name": "Direxion Daily 20+ Year Treasury Bull 3X Shares (TMF)",
                      "reason": "3배 레버리지 상품은 투자가 아닌 투기이며, 장기 보유 시 가치 하락이 필연적",
                      "profitLoss": "-$3,400.96"
                    },
                    {
                      "name": "AST SpaceMobile, Inc. (ASTS)",
                      "reason": "이익을 내지 못하는 기업. Macrotrends에 따르면 2025년 6월 마감 분기 EPS는 $-0.41로 지속적인 적자 상태",
                      "profitLoss": "+$835.38"
                    }
                  ],
                  "totalLiquidation": "$22,946",
                  "breakdown": [
                    "TMF: $10,365.74",
                    "ASTS: $3,374.16",
                    "2563.T: 548,550 JPY ≈ $3,609",
                    "2621.T: 422,982 JPY ≈ $2,783",
                    "381170.KS: 2,895,500 KRW ≈ $2,042"
                  ]
                },
                "holdPhase": {
                  "assets": [
                    {
                      "name": "Broadcom Inc. (AVGO)",
                      "currentHolding": "현재 10주",
                      "action": "보유",
                      "description": "Morningstar에 따르면 ROE가 44.77%로 매우 우수하며 강력한 경쟁 우위를 가진 기업. 단, 현재 PER이 53.48로 고평가 상태이므로 추가 매수는 보류하고 시장 조정을 이용해 비중 확대를 검토.",
                      "metrics": [
                        {"name": "ROE", "value": "44.77%", "color": "green"},
                        {"name": "PER", "value": "53.48", "color": "amber"}
                      ]
                    }
                  ]
                },
                "cashStrategy": {
                  "marketJudgment": "고평가",
                  "marketJudgmentDescription": "YCharts에 따르면 S&P 500의 현재 P/E 비율은 25.90으로, 역사적 평균인 16-20을 크게 상회",
                  "totalCash": "$22,946",
                  "allocations": [
                    {
                      "category": "즉시 투자",
                      "percentage": "10%",
                      "amount": "$2,295",
                      "description": "TIGER US S&P 500 ETF (360750.KS) 즉시 매수",
                      "color": "blue"
                    },
                    {
                      "category": "조건부 매수",
                      "percentage": "30%",
                      "amount": "$6,884",
                      "description": "아래 감시 목록의 목표가 도달 시 분할 매수",
                      "color": "amber"
                    },
                    {
                      "category": "대기 현금",
                      "percentage": "60%",
                      "amount": "$13,767",
                      "description": "상당한 시장 조정(15-20% 하락)을 기다리며 단기 국채(T-bill)나 MMF로 보유",
                      "color": "green"
                    }
                  ],
                  "watchlist": [
                    {
                      "name": "Hyundai Motor Company (005380.KS)",
                      "targetPrice": "200,000원",
                      "currentPrice": "220,000원"
                    },
                    {
                      "name": "Broadcom Inc. (AVGO)",
                      "targetPrice": "$280",
                      "currentPrice": "$338"
                    }
                  ]
                },
                "coreProblems": [
                  {
                    "number": 1,
                    "title": "레버리지 ETF 보유라는 치명적 실수",
                    "content": "TMF(3배 레버리지) 보유로 현재 약 -$3,400 (-24.7%) 손실 기록.",
                    "buffettQuote": "레버리지는 똑똑한 사람도 파산으로 이끄는 가장 빠른 길입니다. 당신이 똑똑하다면 빚을 쓸 이유가 없고, 멍청하다면 빚을 써서는 안 됩니다.",
                    "severity": "위험"
                  },
                  {
                    "number": 2,
                    "title": "수익성 없는 기업에 대한 투기",
                    "content": "ASTS는 Nasdaq의 2025년 컨센서스 EPS 추정치가 $-0.98인 지속적인 적자 기업입니다. 이것은 투자가 아니라 미래에 대한 막연한 희망에 돈을 거는 행위입니다.",
                    "buffettQuote": "투자의 첫 번째 규칙은 돈을 잃지 않는 것이고, 두 번째 규칙은 첫 번째 규칙을 잊지 않는 것입니다. 적자 기업은 두 규칙을 모두 위반할 가능성이 높습니다.",
                    "severity": "위험"
                  },
                  {
                    "number": 3,
                    "title": "불필요한 복잡성과 비용",
                    "content": "JPY 헤지 ETF(2563.T, 2621.T)는 환율 변동을 예측하려는 시도이며, 이는 불가능하고 추가 비용만 발생시킵니다. 훌륭한 기업에 투자했다면 환율은 장기적으로 큰 문제가 되지 않습니다.",
                    "buffettQuote": "단순함을 유지하십시오. 복잡한 상품은 판매자에게만 이로울 뿐, 구매자에게는 거의 이득이 되지 않습니다.",
                    "severity": "주의"
                  }
                ],
                "marketDiagnosis": {
                  "items": [
                    {
                      "title": "S&P 500",
                      "content": "P/E 비율 25.90 (YCharts 기준). 역사적 평균을 크게 웃도는 수준."
                    },
                    {
                      "title": "금리",
                      "content": "미국 10년 만기 국채 수익률 4.11%, Fed 기준 금리 4.25% (TradingEconomics 기준). 높은 금리는 기업의 미래 이익 가치를 할인시켜 주식 시장에 부담으로 작용합니다."
                    },
                    {
                      "title": "주요 리스크",
                      "content": "Bank of England가 지적한 바와 같이, 지정학적 긴장, 높은 자산 가치에 따른 급격한 시장 조정 가능성, 글로벌 무역 분절화 등이 상존합니다."
                    }
                  ],
                  "conclusion": "고평가",
                  "conclusionDetail": "현재 주식시장은 미래의 성장을 지나치게 낙관적으로 가격에 반영하고 있습니다. 따라서 공격적인 투자보다는 현금 비중을 높여 좋은 기회를 기다리는 것이 현명합니다. 이 진단이 위 현금 전략에서 대기 현금을 60%로 설정한 직접적인 이유입니다."
                },
                "closing": {
                  "coreMessage": "당신의 포트폴리오는 레버리지, 투기성 주식, 불필요한 파생상품이라는 세 가지 독을 품고 있습니다. 이 독들을 즉시 제거하고, 검증된 우량 기업과 S&P 500 지수에만 집중하여 현금을 들고 인내심 있게 기다려야 합니다.",
                  "quote": "위대한 투자는 복잡하지 않습니다. 단순하지만 쉽지 않을 뿐입니다.",
                  "author": "워렌 버핏",
                  "postscript": "시장의 소음에 귀를 닫고, 당신이 완전히 이해하는 단순하고 훌륭한 자산만 매수하십시오."
                }
              }
            }
          ]
        }
      }
      // Phase 1 MVP: Warren Buffett만 포함
      // Phase 2+: Peter Lynch, Ray Dalio, Benjamin Graham 추가 예정
    ]
  }
}
```

#### **3.3. API 응답 형식 (API Response Schema)**

  * **성공 (Success - `200 OK`):**

    ```json
    {
      "portfolioReport": {
        "version": "1.0",
        "reportDate": "2025-09-30",
        "tabs": [
          // 위의 JSON 구조와 동일
        ]
      },
      "processing_time": 15.2,
      "request_id": "uuid-string",
      "images_processed": 3
    }
    ```

  * **실패 (Error - `4xx` or `5xx`):**

    ```json
    {
      "error": "분석 중 오류가 발생했습니다.",
      "detail": "구체적인 오류 내용",
      "code": "400"
    }
    ```

#### **3.4. 탭 기반 UI 구조 (Tab-based UI Structure)**

**탭 1: 총괄 요약 (Dashboard)**
- 포트폴리오 종합 스코어 (큰 숫자로 강조)
- 3대 핵심 기준 스코어 (프로그레스 바 형태)
- 강점/약점 (아이콘과 함께 카드 형태)

**탭 2: 포트폴리오 심층 분석 (Deep Dive)**
- 각 기준별 상세 분석 (점수와 함께 설명)
- 기회 및 개선 방안 (액션 아이템 형태)

**탭 3: 개별 종목 스코어 (All Stock Scores)**
- 모든 종목의 점수 테이블 (정렬 가능)
- 점수별 색상 코딩 (높은 점수: 녹색, 낮은 점수: 빨간색)

**탭 4: 핵심 종목 상세 분석 (Key Stock Analysis)**
- 주요 종목들의 상세 분석 카드
- 각 종목별 5가지 기준 점수와 분석

**탭 5: 거장의 시선 (Investment Masters)** 🆕
- **Phase 1 MVP**: Warren Buffett 1명 (단일 카드 중앙 배치)
- **Phase 2+**: 추가 거장 (Peter Lynch, Ray Dalio, Benjamin Graham) - 2x2 그리드로 확장
- 각 카드 구성:
  - 거장 이름 (영문/한글) 및 투자 철학 태그
  - 핵심 조언 (2-3문장, 인용구 스타일)
  - 실행 방안 (3-4개 체크리스트)
  - 포트폴리오 적합도 점수 (프로그레스 바)
- 거장별 차별화된 색상 테마
- 반응형 디자인

#### **3.5. 투자 거장 인사이트 프롬프트 전략** 🆕

**Step 1: Warren Buffett 관점 텍스트 분석 프롬프트** (Phase 1 MVP)

```
**역할**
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
```

**Phase 2+ 확장 예정:**
- Peter Lynch (성장주 투자) 프롬프트 추가
- Ray Dalio (리스크 관리) 프롬프트 추가
- Benjamin Graham (펀더멘털 분석) 프롬프트 추가

**Step 2: JSON 구조화 프롬프트** (Phase 1 MVP: Warren Buffett만)

```
당신은 데이터 변환 전문가입니다. 아래 Warren Buffett의 분석 결과를 구조화된 JSON으로 변환하세요.

## 입력 데이터:
[Step 1에서 생성된 워렌 버핏 마크다운 텍스트 - 4개 섹션 전체]

## 출력 JSON 구조:
{
  "masterInsights": [
    {
      "masterName": "Warren Buffett",
      "masterNameKo": "워렌 버핏",
      "philosophy": "가치투자",
      "analysis": {
        "sellPhase": {
          "assets": [
            {
              "name": "자산명 (예: Direxion Daily 20+ Year Treasury Bull 3X Shares (TMF))",
              "reason": "매도 이유",
              "profitLoss": "손익 (예: -$3,400.96)"
            }
          ],
          "totalLiquidation": "$22,946",
          "breakdown": ["TMF: $10,365.74", "ASTS: $3,374.16", ...]
        },
        "holdPhase": {
          "assets": [
            {
              "name": "Broadcom Inc. (AVGO)",
              "currentHolding": "현재 10주",
              "action": "보유",
              "description": "상세 설명",
              "metrics": [
                {"name": "ROE", "value": "44.77%", "color": "green"},
                {"name": "PER", "value": "53.48", "color": "amber"}
              ]
            }
          ]
        },
        "cashStrategy": {
          "marketJudgment": "고평가",
          "marketJudgmentDescription": "S&P 500의 현재 P/E 비율은 25.90으로...",
          "totalCash": "$22,946",
          "allocations": [
            {
              "category": "즉시 투자",
              "percentage": "10%",
              "amount": "$2,295",
              "description": "TIGER US S&P 500 ETF (360750.KS) 즉시 매수",
              "color": "blue"
            }
          ],
          "watchlist": [
            {
              "name": "Hyundai Motor Company (005380.KS)",
              "targetPrice": "200,000원",
              "currentPrice": "220,000원"
            }
          ]
        },
        "coreProblems": [
          {
            "number": 1,
            "title": "레버리지 ETF 보유라는 치명적 실수",
            "content": "TMF(3배 레버리지) 보유로 현재 약 -$3,400 (-24.7%) 손실 기록.",
            "buffettQuote": "레버리지는 똑똑한 사람도 파산으로 이끄는 가장 빠른 길입니다...",
            "severity": "위험"
          }
        ],
        "marketDiagnosis": {
          "items": [
            {"title": "S&P 500", "content": "P/E 비율 25.90 (YCharts 기준)..."}
          ],
          "conclusion": "고평가",
          "conclusionDetail": "현재 주식시장은 미래의 성장을 지나치게..."
        },
        "closing": {
          "coreMessage": "당신의 포트폴리오는 레버리지, 투기성 주식...",
          "quote": "위대한 투자는 복잡하지 않습니다. 단순하지만 쉽지 않을 뿐입니다.",
          "author": "워렌 버핏",
          "postscript": "시장의 소음에 귀를 닫고..."
        }
      }
    }
  ]
}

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
```

**Phase 2+ 확장 예정:**
- Peter Lynch, Ray Dalio, Benjamin Graham을 배열에 추가
- 각 거장별 독립적인 analysis 구조

#### **3.6. 출력 예시 (Example Output)** 🆕

아래는 실제 포트폴리오 분석 결과 예시입니다:

<details>
<summary>Warren Buffett 분석 예시 (클릭하여 펼치기)</summary>

```markdown
### 1. 포트폴리오 재구성 전략

**Phase 1: 즉시 청산 (SELL)**
* **Direxion Daily 20+ Year Treasury Bull 3X Shares (TMF)** - 3배 레버리지 상품은 투자가 아닌 투기이며, 장기 보유 시 가치 하락이 필연적. / 손익: **-$3,400.96**
* **AST SpaceMobile, Inc. (ASTS)** - 이익을 내지 못하는 기업. Macrotrends에 따르면 2025년 6월 마감 분기 EPS는 $-0.41로 지속적인 적자 상태. / 손익: **+$835.38**
* **iShares S&P 500 JPY Hedged ETF (2563.T)** - 통화 헤징은 불필요한 비용을 발생시키고 환율 예측이라는 또 다른 투기 행위. / 손익: **+66,750 JPY**
* **iShares 20+ Year US Treasury Bond JPY Hedged ETF (2621.T)** - 위와 동일한 이유. 통화 헤징은 장기 투자에 불리. / 손익: **-67,662 JPY**
* **TIGER US Tech Top 10 INDXX ETF (381170.KS)** - 소수 기술주에 대한 과도한 집중은 위험. S&P 500 지수 투자로 충분. / 손익: **+28,500 KRW**

**총 청산 예상 금액: $22,946**
*(환율 적용: 1 USD = 1418 KRW, 1 USD = 152 JPY)*

**Phase 2: 보유 및 재평가 (HOLD)**
* **Broadcom Inc. (AVGO)** - 현재 10주 → **보유**. Morningstar에 따르면 ROE가 44.77%로 매우 우수하며 강력한 경쟁 우위를 가진 기업. 단, 현재 PER이 53.48로 고평가 상태이므로 추가 매수는 보류하고 시장 조정을 이용해 비중 확대를 검토.
* **Hyundai Motor Company (005380.KS)** - 현재 30주 → **보유**. Morningstar 기준 PER 4.92, PBR 0.51로 저평가 상태. ROE는 11.86%로 다소 아쉬우나, 글로벌 시장 지위와 브랜드 파워를 고려할 때 장기 보유 가치 존재.
* **TIGER US S&P 500 ETF (360750.KS)** - 현재 83주 → **보유 및 비중 확대**. 미국 경제 전체에 투자하는 가장 합리적인 방법. 청산 자금의 일부를 이 ETF에 꾸준히 투입할 것.

**Phase 3: 현금 운용 전략**
* **시장 판단:** **고평가**. YCharts에 따르면 S&P 500의 현재 P/E 비율은 25.90으로, 역사적 평균인 16-20을 크게 상회.
* **청산 자금 $22,946 배분 계획:**
    * **즉시 투자 (10%):** $2,295 → TIGER US S&P 500 ETF (360750.KS) 즉시 매수.
    * **조건부 매수 (30%):** $6,884 → 아래 감시 목록의 목표가 도달 시 분할 매수.
    * **대기 현금 (60%):** $13,767 → 상당한 시장 조정(15-20% 하락)을 기다리며 단기 국채(T-bill)나 MMF로 보유.
* **매수 감시 목록 (Watchlist):**
    * **Hyundai Motor Company (005380.KS):** 목표가 200,000원 (현재 220,000원)
    * **Broadcom Inc. (AVGO):** 목표가 $280 (현재 약 $338)

---

### 2. 이 전략이 필요한 이유: 핵심 문제점 3가지

1.  **레버리지 ETF 보유라는 치명적 실수**
    * **내용:** TMF(3배 레버리지) 보유로 현재 약 -$3,400 (-24.7%) 손실 기록.
    * **버핏:** "레버리지는 똑똑한 사람도 파산으로 이끄는 가장 빠른 길입니다. 당신이 똑똑하다면 빚을 쓸 이유가 없고, 멍청하다면 빚을 써서는 안 됩니다."
2.  **수익성 없는 기업에 대한 투기**
    * **내용:** ASTS는 Nasdaq의 2025년 컨센서스 EPS 추정치가 $-0.98인 지속적인 적자 기업입니다. 이것은 투자가 아니라 미래에 대한 막연한 희망에 돈을 거는 행위입니다.
    * **버핏:** "투자의 첫 번째 규칙은 돈을 잃지 않는 것이고, 두 번째 규칙은 첫 번째 규칙을 잊지 않는 것입니다. 적자 기업은 두 규칙을 모두 위반할 가능성이 높습니다."
3.  **불필요한 복잡성과 비용**
    * **내용:** JPY 헤지 ETF(2563.T, 2621.T)는 환율 변동을 예측하려는 시도이며, 이는 불가능하고 추가 비용만 발생시킵니다. 훌륭한 기업에 투자했다면 환율은 장기적으로 큰 문제가 되지 않습니다.
    * **버핏:** "단순함을 유지하십시오. 복잡한 상품은 판매자에게만 이로울 뿐, 구매자에게는 거의 이득이 되지 않습니다."

---

### 3. 현재 시장 진단

* **S&P 500:** P/E 비율 25.90 (YCharts 기준). 역사적 평균을 크게 웃도는 수준.
* **금리:** 미국 10년 만기 국채 수익률 4.11%, Fed 기준 금리 4.25% (TradingEconomics 기준). 높은 금리는 기업의 미래 이익 가치를 할인시켜 주식 시장에 부담으로 작용합니다.
* **주요 리스크:** Bank of England가 지적한 바와 같이, 지정학적 긴장, 높은 자산 가치에 따른 급격한 시장 조정 가능성, 글로벌 무역 분절화 등이 상존합니다.
* **결론:** **고평가**. 현재 주식시장은 미래의 성장을 지나치게 낙관적으로 가격에 반영하고 있습니다. 따라서 공격적인 투자보다는 현금 비중을 높여 좋은 기회를 기다리는 것이 현명합니다. 이 진단이 위 현금 전략에서 대기 현금을 60%로 설정한 직접적인 이유입니다.

---

### 4. 마무리

* **핵심 메시지:**
    당신의 포트폴리오는 레버리지, 투기성 주식, 불필요한 파생상품이라는 세 가지 독을 품고 있습니다. 이 독들을 즉시 제거하고, 검증된 우량 기업과 S&P 500 지수에만 집중하여 현금을 들고 인내심 있게 기다려야 합니다.

"위대한 투자는 복잡하지 않습니다.
단순하지만 쉽지 않을 뿐입니다."

**워렌 버핏**

* **P.S.** 시장의 소음에 귀를 닫고, 당신이 완전히 이해하는 단순하고 훌륭한 자산만 매수하십시오.
```

</details>

**특징:**
- 구체적인 금액과 손익 제시
- 검색 결과 출처 인용 (Macrotrends, Morningstar, YCharts, TradingEconomics 등)
- 명확한 매수/매도/보유 결정
- 시장 상황에 따른 현금 배분 전략
- 워렌 버핏의 실제 명언 인용

-----

### ## 4. 기술 스택 (Technology Stack)

  * **프론트엔드:** Next.js 15.5.3 (TypeScript)
  * **UI 라이브러리:** Tailwind CSS, Headless UI (탭 컴포넌트)
  * **차트/시각화:** Chart.js 또는 Recharts (점수 시각화)
  * **백엔드:** Python 3.13.7, FastAPI 0.116.1
    * 공식 문서: https://fastapi.tiangolo.com/reference/
    * GitHub 저장소: https://github.com/fastapi/fastapi
    * 특징: 고성능, 자동 문서화, 타입 힌트 지원
  * **AI 모델:** Google Gemini 2.5 Flash API (google-genai Python SDK)
    * **구조화된 출력**: Pydantic 모델을 사용한 JSON 스키마 정의
    * **Google Search 통합**: Gemini API의 `google_search` 도구를 활용한 실시간 웹 검색
    * **그라운딩 기능**: 검색된 정보를 기반으로 한 정확한 분석 제공
  * **데이터 검증:** Pydantic (백엔드), Zod (프론트엔드)
  * **클라우드 스토리지:** Google Cloud Storage
  * **배포:** Vercel (Frontend), Render (Backend)

-----

### ## 5. 범위 외 (Out of Scope for MVP)

  * 사용자 회원가입 및 로그인
  * 포트폴리오 데이터 저장 및 이력 관리
  * 추출된 데이터를 기반으로 한 **2차 분석** (위험도, 자산 배분 시각화 등)
  * 실시간 시세 연동
  * 다크 모드 등 UI 테마 기능
  * 탭 간 데이터 공유 및 비교 기능
  * **거장의 시선 - 추가 거장** (Phase 2+ 예정):
    * Peter Lynch (피터 린치) - 성장주 투자 관점
    * Ray Dalio (레이 달리오) - 리스크 관리 및 분산투자 관점
    * Benjamin Graham (벤자민 그레이엄) - 펀더멘털 분석 관점

-----

### ## 6. 보안 및 개인정보 보호 (Security & Privacy)

  * 업로드된 이미지는 처리 완료 후 즉시 삭제한다. (프로덕션 기본값)
  * 선택적 스토리지(GCS)는 개발/디버깅 목적의 일시 보관에만 사용하며 만료 정책을 적용한다.
  * Gemini API 키는 환경 변수로 관리하고 서버 사이드에서만 사용한다.
  * Google Gen AI SDK의 안전 설정을 적용하여 부적절한 콘텐츠 생성을 방지한다.
  * 파일 크기 제한(예: 10MB)과 허용 확장자(PNG, JPEG) 검증을 수행한다.
  * 다중 이미지 업로드 시 최대 5개 파일 제한을 적용한다.

-----

### ## 7. 성능 최적화 (Performance)

  * Google Gen AI Python SDK를 통한 Gemini 2.5 Flash API의 설정을 조절하여 비용이나 속도보다 **분석의 상세함과 품질**을 최우선으로 한다.
  * **구조화된 출력 최적화**: JSON 스키마를 통한 일관된 데이터 형식으로 프론트엔드 렌더링 성능 향상
  * **Google Search 최적화**: 검색 쿼리를 효율적으로 구성하여 관련성 높은 정보만 검색하고 응답 시간을 단축한다.
  * **다중 이미지 처리 최적화**: 단일 API 요청으로 여러 이미지를 처리하여 효율성을 극대화한다.
  * 동일 이미지 반복 분석에 대한 캐싱 전략(해시 기반 중복 방지)을 적용한다.
  * 비동기 I/O로 업로드/LLM 호출/Google Search 파이프라인을 병렬화한다.
  * **검색 결과 캐싱**: 동일한 검색 쿼리에 대해 일정 시간 동안 캐시된 결과를 활용하여 API 호출 비용을 절약한다.
  * **탭 기반 렌더링**: 필요한 탭만 렌더링하여 초기 로딩 시간 단축
  * **병렬 분석 최적화** 🆕:
    * `asyncio.gather`를 사용하여 기본 포트폴리오 분석과 거장 인사이트 분석을 병렬로 실행
    * 두 분석이 독립적으로 실행되어 전체 응답 시간을 약 40-50% 단축
    * Step 1(텍스트 분석)과 Step 2(JSON 구조화)도 각각 캐싱되어 중복 호출 방지
    * 거장 인사이트 분석 실패 시에도 기본 분석 결과는 정상 반환 (Graceful degradation)

-----

### ## 8. 테스트 및 배포 (Testing & CI/CD)

  * 단위 테스트: 이미지 처리 로직, 프롬프트 유효성 테스트, Google Search API 호출 테스트, JSON 스키마 검증 테스트
  * 통합 테스트: 실제 샘플 스크린샷으로 엔드투엔드 검증, Google Search 결과 검증, 탭 UI 렌더링 테스트
  * **구조화된 출력 테스트**: JSON 스키마 준수, Pydantic 모델 검증, 프론트엔드 파싱 테스트
  * **Google Search 테스트**: 검색 쿼리 생성, 결과 파싱, 출처 정보 추출 테스트
  * **투자 거장 인사이트 테스트** 🆕:
    * `InvestmentMastersContent` Pydantic 모델 검증 테스트
    * **Phase 1 MVP**: Warren Buffett 조언 품질 평가 (가치투자 철학 정합성)
    * 적합도 점수 범위 검증 (0-100)
    * 실행 방안 항목 개수 검증 (3-4개)
    * 병렬 처리 성능 테스트 (기본 분석 vs 병렬 분석 응답 시간 비교)
    * Graceful degradation 테스트 (거장 분석 실패 시 기본 분석 반환 확인)
    * **Phase 2+**: 추가 거장 테스트 (Lynch, Dalio, Graham)
  * 사용자 수용 테스트(UAT): 다양한 브로커리지 UI 스킨에 대한 견고성 확인, 검색 결과 정확성 검증, 5개 탭 UI 사용성 테스트
  * CI/CD: 메인 병합 시 자동 빌드/배포(프론트: Vercel, 백엔드: Render), 시크릿 관리, Google Search API 키 관리