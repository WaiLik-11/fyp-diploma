from main.models import Wishlist
from django.urls import path,include
from . import views

from django.conf import settings
from django.conf.urls.static import static

from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home, name='home.html'),
    path('search', views.search, name='search'), 
    path('category-list', views.category_list, name='category-list'),
    path('brand-list', views.brand_list, name='brand-list'),
    path('product-list', views.product_list, name='product-list'),
    path('category-product-list/<int:cat_id>', views.categorty_product_list, name='category-product-list'),
    path('brand-product-list/<int:brand_id>', views.brand_product_list, name='brand-product-list'),
    path('product/<str:slug>/<int:id>', views.product_detail, name='product_detail'),
    path('filter-data', views.filter_data, name='filter_data'),
    path('load-more-data', views.load_more_data, name='load_more_data'),
    path('add-to-cart', views.add_to_cart, name='add_to_cart'),
    path('cart', views.cart_list, name='cart'),
    path('delete-from-cart', views.delete_cart_item, name='delete-from-cart'),
    path('update-cart', views.update_cart_item, name='update-cart'),
    path('checkout', views.checkout, name='checkout'),
    path('checkout_session', views.checkout_session, name='checkout_session'),
    # Review 
    path('save-review/<int:pid>', views.save_review, name='save-review'),
    # User Section Start
    path('my-dashboard', views.my_dashboard, name='my_dashboard'),
    path('my-orders', views.my_orders, name='my_orders'),
    path('my-orders-items/<int:id>', views.my_order_items, name='my_order_items'),
    # End

    # Wishlist
    path('add-wishlist', views.add_wishlist, name='add_wishlist'),
    path('my-wishlist', views.my_wishlist, name='my_wishlist'),
    path('delete-wishlist/<int:id>', views.delete_wishlist, name='delete-wishlist'),
    # End

    # My Reviews
    path('my-reviews', views.my_reviews, name='my-reviews'),
    # End

    # Address Boook
    path('my-addressbook', views.my_addressbook, name='my-addressbook'),
    path('add-address', views.save_address, name='add-address'),
    path('update-address/<int:id>', views.update_address, name='update-address'),
    path('delete-address/<int:id>', views.delete_address, name='delete-address'),
    path('activate-address', views.activate_address, name='activate-address'),
    # End

    # Payments url Starts
    path('paypal/',include('paypal.standard.ipn.urls')),
    path('payment-done/', views.payment_done, name='payment_done'),
    path('payment-cancelled/', views.payment_canceled, name='payment_cancelled'),

    # Account authentications below
    path('accounts/signup', views.signup, name='signup'),
    path('edit-profile', views.edit_profile, name='edit-profile'),
    path('password/', auth_views.PasswordChangeView.as_view()),
    path('password_reset/', auth_views.PasswordResetView.as_view(), name='reset_password'),
    path('password_reset_done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('password_reset_complete/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),

    # Footers link
    path('contact.html', views.contact, name="contact"),
    path('about.html', views.about, name="about"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root = settings.MEDIA_ROOT) 