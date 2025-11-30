from queue import Queue
from abc import ABC, abstractmethod
import json

class URLQueue(ABC):
    @abstractmethod
    def add_url(self, url: str) -> None:
        """Add a URL to the queue."""
        pass

    @abstractmethod
    def get_url(self, block: bool = True, timeout: int = None) -> str:
        """Retrieve and remove a URL from the queue."""
        pass

    @abstractmethod
    def is_empty(self) -> bool:
        """Check if the queue is empty."""
        pass

    @abstractmethod
    def save_state(self, filepath: str) -> None:
        """Save queue state to a file."""
        pass

    @abstractmethod
    def load_state(self, filepath: str) -> None:
        """Load queue state from a file."""
        pass

class InMemoryURLQueue(URLQueue):
    def __init__(self):
        self.queue = Queue()

    def add_url(self, url: str) -> None:
        self.queue.put(url)

    def get_url(self, block: bool = True, timeout: int = None) -> str:
        return self.queue.get(block=block, timeout=timeout)
    
    def check_first_url(self) -> str:
        if self.is_empty():
            return None
        first_url = self.queue.get()
        self.queue.put(first_url)
        return first_url

    def is_empty(self) -> bool:
        return self.queue.empty()

    def save_state(self, filepath: str) -> None:
        """Save all URLs in queue to a JSON file."""
        urls = []
        temp_queue = Queue()
        while not self.queue.empty():
            url = self.queue.get()
            urls.append(url)
            temp_queue.put(url)
        self.queue = temp_queue
        with open(filepath, 'w') as f:
            json.dump(urls, f)

    def load_state(self, filepath: str) -> None:
        """Load URLs from a JSON file into the queue."""
        try:
            with open(filepath, 'r') as f:
                urls = json.load(f)
                for url in urls:
                    self.queue.put(url)
        except FileNotFoundError:
            pass

