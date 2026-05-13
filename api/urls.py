from django.urls import path
from . import views
from rest_framework_simplejwt.views import TokenRefreshView




# ==========================
#  Mobile App API URLs
# ==========================

urlpatterns = [
    
    # Authentication APIs
    path('login/', views.LoginApiView.as_view()),
    path('logout/', views.LogoutView.as_view()),
    path('register/', views.RegisterApiView.as_view()),
    path('verify-otp/', views.VerifyOtpApiView.as_view()),
    path('forget-password/', views.ForgetPasswordApiView.as_view()),
    path('forget-password/verify-otp/', views.ForgetPasswordVerifyOtpApiView.as_view()),
    path('reset-password/', views.ResetPasswordApiView.as_view()),
    path('resend-otp/',views.ResendOtpApiView.as_view()),
    path('token/refresh/', TokenRefreshView.as_view()),
    
    
   
    # Category APIs
    path('categories/', views.CategoryApiView.as_view()),
    
    # Pages APIs
    path('home/', views.HomeApiView.as_view()),
    path('all-collections/', views.AllCollectionsApiView.as_view()),
    path('new-arrivals/', views.NewArrivalsApiView.as_view()),
    path('vendors/', views.VendorsApiView.as_view()),
    
    path('filter-products/', views.FilterProductsApiView.as_view()),
    path('search-products/', views.SearchProductsApiView.as_view()),
    
    
    # Details APIs
    path('vendor/<int:vendor_id>/', views.VendorProductsDetails.as_view()),
    path('product/<int:id>/', views.ProductDetailsApiView.as_view()),
    path('category/<int:category_id>/products/', views.CategoryProductsApiView.as_view()),
    # path('subcategory/<int:subcategory_id>/products/', views.SubCategoryProductsApiView.as_view()),
    
    
    
    # Cart APIs
    path('cart/', views.ViewCartApiView.as_view()),
    path('cart-add/', views.AddToCartApiView.as_view()),
    path('cart-update/', views.UpdateCartItemApiView.as_view()),
    path('cart-remove/', views.RemoveFromCartApiView.as_view()),
    
    # profile APIs
    path('customer-profile/', views.CustomerProfileApiView.as_view()),
    path('edit-profile/', views.EditCustomerProfileApiView.as_view()),
    path('customer-orders/', views.CustomerOrderHistoryApiView.as_view()),
    path('customer-order/<str:order_id>/', views.CustomerOrderDetailsApiView.as_view()),
    path('change-password/', views.ChangePasswordApiView.as_view()),
    
    
   
    # Checkout API
    path('checkout/', views.CheckoutApiView.as_view()),

    # Review APIs
    path('product/<int:product_id>/reviews/', views.ProductReviewsApiView.as_view()),

    # Coupon API
    path('coupon/verify/', views.CouponVerifyApiView.as_view()),

    # Newsletter API
    path('newsletter/subscribe/', views.NewsletterApiView.as_view()),

    # Contact API
    path('contact/', views.ContactApiView.as_view()),

    # Notification API
    path('notifications/', views.NotificationApiView.as_view()),



    #Delivery API
    path('delivery-login/', views.DeliveryLoginApiView.as_view() ),
    path('delivery-logout/', views.DeliveryLogoutApiView.as_view() ),
    path('delivery-profile/', views.DeliveryProfileApiView.as_view() ),
    path('delivery-profile/update/', views.UpdateDeliveryProfileApiView.as_view() ),
    path('delivery-assignments/', views.DeliveryAssignmentsListApiView.as_view() ),
    path('delivery-assignments/<int:assignment_id>/', views.DeliveryAssignmentDetailApiView.as_view() ),
    path('delivery-assignments/<int:assignment_id>/update-status/', views.UpdateAssignmentStatusApiView.as_view()),
    path('delivery-assignments/<int:assignment_id>/upload-photo/', views.UploadDeliveryPhotoApiView.as_view() ),
    path('delivery-dashboard/', views.DeliveryDashboardApiView.as_view()),



      # Restaurant & Food Delivery APIs
    path('restaurants/', views.RestaurantListApiView.as_view()),
    path('restaurant/<int:restaurant_id>/', views.RestaurantDetailsApiView.as_view()),
    path('restaurant/<int:restaurant_id>/menu/', views.RestaurantMenuApiView.as_view()),
    path('menu-item/<int:menu_item_id>/', views.MenuItemDetailsApiView.as_view()),
    path('food-cart/add/', views.AddMenuItemToCartApiView.as_view()),
        
    path('login-via-ecommerce-token/', views.login_via_ecommerce_token),
]



