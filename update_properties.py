import os, django, json

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rental_system.settings')
django.setup()

from properties.models import Property

# Mapping of new Indian data for IDs 1-8
updates = {
    1: {
        'title': 'Gachibowli Premium 2BHK Apartment',
        'city': 'Hyderabad',
        'address': 'Gachibowli, Telangana, 500081',
        'description': 'Spacious 2BHK apartment in the IT hub of Hyderabad with modern amenities.',
        'monthly_rent': 25000,
    },
    2: {
        'title': 'Hanamkonda Family Independent House',
        'city': 'Warangal',
        'address': 'Hanamkonda, Telangana, 506001',
        'description': 'Quiet family house with garden, close to schools and markets.',
        'monthly_rent': 18000,
    },
    3: {
        'title': 'Whitefield Modern Studio Apartment',
        'city': 'Bengaluru',
        'address': 'Whitefield, Karnataka, 560066',
        'description': 'Studio apartment in the tech corridor, fully furnished.',
        'monthly_rent': 30000,
    },
    4: {
        'title': 'OMR Luxury Villa',
        'city': 'Chennai',
        'address': 'OMR, Tamil Nadu, 600097',
        'description': 'Luxury villa with private pool and garden, ideal for executives.',
        'monthly_rent': 55000,
    },
    5: {
        'title': 'Andheri Executive Apartment',
        'city': 'Mumbai',
        'address': 'Andheri, Maharashtra, 400053',
        'description': 'Well-located executive apartment with easy metro access.',
        'monthly_rent': 50000,
    },
    6: {
        'title': 'Hinjewadi Furnished Apartment',
        'city': 'Pune',
        'address': 'Hinjewadi, Maharashtra, 411057',
        'description': 'Furnished 3BHK apartment near IT parks, includes parking.',
        'monthly_rent': 35000,
    },
    7: {
        'title': 'Gurugram Cyber City Duplex',
        'city': 'Gurugram',
        'address': 'Cyber City, Haryana, 122001',
        'description': 'Modern duplex in the heart of Gurugram’s business district.',
        'monthly_rent': 60000,
    },
    8: {
        'title': 'Noida Sector 62 Premium Flat',
        'city': 'Noida',
        'address': 'Sector 62, Uttar Pradesh, 201301',
        'description': 'Premium flat with amenities, close to metro and malls.',
        'monthly_rent': 28000,
    },
}

for pid, data in updates.items():
    try:
        prop = Property.objects.get(id=pid)
        for field, value in data.items():
            setattr(prop, field, value)
        prop.save()
        print(f'Updated Property ID {pid}')
    except Property.DoesNotExist:
        print(f'Property ID {pid} does not exist – skipped')

# Verify final list
props = list(Property.objects.filter(id__in=updates.keys()).values('id','title','city','address','monthly_rent'))
print('FINAL RECORDS:')
for p in props:
    print(p)
