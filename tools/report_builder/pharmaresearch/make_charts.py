"""파마리서치 3Q26 IR Review 차트 (jy-chart-kit 규칙).
값은 회사 IR 실적 Review(1Q26·2Q26·3Q26, 잠정)와 2025 사업보고서. 단위: 억원(백만원 ÷ 100, 반올림)."""
import os
import sys

sys.path.insert(0, sys.argv[1])          # tools/jy-chart-kit
import jychart as j

O = sys.argv[2]
os.makedirs(O, exist_ok=True)
C, D = j.SIZE['C'], j.SIZE['D']
Q = ['1Q25', '2Q25', '3Q25', '4Q25', '1Q26', '2Q26', '3Q26']
eok = lambda xs: [round(v / 100) for v in xs]  # noqa: E731

REV = [116910, 140607, 135426, 143345, 146100, 178705, 171542]
GP = [85446, 107198, 109144, 109429, 112926, 137547, 129973]
OP = [44734, 55878, 61871, 51914, 57292, 66470, 62627]
NI = [36027, 42045, 50853, 39331, 48748, 56229, 30233]
DEV = [69452, 84986, 76750, 83247, 79549, 96683, 87086]
COS = [27913, 30771, 35183, 37778, 42155, 60171, 61986]
PHA = [17177, 20452, 21987, 22924, 21419, 18399, 19358]
D_DEV = [48295, 60718, 57165, 59694, 58404, 64497, 57126]
X_DEV = [21157, 24269, 19584, 23553, 21145, 32186, 29960]
D_COS = [10678, 11281, 13246, 12132, 15300, 16584, 19863]
X_COS = [17235, 19489, 21937, 25647, 26854, 43587, 42123]
X_TOT = [45262, 51892, 50526, 59259, 58777, 84017, 81608]
pct = lambda a, b: [round(x / y * 100, 1) for x, y in zip(a, b)]  # noqa: E731

# 1. 분기 매출 + 영업이익률
j.bar_line(f'{O}/c01_rev_opm', Q, eok(REV), pct(OP, REV), '매출액', '영업이익률 (우)',
           unit='(억원)', size=C, dec=0, dec_line=1, line_labels=None)
# 2. 사업부별 매출 (기타 제외)
j.stack(f'{O}/c02_segments', Q, {'의료기기': eok(DEV), '의약품': eok(PHA), '화장품': eok(COS)},
        unit='(억원)', size=C, colors=[j.INK, j.SLATE, j.CORAL], dec=0)
# 3. 국내 의료기기 매출 전년비 성장률 (IR 3Q26 4쪽)
j.bar(f'{O}/c03_dom_device', ['3Q25', '4Q25', '1Q26', '2Q26', '3Q26'], {'전년비': [59, 43, 21, 6, 0]},
      unit='(%)', size=C, highlight=['3Q26'], dec=0)
# 4. 수출 품목별 + 수출 비중
j.bar_line(f'{O}/c04_export', Q, eok(X_TOT), pct(X_TOT, REV), '수출 매출', '수출 비중 (우)',
           unit='(억원)', size=C, dec=0, dec_line=1, line_labels=None)
j.bar(f'{O}/c05_export_mix', Q, {'의료기기 수출': eok(X_DEV), '화장품 수출': eok(X_COS)},
      unit='(억원)', size=C, colors=[j.INK, j.CORAL], dec=0)
# 5. 이익률
j.line(f'{O}/c06_margins', Q, {'매출총이익률': pct(GP, REV), '영업이익률': pct(OP, REV)},
       unit='(%)', size=C, colors=[j.INK, j.CORAL], dec=1, ylim=(25, 90))
j.bar(f'{O}/c07_op_ni', ['3Q25', '2Q26', '3Q26'], {'영업이익': eok([61871, 66470, 62627]),
                                                  '당기순이익': eok([50853, 56229, 30233])},
      unit='(억원)', size=C, colors=[j.INK, j.CORAL], dec=0)
# 6. 리쥬란 해외 품목허가 누적 국가 수 (IR 3Q26 8쪽 표를 시점별로 집계)
j.bar(f'{O}/c08_approvals', ['~2023', '2024', '2025', '1Q26', '2Q26', '3Q26'],
      {'누적 국가 수': [13, 23, 28, 48, 52, 53]}, unit='(개국)', size=C, highlight=['1Q26'], dec=0)
# 의료기기 수출 지역 비중 (중동·미주는 100%에서 아시아·유럽 비중을 뺀 값)
j.stack(f'{O}/c09_dev_region', ['3Q25', '4Q25', '1Q26', '2Q26', '3Q26'],
        {'아시아': [65, 62, 54, 55, 53], '유럽·오세아니아': [30, 32, 35, 39, 40], '중동·미주': [5, 6, 11, 6, 7]},
        unit='(%)', size=C, colors=[j.INK, j.CORAL, j.MIST], dec=0)
# 7. 화장품 국내·수출
j.stack(f'{O}/c10_cosmetics', Q, {'국내': eok(D_COS), '수출': eok(X_COS)},
        unit='(억원)', size=C, colors=[j.SLATE, j.CORAL], dec=0)
# 8. 연간 실적 (사업보고서)
j.bar(f'{O}/c11_annual', ['2023', '2024', '2025'], {'매출액': [2610, 3501, 5363], '영업이익': [923, 1261, 2144]},
      unit='(억원)', size=C, colors=[j.INK, j.CORAL], dec=0)
print('ok')
