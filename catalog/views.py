from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import Category, Product

def product_list(request):
    products = Product.objects.select_related('category').all()

    category_slug = request.GET.get('category', '').strip()
    current_category = None
    if category_slug:
        current_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=current_category)

    query = request.GET.get('q', '').strip()
    if query:
        products = products.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        )

    sort = request.GET.get('sort', '')
    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    else:
        products = products.order_by('-created_at')

    context = {
        'products': products,
        'categories': Category.objects.all(),
        'current_category': current_category,
        'query': query,
        'sort': sort,
    }
    return render(request, 'catalog/product_list.html', context)

def product_detail(request, pk):
    product = get_object_or_404(
        Product.objects.select_related('category'), pk=pk
    )
    related = (
        Product.objects.filter(category=product.category)
        .exclude(pk=product.pk)[:4]
    )
    context = {
        'product': product,
        'related_products': related,
    }
    return render(request, 'catalog/product_detail.html', context)

