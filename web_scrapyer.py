import requests
from abc import ABC, abstractmethod
from bs4 import BeautifulSoup
from readability import Document

class WebScraper(ABC):
    @abstractmethod
    def scrape(self, url: str) -> dict:
        """Scrape the given URL and return the data as a dictionary."""
        pass

class SimpleWebScraper(WebScraper):
    def __init__(self, timeout: int = 10):
        self.timeout = timeout

    def scrape(self, url: str) -> dict:
        try:
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
            doc = Document(response.text)
            cleaned_html = doc.summary()
            soup = BeautifulSoup(cleaned_html, 'html.parser')

            title = soup.title.string if soup.title else "No title"
            data = {
                'url': url,
                'title': title,
                'status_code': response.status_code,
                'content': soup.get_text()[:500]
            }
            return data
        except requests.RequestException as e:
            return {
                'url': url,
                'error': str(e),
                'status_code': None
            }