"""
재고/가격 모니터링 핵심 로직 (순수 함수)

crawler·webdriver와 분리되어 pandas에만 의존합니다.
샘플 데이터만으로 단독 검증할 수 있어 단위 테스트의 대상이 됩니다.
"""


def find_stockout_risks(ss_data, on_data):
    """
    품절 위험 상품 탐지.

    공급사(on)에서 품절(state == 'sold')인 상품 코드와,
    내 스토어(ss) 상품을 매칭해 공급사 품절과 겹치는 내 스토어 상품 전체를 반환합니다.

    Args:
        ss_data: 내 스토어 상품 DataFrame (sellerManagementCode 필요)
        on_data: 공급사 상품 DataFrame (state, code 필요)

    Returns:
        DataFrame: 품절 위험 상품 (내 스토어 기준 행. 내 스토어 판매 상태는 필터하지 않음 — 이미 품절 처리한 상품도 포함)
    """
    on_sold = on_data[on_data['state'] == 'sold']['code'].tolist()
    return ss_data[ss_data['sellerManagementCode'].isin(on_sold)]


def find_price_diffs(ss_data, on_data):
    """
    가격 차이 상품 탐지.

    공급사 판매중(state == 'sell') 상품과 내 스토어 상품을 코드로 조인하고,
    판매가(salePrice)와 공급가(price)의 차이가 0이 아닌 상품을 반환.

    Args:
        ss_data: 내 스토어 상품 DataFrame (sellerManagementCode, salePrice 필요)
        on_data: 공급사 상품 DataFrame (state, code, price 필요)

    Returns:
        DataFrame: price_diff 컬럼이 추가된, 차이가 있는 상품. 매칭이 없으면 빈 DataFrame.
    """
    on_sell = on_data[on_data['state'] == 'sell']
    merged = ss_data.merge(on_sell, left_on='sellerManagementCode', right_on='code')
    if len(merged) == 0:
        return merged
    merged['price_diff'] = merged['salePrice'] - merged['price']
    return merged[merged['price_diff'] != 0]
