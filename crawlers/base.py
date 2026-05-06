"""
Base Crawler 클래스

공통 기능:
- WebDriver 초기화
- Alert 처리
- 셀렉터 검색
- CSV 저장
"""
import logging
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait
from seleniumwire import webdriver


class Crawler:
    def __init__(self, interceptor=None):
        # 로깅 설정
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('[%(levelname)s] %(name)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

        # WebDriver 초기화
        self.driver = webdriver.Chrome()
        if interceptor:
            self.driver.request_interceptor = interceptor
        self.wait = WebDriverWait(self.driver, 30)

    def wait_alert(self, timeout=0.5):
        """Alert 감지 및 자동 수락"""
        try:
            alert = WebDriverWait(self.driver, timeout).until(ec.alert_is_present())
            self.logger.warning(f"Alert detected: {alert.text}")
            alert.accept()
            return True
        except TimeoutException:
            return False

    def go_url(self, url, text):
        """URL 이동"""
        self.logger.info(f"Navigating to {text}: {url}")
        try:
            self.driver.get(url)
            self.wait_alert()
            return True
        except Exception as e:
            self.logger.error(f"Failed to navigate to {text}: {e}")
            return False

    def text_to_num(self, text):
        """텍스트를 숫자로 변환 (예: '1,000원' -> 1000). 숫자가 없으면 0."""
        digits = ''.join(filter(str.isdigit, text))
        return int(digits) if digits else 0

    def get_text(self, element):
        """요소의 텍스트 추출"""
        return element.text

    def get_src(self, element):
        """이미지 src 추출"""
        return element.get_attribute('src')

    def get_href(self, element):
        """링크 href 추출"""
        return element.get_attribute('href')

    def find_css(self, selector, driver=None):
        """CSS 셀렉터로 단일 요소 검색"""
        if driver is None:
            driver = self.driver
        return driver.find_element(By.CSS_SELECTOR, selector)

    def finds_css(self, selector, driver=None):
        """CSS 셀렉터로 복수 요소 검색"""
        if driver is None:
            driver = self.driver
        return driver.find_elements(By.CSS_SELECTOR, selector)

    def save_df_to_csv(self, data, path):
        """DataFrame을 CSV로 저장"""
        if len(data):
            try:
                data.to_csv(path, index=False, encoding='utf-8-sig')
                self.logger.info(f"[성공] save_df_to_csv({path})")
            except Exception as ex:
                self.logger.error(f'[에러] save_df_to_csv({path}): {ex}')
        else:
            self.logger.warning(f'[중지] save_df_to_csv({path}): 데이터 없음')
