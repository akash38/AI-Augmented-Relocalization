import requests
from bs4 import BeautifulSoup
import json
import csv
from collections import Counter
import time

def extract_with_bs4(url, max_links=100, max_images=50, max_buttons=30, max_headings=20):
    print("🔍 Starting Amazon Web Element Extraction...")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        print("📥 Downloading page content...")
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        print("✅ Page downloaded successfully")
    except requests.RequestException as e:
        print(f"❌ Request failed: {e}")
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
            'id': '',
            'title': '',
            'type': ''
        }
    
    # Extract links
    print("🔗 Extracting links...")
    links = soup.find_all('a')
    for idx, link in enumerate(links[:max_links]):
        classes = link.get('class', [])
        classes = ' '.join(classes) if classes else ''
        
        element_data = base_element()
        element_data.update({
            'element_id': f"link_{idx:03d}",
            'element_type': 'link',
            'tag_name': 'a',
            'text': (link.get_text(strip=True) or '')[:150],
            'href': link.get('href', '')[:100],
            'class': classes,
            'id': link.get('id', ''),
            'title': link.get('title', '')[:100]
        })
        elements_data.append(element_data)
    
    # Extract images
    print("🖼️ Extracting images...")
    images = soup.find_all('img')
    for idx, img in enumerate(images[:max_images]):
        classes = img.get('class', [])
        classes = ' '.join(classes) if classes else ''
        
        element_data = base_element()
        element_data.update({
            'element_id': f"image_{idx:03d}",
            'element_type': 'image',
            'tag_name': 'img',
            'src': img.get('src', '')[:100],
            'alt': img.get('alt', '')[:100],
            'class': classes,
            'id': img.get('id', ''),
            'title': img.get('title', '')[:100]
        })
        elements_data.append(element_data)
    
    # Extract buttons and inputs
    print("🔘 Extracting buttons and form elements...")
    buttons = soup.find_all(['button', 'input', 'select', 'textarea'])
    for idx, button in enumerate(buttons[:max_buttons]):
        classes = button.get('class', [])
        classes = ' '.join(classes) if classes else ''
        
        element_data = base_element()
        element_data.update({
            'element_id': f"button_{idx:03d}",
            'element_type': 'button',
            'tag_name': button.name,
            'text': (button.get_text(strip=True) or '')[:100],
            'class': classes,
            'id': button.get('id', ''),
            'type': button.get('type', ''),
            'title': button.get('title', '')[:100]
        })
        elements_data.append(element_data)
    
    # Extract headings
    print("📝 Extracting headings...")
    headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
    for idx, heading in enumerate(headings[:max_headings]):
        classes = heading.get('class', [])
        classes = ' '.join(classes) if classes else ''
        
        element_data = base_element()
        element_data.update({
            'element_id': f"heading_{idx:03d}",
            'element_type': 'heading',
            'tag_name': heading.name,
            'text': (heading.get_text(strip=True) or '')[:200],
            'class': classes,
            'id': heading.get('id', '')
        })
        elements_data.append(element_data)
    
    print(f"✅ Extraction completed: {len(elements_data)} elements found")
    return elements_data

def save_data(elements_data, filename_prefix='amazon_relocalization_dataset'):
    if not elements_data:
        print("❌ No data to save.")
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
            # Convert lists/other types to string for CSV
            if isinstance(v, (list, tuple, set)):
                v = ' '.join(map(str, v))
            else:
                v = '' if v is None else str(v)
            row[k] = v
        normalized.append(row)

    # Save as JSON
    json_filename = f'{filename_prefix}.json'
    with open(json_filename, 'w', encoding='utf-8') as f:
        json.dump(elements_data, f, indent=2, ensure_ascii=False)

    # Save as CSV
    csv_filename = f'{filename_prefix}.csv'
    with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(normalized)

    print(f"💾 Saved {len(elements_data)} elements to:")
    print(f"   📄 {json_filename}")
    print(f"   📊 {csv_filename}")
    
    return json_filename, csv_filename

def analyze_dataset(elements_data):
    """Analyze the extracted dataset for relocalization research"""
    if not elements_data:
        print("❌ No data to analyze")
        return
    
    print(f"\n📊 DATASET ANALYSIS FOR AI-RELOCALIZATION RESEARCH")
    print("=" * 60)
    
    # Basic statistics
    total_elements = len(elements_data)
    print(f"Total elements extracted: {total_elements}")
    
    # Element type distribution
    type_counts = Counter([elem['element_type'] for elem in elements_data])
    print("\n📈 Element Type Distribution:")
    for elem_type, count in type_counts.most_common():
        percentage = (count / total_elements) * 100
        print(f"  {elem_type:12}: {count:3d} elements ({percentage:5.1f}%)")
    
    # Tag distribution
    tag_counts = Counter([elem['tag_name'] for elem in elements_data])
    print(f"\n🏷️  Tag Distribution (Top 10):")
    for tag, count in tag_counts.most_common(10):
        print(f"  {tag:8}: {count:3d} elements")
    
    # Elements with IDs (important for relocalization)
    elements_with_ids = [e for e in elements_data if e['id']]
    elements_with_classes = [e for e in elements_data if e['class']]
    
    print(f"\n🎯 Relocalization Features:")
    print(f"  Elements with IDs:     {len(elements_with_ids):3d} ({len(elements_with_ids)/total_elements*100:5.1f}%)")
    print(f"  Elements with classes: {len(elements_with_classes):3d} ({len(elements_with_classes)/total_elements*100:5.1f}%)")
    
    # Text length analysis
    elements_with_text = [e for e in elements_data if e['text'].strip()]
    avg_text_length = sum(len(e['text']) for e in elements_with_text) / len(elements_with_text) if elements_with_text else 0
    
    print(f"\n📝 Text Content Analysis:")
    print(f"  Elements with text:    {len(elements_with_text):3d}")
    print(f"  Average text length:   {avg_text_length:.1f} characters")
    
    # Most common classes (for CSS-based relocalization)
    all_classes = []
    for elem in elements_data:
        if elem['class']:
            classes = elem['class'].split()
            all_classes.extend(classes)
    
    if all_classes:
        common_classes = Counter(all_classes).most_common(10)
        print(f"\n🎨 Most Common CSS Classes (for styling-based relocalization):")
        for class_name, count in common_classes:
            print(f"  .{class_name:20}: {count:2d} elements")
    
    # Links analysis
    links = [e for e in elements_data if e['element_type'] == 'link']
    internal_links = [l for l in links if l['href'] and ('amazon' in l['href'] or l['href'].startswith('/'))]
    external_links = [l for l in links if l['href'] and l not in internal_links]
    
    print(f"\n🔗 Link Analysis:")
    print(f"  Total links:          {len(links):3d}")
    print(f"  Internal links:       {len(internal_links):3d}")
    print(f"  External links:       {len(external_links):3d}")

def create_relocalization_test_cases(elements_data):
    """Create test cases for AI relocalization algorithms"""
    print(f"\n🧪 CREATING RELOCALIZATION TEST CASES")
    print("=" * 50)
    
    test_cases = []
    
    # Test case 1: Elements with IDs (easiest for relocalization)
    elements_with_ids = [e for e in elements_data if e['id']]
    if elements_with_ids:
        test_cases.append({
            'test_type': 'id_based',
            'elements': elements_with_ids[:10],  # First 10 elements with IDs
            'description': 'Relocalization using element IDs'
        })
        print(f"✅ Created {len(elements_with_ids)} ID-based test cases")
    
    # Test case 2: Elements with classes (CSS-based relocalization)
    elements_with_classes = [e for e in elements_data if e['class'] and not e['id']]
    if elements_with_classes:
        test_cases.append({
            'test_type': 'class_based', 
            'elements': elements_with_classes[:10],
            'description': 'Relocalization using CSS classes'
        })
        print(f"✅ Created {len(elements_with_classes)} class-based test cases")
    
    # Test case 3: Text-based relocalization
    elements_with_text = [e for e in elements_data if len(e['text'].strip()) > 10]  # Substantial text
    if elements_with_text:
        test_cases.append({
            'test_type': 'text_based',
            'elements': elements_with_text[:10],
            'description': 'Relocalization using text content'
        })
        print(f"✅ Created {len(elements_with_text)} text-based test cases")
    
    # Save test cases
    if test_cases:
        with open('relocalization_test_cases.json', 'w', encoding='utf-8') as f:
            json.dump(test_cases, f, indent=2, ensure_ascii=False)
        print(f"💾 Saved {len(test_cases)} test case categories to 'relocalization_test_cases.json'")
    
    return test_cases

if __name__ == "__main__":
    start_time = time.time()
    
    try:
        print("🎯 AMAZON WEB ELEMENT EXTRACTION FOR AI-RELOCALIZATION RESEARCH")
        print("=" * 70)
        
        # Extract data
        data = extract_with_bs4("https://web.archive.org/web/20130604193621/http://www.amazon.in/")
        
        if data:
            # Save data
            json_file, csv_file = save_data(data)
            
            # Analyze dataset
            analyze_dataset(data)
            
            # Create test cases for relocalization research
            test_cases = create_relocalization_test_cases(data)
            
            elapsed_time = time.time() - start_time
            print(f"\n🎉 EXTRACTION COMPLETED SUCCESSFULLY!")
            print(f"⏱️  Total time: {elapsed_time:.2f} seconds")
            print(f"📁 Output files: {json_file}, {csv_file}")
            print("\n🔬 This dataset is now ready for your AI-Augmented Relocalization research!")
            
        else:
            print("❌ No data was extracted. Please check the URL and try again.")
            
    except Exception as e:
        print(f"💥 Unexpected error: {e}")
        import traceback
        traceback.print_exc()