from django.contrib import admin
from .models import Product, ProductImage, ProductRating, SellerRating, ProductReport, SellerReport

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3        # shows 3 empty image slots by default
    max_num = 10     # maximum 10 images per product

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    inlines = [ProductImageInline]
    list_display = ['name', 'seller', 'category', 'is_active', 'created_at']
    list_filter = ['category', 'is_active']
    search_fields = ['name', 'seller__username']

@admin.register(ProductRating)
class ProductRatingAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'score', 'created_at']

@admin.register(SellerRating)
class SellerRatingAdmin(admin.ModelAdmin):
    list_display = ['seller', 'user', 'score', 'created_at']

@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['product', 'is_primary', 'uploaded_at']


@admin.register(ProductReport)
class ProductReportAdmin(admin.ModelAdmin):
    list_display = ['product', 'reporter', 'reason', 'is_resolved', 'created_at']
    list_filter = ['reason', 'is_resolved', 'created_at']
    search_fields = ['product__name', 'reporter__username', 'description']
    readonly_fields = ['created_at', 'reporter', 'product']
    
    fieldsets = (
        ('Report Info', {
            'fields': ('product', 'reporter', 'reason', 'description', 'created_at')
        }),
        ('Status', {
            'fields': ('is_resolved',)
        }),
    )


@admin.register(SellerReport)
class SellerReportAdmin(admin.ModelAdmin):
    list_display = ['seller', 'reporter', 'reason', 'is_resolved', 'created_at']
    list_filter = ['reason', 'is_resolved', 'created_at']
    search_fields = ['seller__username', 'reporter__username', 'description']
    readonly_fields = ['created_at', 'reporter', 'seller']
    
    fieldsets = (
        ('Report Info', {
            'fields': ('seller', 'reporter', 'reason', 'description', 'created_at')
        }),
        ('Status', {
            'fields': ('is_resolved',)
        }),
    )