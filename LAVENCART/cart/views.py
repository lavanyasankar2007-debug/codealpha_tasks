
from django.shortcuts import render, redirect, get_object_or_404
from catalog.models import Product
from django.views.decorators.http import require_POST

@require_POST
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = request.session.get('cart', {})
    product_id = str(pk)

    current_quantity = cart.get(product_id, 0)

    if current_quantity < product.stock:
        cart[product_id] = current_quantity + 1

    request.session['cart'] = cart
    return redirect('cart_view')


def cart_view(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0

    for product_id, quantity in cart.items():
        product = get_object_or_404(Product, pk=product_id)
        subtotal = product.price * quantity
        total += subtotal

        items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal,
        })

    return render(request, 'cart/cart.html', {
        'items': items,
        'total': total,
    })


def update_cart(request, pk):
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        product = get_object_or_404(Product, pk=pk)

        action = request.POST.get('action')
        product_id = str(pk)
        quantity = cart.get(product_id, 0)

        if action == 'increase' and quantity < product.stock:
            cart[product_id] = quantity + 1

        elif action == 'decrease':
            if quantity > 1:
                cart[product_id] = quantity - 1
            else:
                cart.pop(product_id, None)

        request.session['cart'] = cart

    return redirect('cart_view')


def remove_from_cart(request, pk):
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        cart.pop(str(pk), None)
        request.session['cart'] = cart

    return redirect('cart_view')

