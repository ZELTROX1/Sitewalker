import sys
import json
import requests
from datetime import datetime
from web_crawler import WebCrawler
from xml_praser import SimpleXMLParser

def fetch_sitemap(sitemap_url: str) -> list:
    """Fetch and parse sitemap XML to extract URLs."""
    try:
        print(f"Fetching sitemap from: {sitemap_url}")
        response = requests.get(sitemap_url, timeout=10)
        response.raise_for_status()
        
        parser = SimpleXMLParser()
        # Pass bytes to parser to handle encoding declarations
        data = parser.parse(response.content)
        urls = data.get('urls', [])
        print(f"Extracted {len(urls)} URLs from sitemap")
        return urls
    except requests.RequestException as e:
        print(f"Error fetching sitemap: {e}")
        return []
    except Exception as e:
        print(f"Error parsing sitemap: {e}")
        return []

def save_results(results: list, filename: str = "crawl_results.json") -> None:
    """Save crawled results to a JSON file."""
    output = {
        'timestamp': datetime.now().isoformat(),
        'total_urls': len(results),
        'results': results
    }
    
    with open(filename, 'w') as f:
        json.dump(output, f, indent=2)
    
    print(f"\nResults saved to: {filename}")
    print(f"Total URLs crawled: {len(results)}")

def main():
    """Main entry point for the web crawler."""
    
    # Get sitemap URL from user or use default
    sitemap_url = input("Enter sitemap URL (or press Enter for default): ").strip()
    if not sitemap_url:
        sitemap_url = "https://www.python.org/sitemap.xml"
    
    # Fetch URLs from sitemap
    sitemap_urls = fetch_sitemap(sitemap_url)
    
    # Combine with additional seed URLs if needed
    seed_urls = sitemap_urls
    if not seed_urls:
        print("No URLs found in sitemap. Using fallback URLs.")
        seed_urls = [
            'https://python.org',
            'https://github.com'
        ]
    
    # Create crawler with 4 worker threads
    crawler = WebCrawler(num_threads=4)
    
    try:
        # Start crawling
        print(f"\nStarting crawler with {len(seed_urls)} seed URLs...")
        crawler.start(seed_urls=seed_urls)
        
        # Let it run for a while (adjust as needed)
        input("Press Enter to stop the crawler...\n")
        
    except KeyboardInterrupt:
        print("\nInterrupt received")
    finally:
        # Stop gracefully and save state
        crawler.stop()
        
        # Get results
        results = crawler.get_results()
        
        # Save results to file
        save_results(results, "crawl_results.json")
        
        # Print summary
        print(f"\n=== Crawling Summary ===")
        print(f"Total URLs processed: {len(results)}")
        print(f"Last crawled URLs (up to 10):")
        for url in crawler.get_last_urls()[-10:]:
            print(f"  - {url}")

if __name__ == "__main__":
    main()
