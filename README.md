# SiteWalker

## 1. About

A Python based web crawler that fetches URLs from XML sitemaps and crawls websites concurrently using multiple threads. The crawler can save its state and resume from where it left off, preventing duplicate URL processing.

**Key Features:**
- Multi-threaded concurrent crawling
- XML sitemap parsing with namespace support
- State persistence and resume capability
- URL deduplication with visited tracking
- Content extraction and cleaning
- Thread-safe operations

## 2. Requirements

### System Requirements
- Python 3.12+
- Linux/macOS/Windows

### Installation
```bash
pip install -r requirements.txt
# or with uv
uv Sitewalker
```

## 3. Building

### Project Structure
```
OS_sem5_project/
├── xml_praser.py           # Sitemap XML parser
├── url_queue.py            # Thread-safe URL queue
├── web_scrapyer.py         # Web page scraper
├── state_manager.py        # State persistence
├── web_crawler.py          # Main crawler engine
├── main.py                 # Entry point
├── crawler_state/          # State directory (auto-created)
├── crawl_results.json      # Output results
├── pyproject.toml          # Project config
└── README.md               # This file
```

### Components

`xml_praser.py` - Parses XML sitemaps, extracts URLs with XPath 
`url_queue.py`- Thread-safe queue for URL management 
`web_scrapyer.py` - Fetches and parses HTML content 
`state_manager.py` - Persists visited URLs and history to disk 
`web_crawler.py` - Orchestrates multi-threaded crawling 
`main.py` - User interface and entry point 

## 4. Usage

### Run Crawler
```bash
python3 main.py
```




## 5. Concepts Used

### Operating System Concepts

#### **Multi-threading**
- **Purpose**: Process multiple URLs simultaneously
- **Implementation**: Python's `threading.Thread` with configurable worker count
- **Synchronization**: `threading.Lock()` for thread-safe access to shared results
- **Queue**: Thread-safe `queue.Queue` for URL distribution among workers

#### **Concurrency Control**
- **Lock Mechanism**: Prevents race conditions when updating results
- **Timeout Handling**: Workers wait for URLs with timeout to gracefully handle empty queue
- **Graceful Shutdown**: `running` flag signals threads to stop cleanly

#### **State Management**
- **File I/O**: Persist state to `crawler_state.json` for recovery
- **Process Resumption**: Load state on startup to continue from checkpoint
- **Resource Cleanup**: Properly join threads and close file handles

#### **Resource Management**
- **Memory Efficiency**: Stream content, limit size to 500 chars
- **Thread Pool**: Fixed number of threads (default 4) prevents resource exhaustion
- **Timeout**: 10-second timeout prevents hanging on slow/unreachable servers

### Multi-threading Architecture

```
Main Thread
    ↓
Web Crawler (orchestrator)
    ├─→ Worker Thread 1 → URL Queue → Scraper → Results
    ├─→ Worker Thread 2 → URL Queue → Scraper → Results
    ├─→ Worker Thread 3 → URL Queue → Scraper → Results
    └─→ Worker Thread 4 → URL Queue → Scraper → Results
         ↓
    Thread-safe Lock (results collection)
         ↓
    State Manager (persistence)
```

### Key Design Patterns

1. **Abstract Base Classes**: Extensible interfaces for parsers and scrapers
2. **Producer-Consumer**: Main thread produces URLs, workers consume
3. **State Pattern**: Save/load application state for resumability
4. **Thread Pool**: Fixed workers for predictable resource usage

### Performance Characteristics

Default Threads - 4
Page Timeout - 5 seconds
Content Size - customizable default 500
Queue Type - Thread-safe  FIFO

### Error Handling

- **Network Errors**: Caught as `RequestException`, logged with error details
- **XML Parsing**: Multiple fallback strategies for namespace handling
- **State Recovery**: Gracefully handles missing/corrupted state files
- **Thread Failures**: Individual thread errors don't crash the crawler

---

**Project Purpose**: Demonstrate OS concepts (threading, synchronization, state management) in a practical web crawling application for semester 5 coursework.