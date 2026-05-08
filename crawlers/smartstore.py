"""
Smartstore 크롤러

핵심 기능:
- Request Interception (Virtual Scrolling 대응)
- 로그인 자동화
- 상품 목록 크롤링
"""
import os
import json
import pandas as pd
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as ec
from selenium.common.exceptions import NoSuchElementException
from .base import Crawler


class SsCrawler(Crawler):
    def __init__(self):
        # Request Interceptor 설정
        super().__init__(self._interceptor)
        
        # URL 설정
        self.urls = {
            'main': 'https://sell.smartstore.naver.com/#/home/about',
            'login': 'https://sell.smartstore.naver.com/#/login',
            'prod_list': 'https://sell.smartstore.naver.com/#/products/origin-list',
        }
        
        # 셀렉터 설정
        self.selectors = {
            "stat_login": "div#seller_skip > a",
            "login_tab": "ul.seller-tap-simple > li:nth-child(2)",
            "input_id": "input#id",
            "input_pw": "input#pw",
            "button_login": "input[type='submit']",
            "view_search": "ui-view[name='search']",
            "view_list": "ui-view[name='list']",
            "search_menu": "ul.seller-status-list",
            "search_key": "a[data-nclicks-code^='stu.']",
            "search_cnt": "h3.panel-title > span",
        }
        
        # Request 설정
        self.request = {
            "search": {
                "method": "POST",
                "path": "/api/products/list/search",
                "content_type": "application/json;charset=UTF-8",
            }
        }

    def _interceptor(self, request):
        """
        Request Interception
        
        Virtual Scrolling 대응:
        - 스마트스토어는 DOM에 일부만 렌더링
        - JSON 응답에는 전체 데이터 포함
        - 페이지 사이즈를 조정하여 전체 데이터 수집
        """
        if request.method == self.request['search']['method']:
            if request.path == self.request['search']['path']:
                if 'application/json' in request.headers.get('Content-Type', ''):
                    body = request.body.decode('utf-8')
                    data = json.loads(body)
                    if 'size' in data.keys():
                        data['size'] = '300'  # 등록 상품 약 150개 기준
                        request.body = json.dumps(data).encode('utf-8')
                        del request.headers['Content-Length']
                        request.headers['Content-Length'] = str(len(request.body))

    def login_check(self):
        """로그인 상태 확인"""
        try:
            self.find_css(self.selectors["stat_login"])
            self.logger.info("Already logged in")
            return True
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
            # 간편 로그인 탭 클릭
            self.find_css(self.selectors["login_tab"]).click()
            
            # 계정 정보 입력
            self.find_css(self.selectors["input_id"]).send_keys(os.getenv('SS_ID'))
            self.find_css(self.selectors["input_pw"]).send_keys(os.getenv('SS_PW'))
            
            # 로그인 버튼 클릭
            self.find_css(self.selectors["button_login"]).click()
            
            self.logger.info("Login successful")
            return True
        except Exception as e:
            self.logger.error(f"Login failed: {e}")
            return False

    def search_prod_list(self, key='all'):
        """
        상품 목록 조회
        
        Args:
            key: 조회 메뉴 (all, standby, selling, out 등)
        
        Returns:
            DataFrame: 상품 정보 리스트
        """
        self.logger.info(f"Searching products: {key}")
        
        # 상품 목록 페이지 이동
        if not self.go_url(self.urls['prod_list'], "상품 목록"):
            return pd.DataFrame()
        
        # 검색 메뉴 클릭
        try:
            menu = self.find_css(self.selectors["search_menu"])
            keys = self.finds_css(self.selectors["search_key"], menu)
            
            for k in keys:
                if key in k.get_attribute('data-nclicks-code'):
                    k.click()
                    break
            
            # 검색 결과 대기
            self.wait.until(ec.presence_of_element_located(
                (By.CSS_SELECTOR, self.selectors["view_list"])
            ))
            
            # API 응답 파싱
            response = self.get_response_content(
                self.request['search']['method'],
                self.request['search']['path'],
                self.request['search']['content_type']
            )
            
            if response:
                return pd.DataFrame(response)
            else:
                return pd.DataFrame()
                
        except Exception as e:
            self.logger.error(f"Search failed: {e}")
            return pd.DataFrame()

    def get_response_content(self, method, path, content_type, key='content'):
        """
        API 응답 파싱
        
        Args:
            method: HTTP 메서드
            path: API 경로
            content_type: Content-Type
            key: 응답 데이터 키
        
        Returns:
            list: 응답 데이터
        """
        try:
            for request in reversed(self.driver.requests):
                if request.method == method and request.path == path:
                    if content_type in request.response.headers.get('Content-Type', ''):
                        response = json.loads(request.response.body.decode('utf-8'))
                        return response.get(key, [])
            return []
        except Exception as e:
            self.logger.error(f"Failed to parse response: {e}")
            return []
