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
