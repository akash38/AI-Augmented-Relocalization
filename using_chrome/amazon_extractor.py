# amazon_extractor.py
from selenium import webdriver
from selenium.webdriver.common.by import By
import pandas as pd
import json
import time

class AmazonDataExtractor:
    def __init__(self):
        self.driver = webdriver.Chrome()
        self.elements_data = []
        
    def extract_page_elements(self, url):
        self.driver.get(url)
        time.sleep(3)
        
        # Extract different types of elements
        element_types = {
            'navigation_links': '//*[contains(@class, "nav")]//a',
            'buttons': '//button | //input[@type="button" or @type="submit"]',
            'images': '//img',
            'headings': '//h1 | //h2 | //h3 | //h4 | //h5 | //h6'
        }
        
        for element_type, xpath in element_types.items():
            elements = self.driver.find_elements(By.XPATH, xpath)
            for idx, element in enumerate(elements):
                self._extract_element_data(element, element_type, idx)
                
    def _extract_element_data(self, element, element_type, index):
        try:
            element_data = {
                'element_id': f"{element_type}_{index}",
                'element_type': element_type,
                'tag_name': element.tag_name,
                'text': element.text.strip() if element.text else '',
                'is_displayed': element.is_displayed(),
                'attributes': self._get_element_attributes(element),
            }
            self.elements_data.append(element_data)
        except Exception as e:
            print(f"Error extracting element {element_type}_{index}: {str(e)}")
    
    def _get_element_attributes(self, element):
        attributes = {}
        common_attrs = ['id', 'class', 'name', 'type', 'href', 'src', 'alt', 'title']
        for attr in common_attrs:
            value = element.get_attribute(attr)
            if value:
                attributes[attr] = value
        return attributes
    
    def save_data(self, filename_prefix='amazon_elements'):
        # Save as JSON
        with open(f'{filename_prefix}.json', 'w', encoding='utf-8') as f:
            json.dump(self.elements_data, f, indent=2, ensure_ascii=False)
        
        # Save as CSV
        if self.elements_data:
            df = pd.DataFrame(self.elements_data)
            df.to_csv(f'{filename_prefix}.csv', index=False, encoding='utf-8')
    
    def close(self):
        self.driver.quit()

# Usage
if __name__ == "__main__":
    extractor = AmazonDataExtractor()
    extractor.extract_page_elements("https://web.archive.org/web/20130604193621/http://www.amazon.in/")
    extractor.save_data()
    extractor.close()
    print("Data extraction completed successfully!")