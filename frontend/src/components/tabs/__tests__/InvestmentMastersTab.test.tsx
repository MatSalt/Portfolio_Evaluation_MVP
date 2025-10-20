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
    // Accordion이 닫혀있으므로 Phase 1 헤더만 확인
    expect(screen.getByText('Phase 1: 즉시 청산 (SELL)')).toBeInTheDocument();
    // "1개 자산"이 여러 곳에 있으므로 첫 번째만 확인
    expect(screen.getAllByText('1개 자산')[0]).toBeInTheDocument();
  });

  it('should render HOLD assets', () => {
    render(<InvestmentMastersTab content={mockMastersContent} />);
    // Accordion이 닫혀있으므로 Phase 2 헤더만 확인
    expect(screen.getByText('Phase 2: 보유 및 재평가 (HOLD)')).toBeInTheDocument();
    // "1개 자산"이 여러 곳에 있으므로 두 번째 확인
    expect(screen.getAllByText('1개 자산')[1]).toBeInTheDocument();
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
    // "고평가"가 여러 곳에 있으므로 첫 번째만 확인
    expect(screen.getAllByText('고평가')[0]).toBeInTheDocument();
  });

  it('should render closing message', () => {
    render(<InvestmentMastersTab content={mockMastersContent} />);
    expect(screen.getByText(/레버리지, 투기, 파생상품 제거/)).toBeInTheDocument();
    expect(screen.getByText(/위대한 투자는 단순하다/)).toBeInTheDocument();
  });
});
