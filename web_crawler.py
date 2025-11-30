import threading
import time
from queue import Empty
from typing import List
from xml_praser import SimpleXMLParser
from url_queue import InMemoryURLQueue
from web_scrapyer import SimpleWebScraper
from state_manager import StateManager

class WebCrawler:
    """Multi-threaded web crawler with resume capability."""
    
    def __init__(self, num_threads: int = 4, seed_xml: str = None):
        self.num_threads = num_threads
        self.url_queue = InMemoryURLQueue()
        self.scraper = SimpleWebScraper()
        self.state_manager = StateManager()
        self.threads: List[threading.Thread] = []
        self.running = False
        self.lock = threading.Lock()
        self.results = []
        
        # Load initial URLs from XML if provided
        if seed_xml:
            self._load_urls_from_xml(seed_xml)

    def _load_urls_from_xml(self, xml_string: str) -> None:
        """Parse XML and add URLs to queue."""
        parser = SimpleXMLParser()
        try:
            data = parser.parse(xml_string)
            for url in data.get('urls', []):
                if not self.state_manager.is_visited(url):
                    self.url_queue.add_url(url)
        except Exception as e:
            print(f"Error loading URLs from XML: {e}")

    def _worker(self) -> None:
        """Worker thread function that processes URLs."""
        while self.running:
            try:
                url = self.url_queue.get_url(block=True, timeout=1)
            except Empty:
                continue

            # Skip if already visited
            if self.state_manager.is_visited(url):
                continue

            try:
                print(f"[{threading.current_thread().name}] Scraping: {url}")
                result = self.scraper.scrape(url)
                
                with self.lock:
                    self.results.append(result)
                    self.state_manager.add_visited_url(url)
                    
                print(f"[{threading.current_thread().name}] Completed: {url}")
            except Exception as e:
                print(f"[{threading.current_thread().name}] Error scraping {url}: {e}")

    def start(self, seed_urls: List[str] = None) -> None:
        """Start the crawler with optional seed URLs."""
        if seed_urls:
            for url in seed_urls:
                if not self.state_manager.is_visited(url):
                    self.url_queue.add_url(url)

        self.running = True
        
        # Create and start worker threads
        for i in range(self.num_threads):
            thread = threading.Thread(
                target=self._worker,
                name=f"CrawlerWorker-{i+1}",
                daemon=False
            )
            self.threads.append(thread)
            thread.start()
        
        print(f"Started crawler with {self.num_threads} threads")

    def stop(self) -> None:
        """Stop the crawler and save state."""
        print("Stopping crawler...")
        self.running = False
        
        # Wait for all threads to finish
        for thread in self.threads:
            thread.join(timeout=5)
        
        # Save state for resume
        self.state_manager.save_state()
        self.url_queue.save_state('./crawler_state/queue_state.json')
        print(f"Crawler stopped. Processed {len(self.results)} URLs")

    def resume(self) -> None:
        """Resume crawling from saved state."""
        print("Resuming crawler from saved state...")
        self.url_queue.load_state('./crawler_state/queue_state.json')
        self.start()

    def get_results(self) -> List[dict]:
        """Get all scraped results."""
        return self.results.copy()

    def get_last_urls(self) -> List[str]:
        """Get the last crawled URLs."""
        return self.state_manager.get_last_urls()
