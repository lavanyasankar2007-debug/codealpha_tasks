
from django.shortcuts import render, redirect, get_object_or_404
from catalog.models import Product
from django.views.decorators.http import require_POST


def wishlist_view(request):
    wishlist = request.session.get('wishlist', [])
    products = Product.objects.filter(id__in=wishlist)

    return render(request, 'wishlist/wishlist.html', {
        'products': products
    })

@require_POST
def wishlist_add(request, pk):
    product = get_object_or_404(Product, pk=pk)

    wishlist = request.session.get('wishlist', [])

    if pk not in wishlist:
        wishlist.append(pk)

    request.session['wishlist'] = wishlist

    return redirect('wishlist_view')


def wishlist_remove(request, pk):
    if request.method == 'POST':
        wishlist = request.session.get('wishlist', [])
        wishlist = [item for item in wishlist if item != pk]
        request.session['wishlist'] = wishlist

    return redirect('wishlist_view')
