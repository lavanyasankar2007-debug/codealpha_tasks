
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from catalog.models import Product
from .models import Order, OrderItem, CustomerProfile
from django.contrib.auth.decorators import login_required

@login_required
def checkout(request):
    cart = request.session.get('cart', {})

    if not cart:
        return redirect('cart_view')

    profile, created = CustomerProfile.objects.get_or_create(
        user=request.user
    )

    items = []
    total = 0

    for product_id, quantity in cart.items():
        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            messages.error(request, 'Invalid cart quantity. Please review your cart.')
            request.session['cart'] = {}
            return redirect('cart_view')

        if quantity <= 0:
            messages.error(request, 'Invalid cart quantity. Please review your cart.')
            request.session['cart'] = {}
            return redirect('cart_view')

        product = get_object_or_404(Product, pk=product_id)

        if quantity > product.stock:
            messages.error(
                request,
                f'Only {product.stock} items available for {product.name}.'
            )
            return redirect('cart_view')

        subtotal = product.price * quantity
        total += subtotal

        items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal,
        })

    if request.method == 'POST':
        name = request.POST.get('customer_name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()
        city = request.POST.get('city', '').strip()
        postal_code = request.POST.get('postal_code', '').strip()

        if not all([name, email, phone, address, city, postal_code]):
            messages.error(request, 'Please fill in all the fields.')
            return redirect('checkout')

        with transaction.atomic():
            for item in items:
                product = Product.objects.select_for_update().get(
                    pk=item['product'].pk
                )

                if product.stock < item['quantity']:
                    messages.error(
                        request,
                        f'Insufficient stock for {product.name}.'
                    )
                    return redirect('cart_view')

            order = Order.objects.create(
                user=request.user,
                customer_order_number=Order.objects.filter(
                    user=request.user
                ).count() + 1,
                customer_name=name,
                email=email,
                phone=phone,
                address=address,
                city=city,
                postal_code=postal_code,
                total_amount=total,
            )

            for item in items:
                product = Product.objects.get(pk=item['product'].pk)

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=item['quantity'],
                    price=product.price,
                )

                product.stock -= item['quantity']
                product.save()

        profile.phone = phone
        profile.address = address
        profile.city = city
        profile.postal_code = postal_code
        profile.save()

        request.session['cart'] = {}
        return redirect('order_success', pk=order.pk)

    return render(request, 'orders/checkout.html', {
        'items': items,
        'total': total,
        'profile': profile,
        'default_name': request.user.get_full_name() or request.user.username,
        'default_email': request.user.email,
    })

@login_required
def order_success(request, pk):
    order = get_object_or_404(
        Order,
        pk=pk,
        user=request.user
    )

    return render(request, 'orders/order_success.html', {
        'order': order,
    })
@login_required
def my_orders(request):
    orders = Order.objects.filter(
        user=request.user
    ).prefetch_related('items__product').order_by('-created_at')

    return render(request, 'orders/my_orders.html', {
        'orders': orders
    })