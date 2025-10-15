import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from faker import Faker
import csv
import uuid
from datetime import datetime

fake = Faker()

def generate_fake_customers_csv(filename='test_customers.csv', count=150):
    '''Generate CSV file with fake customer data'''
    import json
    import random
    
    print(f"\\nGenerating {count} fake customers...")
    
    # Possible source channels
    sources = [
        'website_contact_form', 'google_ads', 'facebook_ads', 'linkedin',
        'referral', 'cold_call', 'email_campaign', 'trade_show', 
        'organic_search', 'twitter', 'instagram', 'webinar'
    ]
    
    # Possible contact methods
    contact_methods = ['email', 'phone', 'sms', 'video_call', 'in_person']
    
    # Possible pages
    pages = ['/pricing', '/features', '/contact', '/demo', '/about', '/blog', '/case-studies']
    
    # Possible campaigns
    campaigns = [
        'summer_sale_2024', 'winter_promo_2024', 'black_friday_2024',
        'new_year_2025', 'spring_launch_2025', 'back_to_school_2024',
        'holiday_special_2024', 'early_bird_2025'
    ]
    
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = [
            'first_name', 'last_name', 'email', 'phone',
            'source', 'address_line', 'city', 'state', 'country', 
            'postal_code', 'customer_metadata', 'notes'
        ]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        
        for _ in range(count):
            # Generate source as JSON array (1-3 sources)
            num_sources = random.randint(1, 3)
            customer_sources = random.sample(sources, num_sources)
            
            # Generate address_line as JSON array
            street = fake.street_address()
            has_apt = fake.boolean(chance_of_getting_true=40)
            if has_apt:
                address_lines = [street, f"Apt {fake.building_number()}"]
            else:
                address_lines = [street]
            
            # Generate customer_metadata as JSON object
            metadata = {
                'lead_score': random.randint(1, 100),
                'preferred_contact_method': random.choice(contact_methods),
                'last_visited_page': random.choice(pages),
                'campaign_source': random.choice(campaigns)
            }
            
            # Add optional metadata fields randomly
            if fake.boolean(chance_of_getting_true=50):
                metadata['industry'] = fake.bs().split()[0].title()
            if fake.boolean(chance_of_getting_true=40):
                metadata['company_size'] = random.choice(['1-10', '11-50', '51-200', '201-500', '500+'])
            if fake.boolean(chance_of_getting_true=30):
                metadata['budget_range'] = random.choice(['< $1K', '$1K-$5K', '$5K-$10K', '$10K-$50K', '$50K+'])
            
            writer.writerow({
                'first_name': fake.first_name(),
                'last_name': fake.last_name(),
                'email': fake.unique.email(),
                'phone': fake.phone_number(),
                'source': json.dumps(customer_sources),  # JSON array as string
                'address_line': json.dumps(address_lines),  # JSON array as string
                'city': fake.city(),
                'state': fake.state(),
                'country': fake.country(),
                'postal_code': fake.postcode(),
                'customer_metadata': json.dumps(metadata),  # JSON object as string
                'notes': fake.sentence() if fake.boolean(chance_of_getting_true=30) else ''
            })
    
    print(f"✓ Generated {filename} with {count} customers")

def main():
    print("=" * 60)
    print("Test Data Generator for Customer Upload System")
    print("=" * 60)
    
    # Generate fake customer CSV
    print("\\n2. Generating fake customer data...")
    generate_fake_customers_csv('test_customers_150.csv', 150)
    generate_fake_customers_csv('test_customers_200.csv', 200)
    
    print("\\n" + "=" * 60)
    print("✓ Test data generation complete!")
    print("=" * 60)
    
    print("📁 CSV Files Generated:")
    print("  • test_customers_150.csv (150 customers)")
    print("  • test_customers_200.csv (200 customers)")
    
    print("\\n🚀 How to test:")
    print("1. Start the system: docker-compose up --build")
    print("2. Go to: http://localhost:8000/docs")
    print("3. Use the /upload endpoint with:")
    print("   - File: test_customers_150.csv or test_customers_200.csv")
    print("4. Get the batch_id from response")
    print("5. Check status: /batch/{batch_id} (with same X-User-ID header)")
    print("\\n" + "=" * 60)

if __name__ == "__main__":
    main()