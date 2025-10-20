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
            reportDate: '2025-01-01',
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
