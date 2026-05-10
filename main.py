"""
E-market Crawler - Mock Data Mode 진입점

CSV 로드·콘솔 출력 등 I/O를 담당하고, 핵심 판정 로직은 inventory 모듈에 위임합니다.
"""
import argparse
import pandas as pd
from dotenv import load_dotenv
from inventory import find_stockout_risks, find_price_diffs


def sync_inventory(ss_data, on_data):
    """재고 모니터링 결과를 출력하고 품절 위험 상품을 반환."""
    print("\n=== 재고 모니터링 시작 ===\n")

    ss_codes = set(ss_data['sellerManagementCode'])
    print(f"스마트스토어 등록 상품: {len(ss_codes)}개")

    on_sold = on_data[on_data['state'] == 'sold']['code'].tolist()
    print(f"공급사 품절 상품: {len(on_sold)}개")

    # 핵심 로직은 inventory 모듈 (공급사 품절과 매칭되는 내 스토어 상품)
    risk_products = find_stockout_risks(ss_data, on_data)

    print(f"\n⚠️  품절 위험 상품: {len(risk_products)}개\n")

    if len(risk_products) > 0:
        print("품절 위험 상품 목록:")
        print(risk_products[['productName', 'sellerManagementCode', 'productStatusType', 'stockQuantity']])
        print("\n👉 조치 필요: 해당 상품의 재고를 확인하고 품절 처리하세요.")
    else:
        print("✅ 품절 위험 상품 없음")

    print("\n=== 재고 모니터링 완료 ===\n")
    return risk_products


def price_check(ss_data, on_data):
    """가격 차이를 출력하고 차이 있는 상품을 반환."""
    print("\n=== 가격 차이 확인 시작 ===\n")

    # 핵심 로직은 inventory 모듈 (공급사 판매중 상품과 조인 후 가격 차이 추출)
    price_diff_products = find_price_diffs(ss_data, on_data)

    print(f"가격 차이 있는 상품: {len(price_diff_products)}개\n")

    if len(price_diff_products) > 0:
        print("가격 차이 상품 목록:")
        print(price_diff_products[['productName', 'salePrice', 'price', 'price_diff']])
        print("\n👉 조치 필요: 가격 차이를 확인하고 조정하세요.")
    else:
        print("✅ 가격 차이 없음")

    print("\n=== 가격 차이 확인 완료 ===\n")
    return price_diff_products


def main():
    parser = argparse.ArgumentParser(description='E-market Crawler')
    parser.add_argument('--mock', action='store_true', help='Use sample data (Mock Data Mode)')
    args = parser.parse_args()

    # 실제 크롤링 모드용 자격증명 로드 (.env). Mock 모드에서는 사용하지 않음.
    load_dotenv()

    if args.mock:
        print("\n" + "="*50)
        print("Mock Data Mode: 샘플 데이터 사용")
        print("="*50 + "\n")

        ss_data = pd.read_csv('sample_data/ss_prod_info_sample.csv')
        on_data = pd.read_csv('sample_data/on_prod_info_sample.csv')

        sync_inventory(ss_data, on_data)
        price_check(ss_data, on_data)

    else:
        print("\n" + "="*50)
        print("실제 크롤링 모드")
        print("="*50 + "\n")
        print("⚠️  작성 후 시간이 지나 공급사·스마트스토어 화면 구조가 바뀌어 현재 동작하지 않습니다.")
        print("👉 Mock Data Mode로 로직을 검증하세요: python main.py --mock")
        # 당시 실행 흐름 (실운영 배선 — 화면 구조 변경으로 현재는 미동작):
        #   from crawlers import SsCrawler, OnCrawler
        #   ss_data = SsCrawler().craw_prod_info_list()      # 셀러 채널: Request Interception
        #   on_data = OnCrawler().craw_my_prod_info_list()   # 공급사: DOM 파싱 (sell. sold는 동일 파서 재사용)
        #   sync_inventory(ss_data, on_data)                 # 품절 위험 판정
        #   price_check(ss_data, on_data)                    # 가격 차이 판정
        return


if __name__ == '__main__':
    main()
