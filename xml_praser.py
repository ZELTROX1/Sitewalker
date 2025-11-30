from lxml import etree
from abc import ABC, abstractmethod
from typing import List, Dict, Union

class XMLParser(ABC):
    @abstractmethod
    def parse(self, xml_input: Union[str, bytes]) -> dict:
        """Parse the given XML and return the data as a dictionary."""
        pass

class SimpleXMLParser(XMLParser):
    def parse(self, xml_input: Union[str, bytes]) -> Dict[str, List[str]]:
        """
        Parse the XML and return a dict containing the list of URLs under the key 'urls'.
        Handles both string and bytes input and XML namespaces.
        """
        try:
            # Convert string to bytes if needed (required for encoding declarations)
            if isinstance(xml_input, str):
                xml_input = xml_input.encode('utf-8')
            
            root = etree.fromstring(xml_input)
        except (etree.XMLSyntaxError, TypeError) as e:
            raise ValueError(f"Invalid XML input: {e}") from e

        urls = self.parse_urls(root)
        return {"urls": urls}

    def parse_urls(self, root) -> List[str]:
        """
        Return a list of URL strings extracted from <loc> elements using XPath "//loc/text()".
        Handles XML with and without namespaces.
        Strips whitespace and filters out empty strings.
        """
        # Try without namespace first
        urls = root.xpath("//loc/text()")
        
        # If no URLs found, try with common sitemap namespace
        if not urls:
            nsmap = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
            urls = root.xpath("//ns:loc/text()", namespaces=nsmap)
        
        # If still no URLs, try extracting all text from any 'loc' element
        if not urls:
            loc_elements = root.xpath("//loc")
            urls = [elem.text for elem in loc_elements if elem.text]
        
        # Strip whitespace and filter out empty strings
        urls = [url.strip() for url in urls if url and url.strip()]
        
        return urls