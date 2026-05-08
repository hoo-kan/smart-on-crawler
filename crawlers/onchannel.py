"""
온채널 크롤러

핵심 기능:
- DOM 파싱
- 로그인 자동화
- 상품 정보 추출
"""
import os
import pandas as pd
from selenium.common.exceptions import NoSuchElementException
from .base import Crawler


class OnCrawler(Crawler):
    def __init__(self):
        super().__init__()

        # URL 설정
        self.urls = {
            'main': 'https://www.onch3.co.kr/',
            'login': 'https://www.onch3.co.kr/login_pg.html',
            'prod_list': {
                # 페이지 번호를 뒤에 붙여 순회한다 (page=1, 2, ...)
                'sell': 'https://www.onch3.co.kr/admin_mem_prd_list.html?pch=&npage=&ost=&page=',
            },
            'prod_detail': 'https://www.onch3.co.kr/onch_view.html?num=',
        }

        # 셀렉터 설정
        self.selectors = {
            "input_id": "input#login",
            "input_pw": "input#password",
            "button_login": "button[type=submit]",
            "stat_login": "ul.top_menu > li:nth-child(2) > a",  # '로그아웃' 텍스트로 로그인 상태 판별
            "prod_list": "table.sa_mem_prd_li",  # 상품 리스트 컨테이너 (내부에 상품별 table)
            "prod_detail": "div.con_box_2",
        }

    def login_check(self):
        """로그인 상태 확인 — 메인 상단 메뉴가 '로그아웃'이면 로그인 상태"""
        if not self.go_url(self.urls['main'], "메인"):
            return False
        try:
            stat = self.find_css(self.selectors["stat_login"])
            if self.get_text(stat) == '로그아웃':
                self.logger.info("Already logged in")
                return True
            self.logger.info("Not logged in")
            return False
        except NoSuchElementException:
            self.logger.info("Not logged in")
            return False

    def login(self):
        """로그인 수행"""
        self.logger.info("Attempting login...")

        # 로그인 페이지 이동
        if not self.go_url(self.urls['login'], "로그인 페이지"):
            return False

        # ID/PW 입력
        try:
            self.find_css(self.selectors["input_id"]).send_keys(os.getenv('ON_ID'))
            self.find_css(self.selectors["input_pw"]).send_keys(os.getenv('ON_PW'))

            # 로그인 버튼 클릭
            self.find_css(self.selectors["button_login"]).click()

            self.logger.info("Login successful")
            return True
        except Exception as e:
            self.logger.error(f"Login failed: {e}")
            return False

    def get_prod_info(self, table, state):
        """
        상품 정보 추출

        Args:
            table: 상품 테이블 WebElement
            state: 상품 상태 ('sell' or 'sold')

        Returns:
            dict: 상품 정보
        """
        try:
            rows = self.finds_css('td', table)
            prod = dict()
            prod['state'] = state
            prod['num'] = self.get_href(self.find_css('a', rows[0])).split('=')[1]
            prod['link'] = f"{self.urls['prod_detail']}{prod['num']}"
            prod['image'] = self.get_src(self.find_css('img', rows[0]))
            prod['name'] = self.get_text(rows[1])
            prod['code'] = self.get_text(rows[2])

            if prod['state'] == 'sell':
                prod['price'] = self.text_to_num(self.get_text(rows[3]).split(':')[1])
                prod['unit'] = self.get_text(rows[4]).split(':')[1].strip()
                prod['scope'] = self.get_text(rows[5]).split(':')[1].strip()
                prod['status'] = self.get_text(rows[6]).split(':')[1].strip()

            return prod
        except Exception as e:
            self.logger.error(f"Failed to extract product info: {e}")
            return None

    def craw_my_prod_info_list(self):
        """
        내 상품 목록(판매중) 크롤링 — 페이지 순회

        품절(state='sold') 목록은 동일 파서(get_prod_info)를 'sold' 상태로
        재사용하는 구조다 — 이 공개본에는 sell 수집 경로만 발췌했고,
        sold 데이터는 샘플 CSV로 제공한다. 재고 판정은 두 상태를 매칭한다
        (inventory.find_stockout_risks).

        Returns:
            DataFrame: 상품 정보 리스트
        """
        self.logger.info("Crawling my product list...")

        # 로그인 확인
        if not self.login_check():
            if not self.login():
                return pd.DataFrame()

        # 상품 정보 추출 — 빈 페이지가 나올 때까지 순회
        products = []
        page_num = 0
        while True:
            page_num += 1
            gen_url = f"{self.urls['prod_list']['sell']}{page_num}"
            if not self.go_url(gen_url, f"상품 목록({page_num}페이지)"):
                break

            try:
                container = self.find_css(self.selectors["prod_list"])
                tables = self.finds_css('table', container)
            except NoSuchElementException:
                break
            if not tables:
                break

            for table in tables:
                prod = self.get_prod_info(table, 'sell')
                if prod:
                    products.append(prod)
            self.logger.info(f"Page {page_num}: {len(tables)} products")

        self.logger.info(f"Found {len(products)} products")
        return pd.DataFrame(products)
