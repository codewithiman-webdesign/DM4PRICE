from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    # Public product browsing
    path('', views.product_list, name='list'),
    path('<int:pk>/', views.product_detail, name='detail'),
    
    # Seller dashboard
    path('seller/dashboard/', views.seller_dashboard, name='seller_dashboard'),
    path('seller/add/', views.add_product, name='add_product'),
    path('seller/<int:pk>/edit/', views.edit_product, name='edit_product'),
    path('seller/<int:pk>/delete/', views.delete_product, name='delete_product'),
    path('seller/<int:pk>/images/', views.product_images, name='product_images'),
    path('seller/image/<int:image_id>/delete/', views.delete_image, name='delete_image'),
    path('seller/image/<int:image_id>/set-primary/', views.set_primary_image, name='set_primary_image'),
    
    # Product rating
    path('<int:pk>/rate/', views.rate_product, name='rate_product'),
    
    # Product and seller reporting
    path('<int:pk>/report/', views.report_product, name='report_product'),
    path('seller/<int:user_id>/report/', views.report_seller, name='report_seller'),
]
