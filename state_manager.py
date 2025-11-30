import json
from typing import Set
import os

class StateManager:
    """Manages crawler state including visited URLs and last crawled position."""
    
    def __init__(self, state_dir: str = "./crawler_state"):
        self.state_dir = state_dir
        os.makedirs(state_dir, exist_ok=True)
        self.visited_urls: Set[str] = set()
        self.last_urls: list = []
        self.max_last_urls = 100
        self._load_state()

    def add_visited_url(self, url: str) -> None:
        """Record a URL as visited."""
        self.visited_urls.add(url)
        self.last_urls.append(url)
        if len(self.last_urls) > self.max_last_urls:
            self.last_urls.pop(0)

    def is_visited(self, url: str) -> bool:
        """Check if URL has been visited."""
        return url in self.visited_urls

    def save_state(self) -> None:
        """Persist state to disk."""
        state = {
            'visited_urls': list(self.visited_urls),
            'last_urls': self.last_urls
        }
        with open(os.path.join(self.state_dir, 'crawler_state.json'), 'w') as f:
            json.dump(state, f, indent=2)

    def _load_state(self) -> None:
        """Load state from disk if it exists."""
        state_file = os.path.join(self.state_dir, 'crawler_state.json')
        if os.path.exists(state_file):
            try:
                with open(state_file, 'r') as f:
                    state = json.load(f)
                    self.visited_urls = set(state.get('visited_urls', []))
                    self.last_urls = state.get('last_urls', [])
            except json.JSONDecodeError:
                pass

    def get_last_urls(self) -> list:
        """Get the last crawled URLs."""
        return self.last_urls.copy()
