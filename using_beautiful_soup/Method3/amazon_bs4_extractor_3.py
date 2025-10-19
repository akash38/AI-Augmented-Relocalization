import pandas as pd
import json
import ast
from collections import Counter

# Load all datasets
df_selenium = pd.read_csv('C:/Akash/Capstone_Project/AI-Augmented-Relocalization/amazon_elements.csv')
df_webdriver = pd.read_csv('C:/Akash/Capstone_Project/AI-Augmented-Relocalization/amazon_data.csv')
df_bs4 = pd.read_csv('C:/Akash/Capstone_Project/AI-Augmented-Relocalization/Beautiful_Soup/Method3/amazon_relocalization_dataset.csv')  # Your most comprehensive BS4 dataset

def create_hybrid_dataset():
    """Create the ultimate dataset for AI relocalization research"""
    
    # Start with the most comprehensive dataset (Selenium)
    hybrid_data = []
    
    # Process Selenium data (has visibility info)
    for _, row in df_selenium.iterrows():
        try:
            # Parse attributes from string to dict
            attrs = ast.literal_eval(row['attributes']) if pd.notna(row['attributes']) else {}
            
            element = {
                'element_id': row['element_id'],
                'element_type': row['element_type'],
                'tag_name': row['tag_name'],
                'text': row['text'] if pd.notna(row['text']) else '',
                'is_displayed': row['is_displayed'],
                'is_enabled': True,  # Default for Selenium elements
                'has_id': 'id' in attrs and bool(attrs['id']),
                'has_class': 'class' in attrs and bool(attrs['class']),
                'id_value': attrs.get('id', ''),
                'class_value': attrs.get('class', ''),
                'href': attrs.get('href', ''),
                'src': attrs.get('src', ''),
                'alt': attrs.get('alt', ''),
                'title': attrs.get('title', ''),
                'extraction_method': 'selenium',
                'relocalization_priority': calculate_priority(row, attrs)
            }
            hybrid_data.append(element)
        except Exception as e:
            print(f"Error processing Selenium element {row['element_id']}: {e}")
    
    # Add unique elements from webdriver dataset
    webdriver_ids = set(df_webdriver['element_id'])
    for _, row in df_webdriver.iterrows():
        if row['element_id'] not in [e['element_id'] for e in hybrid_data]:
            try:
                attrs = ast.literal_eval(row['attributes']) if pd.notna(row['attributes']) else {}
                
                element = {
                    'element_id': row['element_id'],
                    'element_type': row['element_type'],
                    'tag_name': row['tag_name'],
                    'text': row['text'] if pd.notna(row['text']) else '',
                    'is_displayed': True,  # Default for webdriver
                    'is_enabled': True,
                    'has_id': 'id' in attrs and bool(attrs['id']),
                    'has_class': 'class' in attrs and bool(attrs['class']),
                    'id_value': attrs.get('id', ''),
                    'class_value': attrs.get('class', ''),
                    'href': attrs.get('href', ''),
                    'src': attrs.get('src', ''),
                    'alt': attrs.get('alt', ''),
                    'title': attrs.get('title', ''),
                    'extraction_method': 'webdriver',
                    'relocalization_priority': calculate_priority(row, attrs)
                }
                hybrid_data.append(element)
            except Exception as e:
                print(f"Error processing WebDriver element {row['element_id']}: {e}")
    
    return hybrid_data

def calculate_priority(row, attributes):
    """Calculate relocalization priority score (0-10)"""
    score = 0
    
    # Higher priority for interactive elements
    if row['element_type'] in ['buttons', 'inputs', 'navigation_links']:
        score += 3
    elif row['element_type'] in ['links', 'images']:
        score += 2
    else:
        score += 1
    
    # Priority based on attributes
    if attributes.get('id'):
        score += 3  # IDs are most reliable for relocalization
    if attributes.get('class'):
        score += 2  # Classes are good for relocalization
    if row.get('is_displayed', True):
        score += 1  # Visible elements are more important
    if attributes.get('text', '').strip():
        score += 1  # Elements with text are easier to relocate
    
    return min(score, 10)  # Cap at 10

def analyze_hybrid_dataset(hybrid_data):
    """Comprehensive analysis for relocalization research"""
    df = pd.DataFrame(hybrid_data)
    
    print("🎯 AI-RELOCALIZATION DATASET ANALYSIS")
    print("=" * 50)
    
    # Basic stats
    print(f"📊 Total Elements: {len(df)}")
    print(f"🔧 Extraction Methods: {df['extraction_method'].value_counts().to_dict()}")
    
    # Element type analysis
    print(f"\n🏷️ Element Types:")
    type_stats = df['element_type'].value_counts()
    for elem_type, count in type_stats.items():
        percentage = (count / len(df)) * 100
        print(f"  {elem_type:20}: {count:3d} ({percentage:5.1f}%)")
    
    # Relocalization features
    print(f"\n🎯 Relocalization Features:")
    print(f"  Elements with IDs:     {df['has_id'].sum():3d} ({(df['has_id'].sum()/len(df))*100:5.1f}%)")
    print(f"  Elements with classes: {df['has_class'].sum():3d} ({(df['has_class'].sum()/len(df))*100:5.1f}%)")
    print(f"  Visible elements:      {df['is_displayed'].sum():3d} ({(df['is_displayed'].sum()/len(df))*100:5.1f}%)")
    
    # Priority distribution
    print(f"\n📈 Relocalization Priority Scores:")
    priority_stats = df['relocalization_priority'].value_counts().sort_index()
    for priority, count in priority_stats.items():
        print(f"  Priority {priority}: {count:3d} elements")
    
    # Most common IDs and classes
    common_ids = df[df['id_value'] != '']['id_value'].value_counts().head(10)
    common_classes = df[df['class_value'] != '']['class_value'].value_counts().head(10)
    
    print(f"\n🆔 Most Common IDs (for ID-based relocalization):")
    for id_val, count in common_ids.items():
        print(f"  #{id_val:25}: {count:2d} elements")
    
    print(f"\n🎨 Most Common Classes (for CSS-based relocalization):")
    for class_val, count in common_classes.items():
        print(f"  .{class_val:23}: {count:2d} elements")

def save_final_dataset(hybrid_data):
    """Save the optimized dataset"""
    df = pd.DataFrame(hybrid_data)
    
    # Save as CSV
    df.to_csv('amazon_relocalization_final.csv', index=False)
    
    # Save as JSON with better structure
    final_data = {
        'metadata': {
            'total_elements': len(df),
            'extraction_methods': df['extraction_method'].value_counts().to_dict(),
            'element_types': df['element_type'].value_counts().to_dict(),
            'relocalization_features': {
                'elements_with_ids': int(df['has_id'].sum()),
                'elements_with_classes': int(df['has_class'].sum()),
                'visible_elements': int(df['is_displayed'].sum())
            }
        },
        'elements': hybrid_data
    }
    
    with open('amazon_relocalization_final.json', 'w', encoding='utf-8') as f:
        json.dump(final_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Saved final dataset:")
    print(f"   📄 amazon_relocalization_final.csv")
    print(f"   📊 amazon_relocalization_final.json")

# Create and analyze the hybrid dataset
print("🔄 Creating hybrid dataset...")
hybrid_data = create_hybrid_dataset()

print("\n📊 Analyzing dataset for relocalization research...")
analyze_hybrid_dataset(hybrid_data)

print("\n💾 Saving final optimized dataset...")
save_final_dataset(hybrid_data)

print(f"\n🎉 HYBRID DATASET CREATION COMPLETED!")
print("🔬 This dataset is optimized for AI-Augmented Relocalization research!")