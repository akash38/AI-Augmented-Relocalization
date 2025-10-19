from selenium import webdriver
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import json
import time
import csv

class SimpleAmazonExtractor:
    def __init__(self):
        # Setup Chrome driver automatically
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service)
        self.elements_data = []
        
    def extract_page_elements(self, url):
        print("Loading Amazon page...")
        self.driver.get(url)
        time.sleep(5)  # Wait for page to load completely
        
        # Simple element extraction
        elements_to_extract = [
            ('links', 'a'),
            ('buttons', 'button'),
            ('images', 'img'),
            ('inputs', 'input'),
            ('headings', 'h1, h2, h3, h4, h5, h6')
        ]
        
        for element_type, selector in elements_to_extract:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                print(f"Found {len(elements)} {element_type}")
                
                for idx, element in enumerate(elements[:50]):  # Limit to first 50 of each type
                    self._extract_element_data(element, element_type, idx)
                    
            except Exception as e:
                print(f"Error extracting {element_type}: {e}")
                
    def _extract_element_data(self, element, element_type, index):
        try:
            # Get basic element info
            text = element.text.strip() if element.text else ''
            if len(text) > 100:  # Limit text length
                text = text[:100] + "..."
                
            element_data = {
                'element_id': f"{element_type}_{index}",
                'element_type': element_type,
                'tag_name': element.tag_name,
                'text': text,
                'attributes': self._get_element_attributes(element),
            }
            self.elements_data.append(element_data)
            
        except Exception as e:
            print(f"Error with element {element_type}_{index}: {e}")
    
    def _get_element_attributes(self, element):
        attributes = {}
        common_attrs = ['id', 'class', 'name', 'type', 'href', 'src', 'alt', 'title']
        for attr in common_attrs:
            try:
                value = element.get_attribute(attr)
                if value and value.strip():
                    # Limit attribute value length
                    if len(value) > 50:
                        value = value[:50] + "..."
                    attributes[attr] = value
            except:
                pass
        return attributes
    
    def save_data(self, filename_prefix='amazon_data'):
        # Save as JSON
        with open(f'{filename_prefix}.json', 'w', encoding='utf-8') as f:
            json.dump(self.elements_data, f, indent=2, ensure_ascii=False)
        
        # Save as CSV
        if self.elements_data:
            with open(f'{filename_prefix}.csv', 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=self.elements_data[0].keys())
                writer.writeheader()
                writer.writerows(self.elements_data)
        
        print(f"Saved {len(self.elements_data)} elements to {filename_prefix}.json and {filename_prefix}.csv")
    
    def close(self):
        self.driver.quit()

# Simple test function
def test_extraction():
    extractor = SimpleAmazonExtractor()
    try:
        extractor.extract_page_elements("https://web.archive.org/web/20130604193621/http://www.amazon.in/")
        extractor.save_data()
        print("Extraction completed successfully!")
    except Exception as e:
        print(f"Extraction failed: {e}")
    finally:
        extractor.close()

if __name__ == "__main__":
    test_extraction()