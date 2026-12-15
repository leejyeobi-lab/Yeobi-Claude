"""AI 크레딧 점검 보고서 차트 (jy-chart-kit 규칙). 값은 보고서 본문에 인용한 공개 보도 수치."""
import sys, os
sys.path.insert(0, sys.argv[1])          # tools/jy-chart-kit
import jychart as j
O = sys.argv[2]; os.makedirs(O, exist_ok=True)
C = j.SIZE['C']; A = j.SIZE['A']

# 1. 3개월 스프레드 확대폭
j.bar(f'{O}/c01_spread_chg', ['데이터센터 프로젝트채', '칩 제조사', '클라우드 기업'], {'확대폭': [118, 30, 18]},
      unit='(bp)', size=C, highlight=['데이터센터 프로젝트채'])
# 1-2. CoreWeave 포함
j.bar(f'{O}/c02_spread_chg_cw', ['DC 프로젝트채', 'CoreWeave 무담보', '칩 제조사', '클라우드'], {'확대폭': [118, 557, 30, 18]},
      unit='(bp)', size=C, highlight=['CoreWeave 무담보'])
# 2. 스프레드 수준 변화
j.bar(f'{O}/c03_spread_level', ['데이터센터 ABS (A등급)', '메타 회사채'], {'이전': [192, 130], '최근': [274, 170]},
      unit='(bp)', size=C, colors=[j.SLATE, j.INK])
# 3. CoreWeave 금리
j.hbar(f'{O}/c04_cw_rates', ['신규 담보대출', '평균 조달금리', '기존 표면금리', '2032년물', '2031년물'],
       [7.4, 8.0, 9.75, 14.8, 17.9], unit='(%)', size=C, highlight=['2031년물'], suffix='%')
# 4. CoreWeave 만기
j.bar(f'{O}/c05_cw_maturity', ['2027', '2030', '2031', '2032'], {'원금 만기': [11.0, 11.1, 9.4, 10.4]},
      unit='(십억 달러)', size=C, highlight=['2027'])
# 5. 오라클 RPO / 부도확률
j.bar(f'{O}/c06_orcl_rpo', ['8월', '11월 말'], {'RPO': [664, 638]}, unit='(십억 달러)', size=j.SIZE['D'])
j.bar(f'{O}/c07_orcl_pd', ['1년 전', '최근'], {'부도확률': [10, 29]}, unit='(%)', size=j.SIZE['D'], highlight=['최근'])
# 6. 회사채 발행 집중도 (하나증권: 21개사 약 3,700억 달러, 하이퍼스케일러 약 73%)
j.stack(f'{O}/c08_issuance', ['AI 관련 21개사 (2026년 10월 말)'], {'5대 하이퍼스케일러': [2701], '기타': [999]},
        unit='(억 달러)', size=C, totals=True, colors=[j.INK, j.MIST])
# 7. 리스 약정
j.bar(f'{O}/c09_leases', ['미개시 리스 (5개사)', '총 리스 약정 (5개사)', '총 리스 약정 (6개사)'], {'약정': [662, 969, 1200]},
      unit='(십억 달러)', size=C)
# 8. 하이일드 비중
j.bar(f'{O}/c10_hy_share', ['지수 내 비중', '2026년 순발행 비중'], {'AI 관련 채권': [4, 40]}, unit='(%)', size=C,
      highlight=['2026년 순발행 비중'])
# 9. GPU 담보 예시
x = ['0%', '-10%', '-20%', '-30%', '-40%', '-50%', '-60%']
j.line(f'{O}/c11_ltv', x, {'담보가치': [100, 90, 80, 70, 60, 50, 40],
                            '대출원금 (LTV 70%)': [70] * 7, '대출원금 (LTV 60%)': [60] * 7},
       unit='(지수)', size=C, colors=[j.INK, j.CORAL, j.SLATE], ylim=(0, 110))
print('ok')
