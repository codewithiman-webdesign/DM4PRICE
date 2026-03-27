from django.db import models
from accounts.models import User

class Category(models.TextChoices):
    ELECTRONICS = 'electronics', 'Electronics'
    FASHION = 'fashion', 'Fashion'
    FOOD = 'food', 'Food'
    FURNITURE = 'furniture', 'Furniture'
    PHONES = 'phones', 'Phones'
    OTHER = 'other', 'Other'

class Product(models.Model):
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=200)
    description = models.TextField()
    whatsapp_number = models.CharField(max_length=20)
    category = models.CharField(max_length=50, choices=Category.choices, default=Category.OTHER)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class ProductRating(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    score = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('product', 'user')  # one rating per user per product

    def __str__(self):
        return f"{self.user} rated {self.product} — {self.score}★"

class SellerRating(models.Model):
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='seller_ratings')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='given_ratings')
    score = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('seller', 'user')  # one rating per user per seller

    def __str__(self):
        return f"{self.user} rated seller {self.seller} — {self.score}★"

class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/')
    is_primary = models.BooleanField(default=False)  # marks the main display image
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.product.name}"


class ProductReport(models.Model):
    REASON_CHOICES = [
        ('fraud', 'Fraudulent Product'),
        ('fake', 'Counterfeit/Fake Item'),
        ('inappropriate', 'Inappropriate Content'),
        ('dangerous', 'Dangerous/Harmful Item'),
        ('spam', 'Spam/Misleading'),
        ('other', 'Other'),
    ]
    
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='product_reports_made')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reports')
    reason = models.CharField(max_length=50, choices=REASON_CHOICES)
    description = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('reporter', 'product', 'reason')  # prevent duplicate reports
    
    def __str__(self):
        return f"{self.reporter} reported {self.product} for {self.reason}"


class SellerReport(models.Model):
    REASON_CHOICES = [
        ('fraud', 'Fraudulent Activity'),
        ('harassment', 'Harassment/Abuse'),
        ('scam', 'Scam/Non-delivery'),
        ('inappropriate', 'Inappropriate Content'),
        ('spam', 'Spam'),
        ('other', 'Other'),
    ]
    
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='seller_reports_made')
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='seller_reports_received')
    reason = models.CharField(max_length=50, choices=REASON_CHOICES)
    description = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('reporter', 'seller', 'reason')  # prevent duplicate reports
    
    def __str__(self):
        return f"{self.reporter} reported seller {self.seller} for {self.reason}"