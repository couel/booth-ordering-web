from django.urls import path
from . import views

app_name = "booth"

urlpatterns = [
    path("", views.product_list_view, name = "product_list"),
    path("cart/", views.cart_view, name = 'cart'),
    path("add-to-cart/<int:product_id>/", views.add_to_cart_view, name = "add_to_cart"),
    path("checkout/", views.checkout_view, name = 'checkout'),
    path("order-confirmation/", views.order_confirmation_view, name = "order_confirmation"),
    path("orders/", views.order_history_view, name = "order_history"),
    
    path("owners/", views.owner_list_view, name = "owner_list"),
    path("owners/<int:owner_id>/", views.owner_dashboard_view, name = "owner_dashboard"),
    path("owners/<int:owner_id>/add-product/", views.owner_add_product_view, name = "owner_add_product"),
    path("owners/<int:owner_id>/update-product/<int:product_id>/", views.owner_update_product_view, name = "owner_update_product"),
    path("owners/<int:owner_id>/process-order/<int:order_id>/", views.owner_mark_order_processed_view, name = "owner_process_order"),
    path("owners/<int:owner_id>/delete-product/<int:product_id>/", views.owner_delete_product_view, name="owner_delete_product"),
    path("reset-system/", views.reset_system_view, name = "reset_system"),
]