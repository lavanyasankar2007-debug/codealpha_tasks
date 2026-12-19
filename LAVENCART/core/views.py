
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from catalog.models import Product
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q



def home(request):
    category = request.GET.get('category')
    search_query = request.GET.get('q', '').strip()

    products = Product.objects.all().order_by('-created_at')

    if category:
        products = products.filter(category=category)

    if search_query:
        for word in search_query.split():
            products = products.filter(
                Q(name__icontains=word) |
                Q(description__icontains=word) |
                Q(category__icontains=word)
            )

    return render(request, 'core/home.html', {
        'products': products,
        'selected_category': category,
        'search_query': search_query,
    })



def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')

    else:
        form = UserCreationForm()

    return render(request, 'registration/register.html', {'form': form})
@login_required
def profile(request):
    user = request.user

    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', '').strip()
        user.last_name = request.POST.get('last_name', '').strip()
        user.email = request.POST.get('email', '').strip()
        user.save()

        return redirect('profile')

    return render(request, 'account/profile.html')
