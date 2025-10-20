// src/types/portfolio.ts

/**
 * 파일 업로드 상태
 */
export type UploadStatus = 'idle' | 'loading' | 'success' | 'error';

/**
 * 이미지 업로드 요청
 */
export interface ImageUploadRequest {
  file: File;
}

/**
 * 포트폴리오 분석 응답
 */
export interface AnalysisResponse {
  content: string;          // 마크다운 형식의 분석 결과
  processing_time: number;  // 처리 시간 (초)
  request_id: string;       // 요청 ID
  images_processed?: number; // 처리된 이미지 수 (옵셔널, 하위 호환성)
}

/**
 * API 에러 응답
 */
export interface ApiError {
  error: string;
  detail?: string;
  code?: string;
}

/**
 * 이미지 업로드 상태
 */
export interface UploadState {
  status: UploadStatus;
  files: File[];        // File[] 배열로 변경
  previews: string[];   // string[] 배열로 변경
  error: string | null;
}

/**
 * 분석 결과 상태
 */
export interface AnalysisState {
  status: UploadStatus;
  data: AnalysisResult | null;
  error: string | null;
}

/**
 * 파일 유효성 검사 결과
 */
export interface FileValidationResult {
  isValid: boolean;
  error?: string;
}

/**
 * 지원되는 이미지 타입
 */
export const SUPPORTED_IMAGE_TYPES = ['image/png', 'image/jpeg', 'image/jpg'] as const;
export type SupportedImageType = typeof SUPPORTED_IMAGE_TYPES[number];

/**
 * 파일 크기 제한 (10MB)
 */
export const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10MB in bytes

/**
 * 다중 파일 상수
 */
export const MAX_FILES = 5; // 최대 파일 수

// ============================================
// 구조화된 출력 타입 (Phase 6 추가)
// ============================================

export interface ScoreData {
  title: string;
  score: number;
  maxScore: number;
}

export interface CoreCriteriaScore {
  criterion: string;
  score: number;
  maxScore: number;
}

export interface DashboardContent {
  overallScore: ScoreData;
  coreCriteriaScores: CoreCriteriaScore[];
  strengths: string[];
  weaknesses: string[];
}

export interface InDepthAnalysisItem {
  title: string;
  score: number;
  description: string;
}

export interface OpportunityItem {
  summary: string;
  details: string;
}

export interface Opportunities {
  title: string;
  items: OpportunityItem[];
}

export interface DeepDiveContent {
  inDepthAnalysis: InDepthAnalysisItem[];
  opportunities: Opportunities;
}

export interface ScoreTable {
  headers: string[];
  rows: Record<string, string | number>[];
}

export interface AllStockScoresContent {
  scoreTable: ScoreTable;
}

export interface DetailedScore {
  category: string;
  score: number;
  analysis: string;
}

export interface AnalysisCard {
  stockName: string;
  overallScore: number;
  detailedScores: DetailedScore[];
}

export interface KeyStockAnalysisContent {
  analysisCards: AnalysisCard[];
}

export type TabContent =
  | DashboardContent
  | DeepDiveContent
  | AllStockScoresContent
  | KeyStockAnalysisContent
  | InvestmentMastersContent;

export interface Tab {
  tabId: string;
  tabTitle: string;
  content: TabContent;
}

export interface PortfolioReport {
  version: string;
  reportDate: string;
  tabs: Tab[];
}

export interface StructuredAnalysisResponse {
  portfolioReport: PortfolioReport;
  processing_time: number;
  request_id: string;
  images_processed: number;
}

// Union 타입 정의
export type AnalysisResult = StructuredAnalysisResponse | AnalysisResponse;

// 타입 가드 함수
export function isStructuredResponse(
  response: AnalysisResult
): response is StructuredAnalysisResponse {
  return (response as StructuredAnalysisResponse).portfolioReport !== undefined;
}

// ============================================
// TabContent 서브타입 가드 (UI 렌더링 안전성 강화)
// ============================================
export function isDashboardContent(content: TabContent): content is DashboardContent {
  return (
    typeof (content as any)?.overallScore === 'object' &&
    Array.isArray((content as any)?.coreCriteriaScores) &&
    Array.isArray((content as any)?.strengths) &&
    Array.isArray((content as any)?.weaknesses)
  );
}

export function isDeepDiveContent(content: TabContent): content is DeepDiveContent {
  return (
    Array.isArray((content as any)?.inDepthAnalysis) &&
    typeof (content as any)?.opportunities === 'object'
  );
}

export function isAllStockScoresContent(content: TabContent): content is AllStockScoresContent {
  return typeof (content as any)?.scoreTable === 'object';
}

export function isKeyStockAnalysisContent(content: TabContent): content is KeyStockAnalysisContent {
  return Array.isArray((content as any)?.analysisCards);
}

// ============================================
// 투자 거장 인사이트 타입 (Phase 8 추가)
// ============================================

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
