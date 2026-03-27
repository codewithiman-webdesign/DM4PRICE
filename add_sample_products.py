import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from accounts.models import User
from products.models import Product, ProductRating

# Get or create a seller
seller, _ = User.objects.get_or_create(
    username='john_seller',
    defaults={
        'email': 'john@example.com',
        'is_seller': True,
        'seller_approved': True,
    }
)

# Set password
if not seller.has_usable_password():
    seller.set_password('seller123')
    seller.save()

# Sample products
sample_products = [
    {
        'name': 'iPhone 15 Pro',
        'description': 'Latest iPhone 15 Pro with A17 Pro chip and advanced camera system.\n\n• 6.1-inch display\n• Titanium design\n• Triple camera setup\n• 5G ready',
        'category': 'phones',
        'whatsapp_number': '+1234567890',
    },
    {
        'name': 'Wireless Bluetooth Headphones',
        'description': 'Premium quality wireless headphones with noise cancellation.\n\n• Active noise cancellation\n• 30-hour battery life\n• Comfortable fit\n• Crystal clear sound',
        'category': 'electronics',
        'whatsapp_number': '+1234567890',
    },
    {
        'name': 'Samsung 65" Smart TV',
        'description': 'Ultra HD Samsung Smart TV with built-in apps.\n\n• 4K resolution\n• HDR support\n• Smart TV features\n• Great for streaming',
        'category': 'electronics',
        'whatsapp_number': '+1234567890',
    },
    {
        'name': 'Designer Fashion Watch',
        'description': 'Elegant stainless steel watch perfect for any occasion.\n\n• Stainless steel band\n• Water resistant\n• Date display\n• Automatic movement',
        'category': 'fashion',
        'whatsapp_number': '+1234567890',
    },
    {
        'name': 'Wooden Coffee Table',
        'description': 'Beautiful wooden coffee table with storage compartment.\n\n• Solid oak wood\n• Storage drawer\n• Modern design\n• Perfect for living rooms',
        'category': 'furniture',
        'whatsapp_number': '+1234567890',
    },
    {
        'name': 'Organic Coffee Beans',
        'description': 'Premium organic coffee beans from Ethiopia.\n\n• 100% organic\n• Single origin\n• Fresh roasted\n• Rich aroma and taste',
        'category': 'food',
        'whatsapp_number': '+1234567890',
    },
]

# Create products
for product_data in sample_products:
    product, created = Product.objects.get_or_create(
        name=product_data['name'],
        seller=seller,
        defaults={
            'description': product_data['description'],
            'category': product_data['category'],
            'whatsapp_number': product_data['whatsapp_number'],
            'is_active': True,
        }
    )
    
    if created:
        # Add some sample ratings
        for i in range(1, 4):
            buyer, _ = User.objects.get_or_create(
                username=f'user{i}',
                defaults={
                    'email': f'user{i}@example.com',
                }
            )
            ProductRating.objects.get_or_create(
                product=product,
                user=buyer,
                defaults={'score': (i + 3) % 5 + 1}
            )
        print(f"✅ Created: {product.name}")
    else:
        print(f"⏭️  Already exists: {product.name}")

print("\n✨ Sample data setup complete!")
