
from django.urls import path
from . import views

urlpatterns = [
    path('', views.wishlist_view, name='wishlist_view'),
    path('add/<int:pk>/', views.wishlist_add, name='wishlist_add'),
    path('remove/<int:pk>/', views.wishlist_remove, name='wishlist_remove'),
]
