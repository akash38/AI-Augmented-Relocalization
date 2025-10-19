# ...existing code...
import requests
from bs4 import BeautifulSoup
import json
import csv
# ...existing code...
def extract_with_bs4(url, max_links=100, max_images=50):
    print("Downloading page...")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Request failed: {e}")
        return []
    
    soup = BeautifulSoup(response.content, 'html.parser')
    
    elements_data = []
    
    def base_element():
        return {
            'element_id': '',
            'element_type': '',
            'tag_name': '',
            'text': '',
            'href': '',
            'src': '',
            'alt': '',
            'class': '',
            'id': ''
        }
    
    # Extract all links
    links = soup.find_all('a')
    for idx, link in enumerate(links[:max_links]):  # First N links
        classes = link.get('class')
        classes = ' '.join(classes) if classes else ''
        element_data = base_element()
        element_data.update({
            'element_id': f"link_{idx}",
            'element_type': 'link',
            'tag_name': 'a',
            'text': (link.get_text(strip=True) or '')[:200],  # Limit text length
            'href': link.get('href') or '',
            'class': classes,
            'id': link.get('id') or ''
        })
        elements_data.append(element_data)
    
    # Extract images
    images = soup.find_all('img')
    for idx, img in enumerate(images[:max_images]):  # First N images
        classes = img.get('class')
        classes = ' '.join(classes) if classes else ''
        element_data = base_element()
        element_data.update({
            'element_id': f"image_{idx}",
            'element_type': 'image',
            'tag_name': 'img',
            'src': img.get('src') or '',
            'alt': img.get('alt') or '',
            'class': classes,
            'id': img.get('id') or ''
        })
        elements_data.append(element_data)
    
    return elements_data
# ...existing code...
def save_data(elements_data, filename_prefix='amazon_bs4_data_1'):
    if not elements_data:
        print("No data to save.")
        return

    # Normalize keys across all elements
    all_keys = set()
    for d in elements_data:
        all_keys.update(d.keys())
    fieldnames = sorted(all_keys)

    # Ensure every dict has every key and convert non-string values
    normalized = []
    for d in elements_data:
        row = {}
        for k in fieldnames:
            v = d.get(k, '')
            # convert lists/other types to string for CSV
            if isinstance(v, (list, tuple, set)):
                v = ' '.join(map(str, v))
            else:
                v = '' if v is None else str(v)
            row[k] = v
        normalized.append(row)

    # Save as JSON
    with open(f'{filename_prefix}.json', 'w', encoding='utf-8') as f:
        json.dump(elements_data, f, indent=2, ensure_ascii=False)

    # Save as CSV
    with open(f'{filename_prefix}.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(normalized)

    print(f"Saved {len(elements_data)} elements to {filename_prefix}.json and {filename_prefix}.csv")
# ...existing code...
if __name__ == "__main__":
    try:
        data = extract_with_bs4("https://web.archive.org/web/20130604193621/http://www.amazon.in/")
        save_data(data)
        print("Extraction completed successfully!")
    except Exception as e:
        print(f"Unexpected error: {e}")