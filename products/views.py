from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg, Count
from django.views.decorators.http import require_http_methods
from .models import Product, ProductRating, ProductImage, ProductReport, SellerReport
from .forms import ProductForm, ProductImageForm, ProductRatingForm, ProductReportForm, SellerReportForm

def homepage(request):
    """Display the DM4PRICE landing page"""
    # Get featured products (highest rated)
    featured_products = Product.objects.filter(is_active=True).prefetch_related('images', 'ratings').select_related('seller').order_by('-created_at')[:6]
    
    for product in featured_products:
        avg_rating = product.ratings.aggregate(Avg('score'))['score__avg']
        product.avg_rating = round(avg_rating, 1) if avg_rating else 0
        product.rating_count = product.ratings.count()
        product.first_image = product.images.filter(is_primary=True).first() or product.images.first()
    
    # Get platform stats
    total_products = Product.objects.filter(is_active=True).count()
    total_sellers = Product.objects.filter(is_active=True).values('seller').distinct().count()
    
    context = {
        'featured_products': featured_products,
        'total_products': total_products,
        'total_sellers': total_sellers,
    }
    return render(request, 'products/homepage.html', context)

def product_list(request):
    """Display all active products with filtering and search"""
    products = Product.objects.filter(is_active=True).prefetch_related('images', 'ratings').select_related('seller').order_by('-created_at')
    
    # Search by name or description
    search = request.GET.get('q', '').strip()
    if search:
        products = products.filter(Q(name__icontains=search) | Q(description__icontains=search))
    
    # Filter by category
    category = request.GET.get('category', '').strip()
    if category:
        products = products.filter(category=category)
    
    # Add average rating and primary image to each product
    for product in products:
        avg_rating = product.ratings.aggregate(Avg('score'))['score__avg']
        product.avg_rating = round(avg_rating, 1) if avg_rating else 0
        product.rating_count = product.ratings.count()
        # Get primary image or first image
        product.first_image = product.images.filter(is_primary=True).first() or product.images.first()
    
    context = {
        'products': products,
        'search_query': search,
        'selected_category': category,
        'categories': [
            ('', 'All Categories'),
            ('electronics', 'Electronics'),
            ('fashion', 'Fashion'),
            ('food', 'Food'),
            ('furniture', 'Furniture'),
            ('phones', 'Phones'),
            ('other', 'Other'),
        ]
    }
    return render(request, 'products/product_list.html', context)

def product_detail(request, pk):
    """Display detailed view of a single product"""
    product = get_object_or_404(Product, pk=pk, is_active=True)
    
    # Get product ratings
    ratings = product.ratings.all()
    avg_rating = ratings.aggregate(Avg('score'))['score__avg'] or 0
    avg_rating = round(avg_rating, 1)
    
    # Get seller info
    seller = product.seller
    seller_avg_rating = seller.seller_ratings.aggregate(Avg('score'))['score__avg'] or 0
    seller_avg_rating = round(seller_avg_rating, 1)
    seller_rating_count = seller.seller_ratings.count()
    
    # Check if user has already rated this product
    user_rating = None
    rating_form = None
    if request.user.is_authenticated:
        user_rating = product.ratings.filter(user=request.user).first()
        rating_form = ProductRatingForm()
    
    context = {
        'product': product,
        'images': product.images.all(),
        'primary_image': product.images.filter(is_primary=True).first() or product.images.first(),
        'ratings': ratings,
        'avg_rating': avg_rating,
        'rating_count': ratings.count(),
        'seller': seller,
        'seller_avg_rating': seller_avg_rating,
        'seller_rating_count': seller_rating_count,
        'user_rating': user_rating,
        'rating_form': rating_form,
    }
    return render(request, 'products/product_detail.html', context)


# ==================== SELLER DASHBOARD ====================

@login_required(login_url='accounts:login')
def seller_dashboard(request):
    """Seller dashboard - overview of seller's products"""
    if not request.user.is_seller:
        messages.error(request, 'You need to be a seller to access this page.')
        return redirect('accounts:profile')
    
    seller_products = Product.objects.filter(seller=request.user).prefetch_related('images', 'ratings')
    
    # Calculate stats
    total_products = seller_products.count()
    active_products = seller_products.filter(is_active=True).count()
    inactive_products = seller_products.filter(is_active=False).count()
    
    # Calculate average rating
    avg_rating = 0
    total_ratings = request.user.seller_ratings.all()
    if total_ratings.exists():
        avg_rating = round(total_ratings.aggregate(Avg('score'))['score__avg'], 1)
    
    # Add product stats
    for product in seller_products:
        product.avg_rating = round(product.ratings.aggregate(Avg('score'))['score__avg'] or 0, 1)
        product.rating_count = product.ratings.count()
        product.image_count = product.images.count()
    
    context = {
        'seller_products': seller_products,
        'total_products': total_products,
        'active_products': active_products,
        'inactive_products': inactive_products,
        'seller_avg_rating': avg_rating,
        'seller_rating_count': total_ratings.count(),
    }
    return render(request, 'products/seller_dashboard.html', context)


@login_required(login_url='accounts:login')
@require_http_methods(["GET", "POST"])
def add_product(request):
    """Add a new product"""
    if not request.user.is_seller:
        messages.error(request, 'You need to be a seller to add products.')
        return redirect('accounts:profile')
    
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()
            messages.success(request, 'Product created successfully!')
            return redirect('products:edit_product', pk=product.pk)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = ProductForm()
    
    context = {'form': form, 'page_title': 'Add Product'}
    return render(request, 'products/product_form.html', context)


@login_required(login_url='accounts:login')
@require_http_methods(["GET", "POST"])
def edit_product(request, pk):
    """Edit an existing product"""
    product = get_object_or_404(Product, pk=pk, seller=request.user)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('products:seller_dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = ProductForm(instance=product)
    
    images = product.images.all()
    context = {
        'form': form,
        'product': product,
        'images': images,
        'page_title': f'Edit: {product.name}'
    }
    return render(request, 'products/product_form.html', context)


@login_required(login_url='accounts:login')
def delete_product(request, pk):
    """Delete a product"""
    product = get_object_or_404(Product, pk=pk, seller=request.user)
    
    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, f'Product "{product_name}" deleted successfully!')
        return redirect('products:seller_dashboard')
    
    context = {'product': product}
    return render(request, 'products/delete_product.html', context)


@login_required(login_url='accounts:login')
@require_http_methods(["GET", "POST"])
def product_images(request, pk):
    """Manage images for a product"""
    product = get_object_or_404(Product, pk=pk, seller=request.user)
    
    if request.method == 'POST':
        form = ProductImageForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.save(commit=False)
            image.product = product
            image.save()
            messages.success(request, 'Image uploaded successfully!')
            return redirect('products:product_images', pk=product.pk)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = ProductImageForm()
    
    images = product.images.all()
    context = {
        'product': product,
        'images': images,
        'form': form
    }
    return render(request, 'products/product_images.html', context)


@login_required(login_url='accounts:login')
def delete_image(request, image_id):
    """Delete a product image"""
    image = get_object_or_404(ProductImage, pk=image_id, product__seller=request.user)
    product_id = image.product.id
    
    if request.method == 'POST':
        image.delete()
        messages.success(request, 'Image deleted successfully!')
        return redirect('products:product_images', pk=product_id)
    
    context = {'image': image}
    return render(request, 'products/delete_image.html', context)


@login_required(login_url='accounts:login')
def set_primary_image(request, image_id):
    """Set an image as primary for a product"""
    image = get_object_or_404(ProductImage, pk=image_id, product__seller=request.user)
    product = image.product
    
    # Unset all other primary images
    product.images.all().update(is_primary=False)
    # Set this image as primary
    image.is_primary = True
    image.save()
    
    messages.success(request, 'Primary image updated!')
    return redirect('products:product_images', pk=product.pk)


@login_required(login_url='accounts:login')
@require_http_methods(["POST"])
def rate_product(request, pk):
    """Rate a product"""
    product = get_object_or_404(Product, pk=pk, is_active=True)
    
    # Check if user has already rated this product
    existing_rating = product.ratings.filter(user=request.user).first()
    
    form = ProductRatingForm(request.POST)
    if form.is_valid():
        if existing_rating:
            # Update existing rating
            existing_rating.score = form.cleaned_data['score']
            existing_rating.save()
            messages.success(request, 'Your rating has been updated!')
        else:
            # Create new rating
            rating = form.save(commit=False)
            rating.product = product
            rating.user = request.user
            rating.save()
            messages.success(request, 'Thank you for rating this product!')
    else:
        messages.error(request, 'Invalid rating.')
    
    return redirect('products:detail', pk=product.pk)


# ==================== REPORTING SYSTEM ====================

@login_required(login_url='accounts:login')
@require_http_methods(["GET", "POST"])
def report_product(request, pk):
    """Report a product"""
    product = get_object_or_404(Product, pk=pk, is_active=True)
    
    if request.method == 'POST':
        form = ProductReportForm(request.POST)
        if form.is_valid():
            # Check if user already reported this product for the same reason
            existing = ProductReport.objects.filter(
                reporter=request.user,
                product=product,
                reason=form.cleaned_data['reason']
            ).first()
            
            if existing:
                messages.warning(request, 'You have already reported this product for this reason. Our team will review it shortly.')
                return redirect('products:detail', pk=product.pk)
            
            # Create new report
            report = form.save(commit=False)
            report.reporter = request.user
            report.product = product
            report.save()
            messages.success(request, 'Thank you for reporting this product. Our safety team will review it.')
            return redirect('products:detail', pk=product.pk)
    else:
        form = ProductReportForm()
    
    context = {
        'form': form,
        'product': product,
        'report_type': 'Product'
    }
    return render(request, 'products/report_item.html', context)


@login_required(login_url='accounts:login')
@require_http_methods(["GET", "POST"])
def report_seller(request, user_id):
    """Report a seller"""
    from accounts.models import User
    seller = get_object_or_404(User, pk=user_id, is_seller=True)
    
    if request.user == seller:
        messages.error(request, 'You cannot report yourself.')
        return redirect('accounts:profile')
    
    if request.method == 'POST':
        form = SellerReportForm(request.POST)
        if form.is_valid():
            # Check if user already reported this seller for the same reason
            existing = SellerReport.objects.filter(
                reporter=request.user,
                seller=seller,
                reason=form.cleaned_data['reason']
            ).first()
            
            if existing:
                messages.warning(request, 'You have already reported this seller for this reason. Our team will review it shortly.')
                return redirect('accounts:profile')
            
            # Create new report
            report = form.save(commit=False)
            report.reporter = request.user
            report.seller = seller
            report.save()
            messages.success(request, 'Thank you for reporting this seller. Our safety team will review it.')
            return redirect('accounts:profile')
    else:
        form = SellerReportForm()
    
    context = {
        'form': form,
        'seller': seller,
        'report_type': 'Seller'
    }
    return render(request, 'products/report_item.html', context)
