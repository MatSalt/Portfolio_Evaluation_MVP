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
            "buffettQuote": "레버리지는 똑똑한 사람도 파산으로 이끄는 가장 빠른 길입니다.",
            "severity": "위험"
          }},
          {{
            "number": 2,
            "title": "고위험 성장주 과다 집중",
            "content": "미수익성 기업들(IonQ, Oklo, Recursion 등)에 과도한 비중 배치.",
            "buffettQuote": "위험은 자신이 무엇을 하고 있는지 모를 때 발생합니다.",
            "severity": "주의"
          }},
          {{
            "number": 3,
            "title": "현금 보유율 부족",
            "content": "시장 기회 포착을 위한 충분한 현금 준비금 부족.",
            "buffettQuote": "현금은 옵션입니다. 기회가 올 때까지 기다릴 수 있는 자유를 줍니다.",
            "severity": "주의"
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
   - ### 2. 핵심 문제점 3가지 → coreProblems (정확히 3개, 반드시 채워야 함)
   - ### 3. 현재 시장 진단 → marketDiagnosis
   - ### 4. 마무리 → closing
3. 모든 금액, 비율, 점수는 문자열로 유지
4. color 필드는 UI 테마용 (blue, amber, green, red, yellow)
5. severity는 "위험" 또는 "주의"만 사용
6. coreProblems는 반드시 3개 항목을 생성해야 함 (빈 배열 절대 금지)
7. 순수 JSON만 출력 (코드 블록 없이)
"""
            
            # Gemini API 호출 설정 (순수 JSON 모드, 스키마 없음)
            config = GenerateContentConfig(
                temperature=0.3,  # 낮은 temperature로 일관성 유지
                response_mime_type="application/json",
                # response_schema 제거 - 순수 JSON 텍스트로 받음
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
