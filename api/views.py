# ========================================
#     Mobile App API Views for Food Delivery
# ========================================

from django.contrib.auth import login
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from django.views.decorators.csrf import csrf_exempt
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
from dashboard.models import (
    UserProfile, UserRole, Restaurant, OTPVerification, Slider, MenuItem, 
    MenuItemOption, MenuItemImage, CuisineType, Cart, Order, UserProfile, 
    OrderItem, RestaurantReview, Coupon, Newsletter, Contact, Notification, 
    CouponUsage, TaxRate, MenuSection, DeliveryPerson, DeliveryAssignment,
    DeliveryZone, RestaurantTiming, FoodTag, MenuItemReview
)
from django.contrib.auth.models import User
from decimal import Decimal
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.tokens import RefreshToken
import random
from django.core.mail import send_mail
from django.db.models import F



# ========= Utility Function to Clean HTML Text ==========
import re
from django.utils.html import strip_tags


def clean_ckeditor_text(html_text):
    """
    Clean CKEditor content and return readable plain text.
    Splits common product info fields onto separate lines.
    """
    if not html_text:
        return ""

    # Remove HTML tags
    text = strip_tags(html_text)

    # Replace <br> and tabs with newline
    text = re.sub(r'<br\s*/?>', '\n', text, flags=re.IGNORECASE)
    text = text.replace('\t', ' ')

    # Normalize spaces
    text = re.sub(r' +', ' ', text)

    # Split on common product info keywords and add newline
    # This works well if CKEditor saves everything in one paragraph
    keywords = ['Brand:', 'Manufacturer:', 'Country of Origin:', 'Sold by:', 'Volume:']
    for kw in keywords:
        text = text.replace(kw, f'\n{kw}')

    # Remove extra newlines
    lines = [line.strip() for line in text.split('\n')]
    text = '\n'.join([line for line in lines if line])

    return text


# ========= Login =============
class LoginApiView(APIView):
    def post(self,request):
        try:
            email=request.data.get('email')
            password=request.data.get('password')
            try:
                user=User.objects.get(email=email,is_active=True)
                print(user)
            except User.DoesNotExist:
                return Response({'success':False,'error':'User not found'},status=400)
            if not user.check_password(password):
                return Response({'success':False,'error':'Incorrect password'},status=400)
            refresh=RefreshToken.for_user(user)
            return Response({
                'success':True,
                'refresh':str(refresh),
                'access':str(refresh.access_token),
                'user':{
                    'first_name':user.first_name,
                    'last_name':user.last_name,
                    'email':user.email,
                    'phone':user.profile.phone,
                    'gender':user.profile.gender,
                    'avatar':user.profile.avatar.url if user.profile.avatar else None,
                    'address':user.profile.address,
                    'city':user.profile.city  
                }})
            
        except Exception as e:
            return Response({'success':False,'error':str(e)},status=400)


import logging
from django.utils import timezone
logger = logging.getLogger(__name__)

# ============= Logout =============
class LogoutView(APIView):
    def post(self,request):
        try:
            refresh_token=request.data.get('refresh')
            if not refresh_token:
                return Response({'success':False,'error':str(e)})
            token=RefreshToken(refresh_token)
            token.blacklist()
            logger.info(f"User {request.user} logged out successfully.")
            return Response({'success':True,'message':'Logout successful'},status=200)
        except Exception as e:
            logger.error(f"Logout error: {str(e)}")
            return Response({'success':False,'error':str(e)},status=400)

import logging
logger = logging.getLogger(__name__)

# ============ Register =============
class RegisterApiView(APIView):
    def post(self,request):
        try:
            first_name=request.data.get('first_name')
            last_name=request.data.get('last_name')
            email=request.data.get('email')
            password=request.data.get('password')
            if User.objects.filter(email=email,is_active=True).exists():
                return Response({'success':False,'error':"User already found"},status=400)
            
            user=User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                is_active=False
            )
            otp=str(random.randint(100000,999999))
            otp_obj,_=OTPVerification.objects.get_or_create(user=user)
            otp_obj.otp_code=otp
            otp_obj.save()
            send_mail(
                subject="Your NFC Account OTP Verification Code",
                message=f"Hello {first_name},\n\nYour OTP code is: {otp}.",
                from_email="info.nfc026@gmail.com",
                recipient_list=[email],
                fail_silently=False
            )
            return Response({'success':True,'message':'User registered successfully. Please verify OTP sent to your email.'},status=201)    
        except Exception as e:
            logger.error(f"Registration failed: {str(e)}", exc_info=True)
            return Response({'success':False,'error':str(e)})


# =========== Resend Otp ===========
class  ResendOtpApiView(APIView):
    def post(self,request):
        try:
            email=request.data.get('email')
            try:
                user=User.objects.get(email=email)
            except User.DoesNotExist:
                return Response({'success':False,'error':'User not found'},status=400)

            otp=str(random.randint(100000,999999))
            otp_obj,_=OTPVerification.objects.get_or_create(user=user)
            otp_obj.otp_code=otp
            otp_obj.save()
            
            send_mail(
                subject="Your NFC OTP Verification Code",
                message=f"Hello {user.first_name},\n\nYour OTP code is: {otp}.",
                from_email="info.nfc026@gmail.com",
                recipient_list=[email],
                fail_silently=False
            )
            return Response({'success':True,'message':'Otp resend successfully'},status=200)
            
        except Exception as e:
            return Response({'success':False,'error':str(e)},status=400)
        

# ============ Register =============
# class RegisterApiView(APIView):
#     def post(self, request):
#         try:
#             first_name = request.data.get('first_name')
#             last_name = request.data.get('last_name')
#             email = request.data.get('email')
#             password = request.data.get('password')

#             # Check if active user already exists
#             if User.objects.filter(email=email, is_active=True).exists():
#                 return Response({'success': False, 'error': "User already exists"}, status=400)

#             if User.objects.filter(email=email,is_active=False).exists():
#                 user=User.objects.get(email=email)
#                 user.first_name=first_name
#                 user.last_name=last_name
#                 user.save()
#             else:
#                 user = User.objects.create_user(
#                     username=email,
#                     email=email,
#                     password=password,
#                     first_name=first_name,
#                     last_name=last_name,
#                     is_active=False
#                 )

#             # Generate OTP and save
#             otp = str(random.randint(100000, 999999))
#             otp_obj, _ = OTPVerification.objects.get_or_create(user=user)
#             otp_obj.otp_code = otp
#             otp_obj.save()

#             # Send OTP via email
#             send_mail(
#                 subject="Your Hello Bajar OTP Verification Code",
#                 message=f"Hello {first_name},\n\nYour OTP code is: {otp}.",
#                 from_email="hellobajar@gmail.com",
#                 recipient_list=[email],
#                 fail_silently=False
#             )

#             return Response({'success': True, 'message': 'User registered successfully. Please verify OTP sent to your email.'}, status=201)

#         except Exception as e:
#             return Response({'success': False, 'error': str(e)}, status=400)


# =========== Verify OTP =============
class VerifyOtpApiView(APIView):
    def post(self, request):
        try:
            email = request.data.get('email')
            otp_code = request.data.get('otp_code')
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                return Response({'success': False, 'error': 'User not found'}, status=400)

            if user.is_active:
                return Response({'success': False, 'error': 'User is already exists'}, status=400)

            try:
                otp_obj = OTPVerification.objects.get(user=user)
            except OTPVerification.DoesNotExist:
                return Response({'success': False, 'error': 'OTP not found. Please request a new one.'}, status=400)
            if otp_obj.otp_code != otp_code:
                return Response({'success': False, 'error': 'Invalid OTP code'}, status=400)

            user.is_active = True
            user.save()
            UserProfile.objects.create(user=user)
            UserRole.objects.create(user=user, role='customer')
            otp_obj.delete()

            return Response({'success': True, 'message': 'OTP verified successfully. Your account is now active.'}, status=200)

        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)


# ========== Forget Password Verify OTP =============
class ForgetPasswordVerifyOtpApiView(APIView):
    def post(self, request):
        try:
            email = request.data.get('email')
            otp_code = request.data.get('otp_code')
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                return Response({'success': False, 'error': 'User not found'}, status=400)

            try:
                otp_obj = OTPVerification.objects.get(user=user)
            except OTPVerification.DoesNotExist:
                return Response({'success': False, 'error': 'OTP not found. Please request a new one.'}, status=400)
            if otp_obj.otp_code != otp_code:
                return Response({'success': False, 'error': 'Invalid OTP code'}, status=400)
            
            access_token = str(RefreshToken.for_user(user).access_token)
            return Response({'success': True,'access':access_token, 'message': 'OTP verified successfully. You can now reset your password.'}, status=200)

        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)
        



# ========== Reset Password ==============
class ResetPasswordApiView(APIView):
    authentication_classes = [JWTAuthentication]
    
    def post(self, request):
        try:
            new_password = request.data.get('new_password')
            confirm_password = request.data.get('confirm_password')
            try:
                user = User.objects.get(email=request.user.email)
            except User.DoesNotExist:
                return Response({'success': False, 'error': 'User not found'}, status=400)

            if new_password != confirm_password:
                return Response({'success': False, 'error': 'Passwords do not match'}, status=400)

            user.set_password(new_password)
            user.save()

            return Response({'success': True, 'message': 'Password reset successfully'}, status=200)

        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)
    
        
# ========== Forget Password =============
class ForgetPasswordApiView(APIView):
    def post(self,request):
        try:
            email=request.data.get('email')
            try:
                user=User.objects.get(email=email,is_active=True)
            except User.DoesNotExist:
                return Response({'success':False,'error':'No account found with that email'},status=400)
            otp=str(random.randint(100000,999999))
            otp_obj,_=OTPVerification.objects.get_or_create(
                user=user    
            )
            otp_obj.otp_code=otp
            otp_obj.save()
            send_mail(
                subject="Your Password Reset OTP",
                message=f"Your OTP for password reset is {otp} .",
                from_email="hellobajar@gmail.com",
                recipient_list=[email],
                fail_silently=False
            )
            return Response({'success':True,'message':'OTP sent to your email for password reset.'},status=200)
        except Exception as e:
            return Response({'success':False,'error':str(e)},status=400)





# ====== Category API View ======
class CategoryApiView(APIView):
    def get(self, request):
        try:
            categories = Category.objects.filter(is_active=True)
            category_data = []
            for category in categories:
                category_data.append({
                    'id': category.id,
                    'name': category.name,
                    'image': category.image.url if category.image else None,
                    'subcategories': [
                        {
                            'id': subcat.id,
                            'name': subcat.name,
                        } for subcat in category.subcategories.all()
                    ]
                })
            return Response({'success': True, 'categories': category_data}, status=200)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)



    
    
# ====== Home API View ======
class HomeApiView(APIView):

    def get(self,request):
        try:
            city = request.GET.get('city', '').strip()
            categorys=Category.objects.filter(is_active=True,is_featured=True)[:10]
            
            featured_products=Product.objects.filter(is_active=True,is_featured=True)
            best_offers = Product.objects.filter(
                is_active=True,
                price__lt=F('cost_price') * 0.75  # Price less than 75% of cost price = >25% discount
            )
            if city:
                featured_products = featured_products.filter(vendor__city__iexact=city)
                best_offers = best_offers.filter(vendor__city__iexact=city)
            
            featured_products = featured_products.order_by('-created_at')[:20]
            best_offers = best_offers.order_by('-created_at')[:20]
           
            sliders=Slider.objects.filter(is_active=True).order_by('-created_at')
            category_data=[]
            featured_product_data=[]
            best_offers_product_data=[]
            slider_data=[]
            for slider in sliders:
                slider_data.append({
                    'id':slider.id,
                    'image':slider.image.url,
                })
            for category in categorys:
                category_data.append({
                    'id':category.id,
                    'name':category.name,
                    'image':category.image.url,
                })
            for product in featured_products:
                featured_product_data.append({
                    'id':product.id,
                    'name':product.name,
                    'price':product.price,
                    'cost_price':product.cost_price,
                    'in_stock':product.in_stock,
                    'category':product.category.name,
                    'main_image':product.main_image.url,
                })
            
            for product in best_offers:
                best_offers_product_data.append({
                    'id':product.id,
                    'name':product.name,
                    'price':product.price,
                    'cost_price':product.cost_price,
                    'in_stock':product.in_stock,
                    'category':product.category.name,
                    'main_image':product.main_image.url,
                })
            return Response({'success':True,'sliders':slider_data,'categories':category_data,'featured_products':featured_product_data,'best_offers_products':best_offers_product_data},status=200)
        except Exception as e:
            return Response({'success':False,'error':str(e)},status=400)



# =============== All Collections ==============
class AllCollectionsApiView(APIView):
    def get(self,request):
        city = request.GET.get('city', '').strip()
        products=Product.objects.filter(is_active=True)
        
        if city:
            products = products.filter(vendor__city__iexact=city)
        
        products = products.order_by('-created_at')
  
        product_data=[]
        for product in products:
            product_data.append({
                'id':product.id,
                'name':product.name,
                'price':product.price,
                'cost_price':product.cost_price,
                'in_stock':product.in_stock,
                'category':product.category.name if product.category else None,
                'main_image':product.main_image.url if product.main_image else None,
            })
        return Response({'success':True,'products':product_data},status=200)
    



# ============= New Arrivals =============
class NewArrivalsApiView(APIView):
    def get(self,request):
        one_month_ago=timezone.now()-timezone.timedelta(days=29)
        city = request.GET.get('city', '').strip()
        one_month_ago=timezone.now()-timezone.timedelta(days=29)
        new_arrivals=Product.objects.filter(is_active=True,created_at__gte=one_month_ago)
        
        if city:
            new_arrivals = new_arrivals.filter(vendor__city__iexact=city)
        
        new_arrivals = new_arrivals.order_by('-created_at')
        product_data=[]
        for product in new_arrivals:
            product_data.append({
                'id':product.id,
                'name':product.name,
                'price':product.price,
                'cost_price':product.cost_price,
                'in_stock':product.in_stock,
                'category':product.category.name if product.category else None,
                'main_image':product.main_image.url if product.main_image else None,
            })
        return Response({'success':True,'new_arrivals':product_data},status=200)
    



# ==========Vendor Page =============
class VendorsApiView(APIView):
    def get(self,request):
        city=  request.GET.get('city', '').strip()
        vendors=Vendor.objects.filter(is_active=True)
        if city:
            vendors = vendors.filter(city__iexact=city)
                 
    
        vendors = vendors.order_by('-created_at')
        vendor_data=[]
        for vendor in vendors:
            vendor_data.append({
                'id':vendor.id,
                'name':vendor.shop_name,
                'banner':vendor.shop_banner.url if vendor.shop_banner else None,
                'logo':vendor.shop_logo.url if vendor.shop_logo else None,
                'description':vendor.description,
            })
        return Response({'success':True,'vendors':vendor_data},status=200)
    
    

class VendorProductsDetails(APIView):
    def get(self,request,vendor_id):
        try:
            vendor=get_object_or_404(Vendor,id=vendor_id)
            products=Product.objects.filter(vendor=vendor)
            product_data=[]
            for product in products:
                product_data.append({
                    'id':product.id,
                    'name':product.name,
                    'price':product.price,
                    'cost_price':product.cost_price,
                    'in_stock':product.in_stock,
                    'category':product.category.name if product.category else None,
                    'main_image':product.main_image.url if product.main_image else None,
                })
            return Response({'success':True,'vendor':vendor.shop_name,'products':product_data},status=200)
        except Exception as e:
            return Response({'success':False,'error':str(e)},status=400)
        
        
# ========== Filter Product Category  Brand  ,Price =============
class FilterProductsApiView(APIView):
    def get(self, request):
        try:
            city = request.GET.get('city', '').strip()
            category_name = request.GET.get('category_name', '')  
            brand_name = request.GET.get('brand_name', '')        
            min_price = request.GET.get('min_price', None)
            max_price = request.GET.get('max_price', None)

            products = Product.objects.all()
            
            if city:
                products = products.filter(vendor__city__iexact=city)
            
            if category_name:
                products = products.filter(category__name__icontains=category_name)

            if brand_name:
                products = products.filter(brand__name__icontains=brand_name)

            if min_price is not None:
                products = products.filter(price__gte=float(min_price))

            if max_price is not None:
                products = products.filter(price__lte=float(max_price))

            product_data = []
            for product in products:
                product_data.append({
                    'id': product.id,
                    'name': product.name,
                    'price': product.price,
                    'cost_price': product.cost_price,
                    'in_stock': product.in_stock,
                    'category': product.category.name if product.category else None,
                    'main_image': product.main_image.url if product.main_image else None,
                })

            return Response({'success': True, 'products': product_data}, status=200)

        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)

from django.db.models import Q

# # ========== Search Products =============
class SearchProductsApiView(APIView):
    def get(self, request):
        try:
            query = request.GET.get('query', '').strip()
            city = request.GET.get('city', '').strip()

            filters = Q()

            if query:
                filters |= Q(name__icontains=query)
                filters |= Q(description__icontains=query)
                filters |= Q(brand__name__icontains=query)

                # if query is number → search by price
                if query.isdigit():
                    filters |= Q(price=query)

            products = Product.objects.filter(filters).distinct()

            if city:
                products = products.filter(vendor__city__iexact=city)

            product_data = []
            for product in products:
                product_data.append({
                    'id': product.id,
                    'name': product.name,
                    'price': product.price,
                    'cost_price': product.cost_price,
                    'in_stock': product.in_stock,
                    'category': product.category.name if product.category else None,
                    'brand': product.brand.name if product.brand else None,
                    'main_image': product.main_image.url if product.main_image else None,
                })

            return Response(
                {'success': True, 'products': product_data},
                status=200
            )

        except Exception as e:
            return Response(
                {'success': False, 'error': str(e)},
                status=400
            )
# ============ Product Details =============
class ProductDetailsApiView(APIView):
    def get(self, request, id):
        try:

            product = get_object_or_404(Product, pk=id)
            
            product_data = {
                'id': product.id,
                'name': product.name,
                'main_image':product.main_image,
                'description': clean_ckeditor_text(product.description),
                'price': product.price,
                'brand': product.brand.name if product.brand else None,
                'cost_price': product.cost_price,
                'in_stock': product.in_stock,
                'category': product.category.name if product.category else None,
                'main_image': product.main_image.url if product.main_image else None,
                'shipping_cost':product.shipping_cost,
                'estimated_delivery_days':product.estimated_delivery_days,
                'vendor':product.vendor.shop_name if product.vendor else None,
                
            }

            # Get product gallery images
            images = ProductImage.objects.filter(product=product)
            product_data['gallery'] = [img.image.url for img in images if img.image]

            # Get product variants
            variants = ProductVariant.objects.filter(product=product)
            variant_list = []
            for v in variants:
                variant_list.append({
                    'id': v.id,
                    'variant_type': v.get_variant_type_display(),  # shows "Size", "Color", etc.
                    'name': v.name,
                    'price_adjustment': v.price_adjustment,
                })
            product_data['variants'] = variant_list
            return Response({'success': True, 'product': product_data}, status=200)

        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)


# ============ Category Products =============
class CategoryProductsApiView(APIView):
    def get(self,request,category_id):
        try:
            city = request.GET.get('city', '').strip()
            category=get_object_or_404(Category,id=category_id)
            products=Product.objects.filter(category=category)
            
            if city:
                products = products.filter(vendor__city__iexact=city)
            
            product_data=[]
            for product in products:
                product_data.append({
                    'id':product.id,
                    'name':product.name,
                    'price':product.price,
                    'cost_price':product.cost_price,
                    'in_stock':product.in_stock,
                    'category':product.category.name,
                    'main_image':product.main_image.url,
                })
            return Response({'success':True,'featured_category':category.name,'products':product_data},status=200)
        except Exception as e:
            return Response({'success':False,'error':str(e)},status=400)

# class SubCategoryProductsApiView(APIView):
#     def get(self,request,subcategory_id):
#         try:
#             city = request.GET.get('city', '').strip()
#             subcategory=get_object_or_404(SubCategory,id=subcategory_id)
#             products=Product.objects.filter(subcategory=subcategory)
            
#             if city:
#                 products = products.filter(vendor__city__iexact=city)
#             product_data=[]
#             for product in products:
#                 product_data.append({
#                     'id':product.id,
#                     'name':product.name,
#                     'price':product.price,
#                     'cost_price':product.cost_price,
#                     'in_stock':product.in_stock,
#                     'category':product.category.name,
#                     'main_image':product.main_image.url if product.main_image else None,
#                 })
#             return Response({'success':True,'subcategory':subcategory.name,'products':product_data},status=200)
#         except Exception as e:
#             return Response({'success':False,'error':str(e)},status=400)
        
        
    

# ========== Add to Cart =============
class AddToCartApiView(APIView):

    authentication_classes=[JWTAuthentication]
    
    def post(self,request):
        try:
            print(request.data)
            user=request.user
            print(user)
            product_id=request.data.get('product_id')
            quantity=request.data.get('quantity',1)
            product=get_object_or_404(Product,id=product_id)
            if not product.in_stock:
                return Response({'success':False,'error':'Product is out of stock'},status=400)
            cart_item,created=Cart.objects.get_or_create(user=user,product=product)
            if not created:
                cart_item.quantity+=quantity
            else:
                cart_item.quantity=quantity
            cart_item.save()
            return Response({'success':True,'message':'Product added to cart successfully.'},status=200)
        except Exception as e:
            return Response({'success':False,'error':str(e)},status=400)
        
        
        

# ========== View Cart =============
class ViewCartApiView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    
    def get(self, request):
        try:
            user = request.user
            cart_items = Cart.objects.filter(user=user).select_related('menu_item', 'menu_item__restaurant')
            cart_data = []

            # Group items by restaurant
            restaurant_groups = {}
            for item in cart_items:
                restaurant = item.menu_item.restaurant
                if restaurant not in restaurant_groups:
                    restaurant_groups[restaurant] = []
                restaurant_groups[restaurant].append(item)

            # Calculate total delivery: max per restaurant, then sum
            total_delivery = 0
            for restaurant, items in restaurant_groups.items():
                # Use delivery_fee or similar field from restaurant or menu_item
                delivery_fee = getattr(restaurant, 'delivery_fee', 0) or 0
                total_delivery += delivery_fee

            for item in cart_items:
                delivery_fee = getattr(item.menu_item.restaurant, 'delivery_fee', 0) or 0
                cart_data.append({
                    'id': item.id,
                    'menu_item_id': item.menu_item.id,
                    'menu_item_name': item.menu_item.name,
                    'image': item.menu_item.image.url if item.menu_item.image else None,
                    'quantity': item.quantity,
                    'price': float(item.menu_item.price),
                    'total_price': float(item.menu_item.price * item.quantity),
                    'delivery_fee': float(delivery_fee)
                })
            return Response({'success': True, 'cart_items': cart_data, 'total_delivery': float(total_delivery)}, status=200)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)
        
        
        
 
# ========== Update Cart Item =============
class UpdateCartItemApiView(APIView):
    permission_classes=[IsAuthenticated]
    authentication_classes=[JWTAuthentication]
    
    def post(self,request):
        try:
            user=request.user
            cart_item_id=request.data.get('cart_item_id')
            cart_item=get_object_or_404(Cart,id=cart_item_id,user=user)
            quantity=request.data.get('quantity',1)
            
            if cart_item.menu_item.in_stock < quantity:
                return Response({'success':False,'error':'Requested quantity exceeds available stock.'},status=400)
            
            cart_item.quantity=quantity
            cart_item.save()
            return Response({'success':True,'message':'Cart item updated successfully.'},status=200)
        except Exception as e:
            return Response({'success':False,'error':str(e)},status=400)
        
        
# ========== Remove from Cart =============
class RemoveFromCartApiView(APIView):
    permission_classes=[IsAuthenticated]
    authentication_classes=[JWTAuthentication]
    
    def post(self,request):
        try:
            user=request.user
            cart_item_id=request.data.get('cart_item_id')
            cart_item=get_object_or_404(Cart,id=cart_item_id,user=user)
            cart_item.delete()
            return Response({'success':True,'message':'Cart item removed successfully.'},status=200)
        except Exception as e:
            return Response({'success':False,'error':str(e)},status=400)       
    


# ============= Users Profile API View =============
class CustomerProfileApiView(APIView):
    permission_classes=[IsAuthenticated]
    authentication_classes=[JWTAuthentication]
    
    def get(self,request):
        try:
            user=request.user
            profile=user.profile
            profile_data={
                'first_name':user.first_name,
                'last_name':user.last_name,
                'email':user.email,
                'phone':profile.phone,
                'gender':profile.gender,   
                'avatar':profile.avatar.url if profile.avatar else None,
                'address':profile.address,
                'city':profile.city,
            }
            return Response({'success':True,'profile':profile_data},status=200)
        except Exception as e:
            return Response({'success':False,'error':str(e)},status=400)

class EditCustomerProfileApiView(APIView):
    permission_classes=[IsAuthenticated]
    authentication_classes=[JWTAuthentication]
    
    def post(self,request):
        try:
            user=request.user
            profile=user.profile
            user.first_name=request.data.get('first_name',user.first_name)
            user.last_name=request.data.get('last_name',user.last_name)
            user.email=request.data.get('email',user.email)
            profile.phone=request.data.get('phone',profile.phone)
            if 'avatar' in request.FILES:  
                profile.avatar = request.FILES['avatar']
            
            profile .gender=request.data.get('gender',profile.gender)
            profile.address=request.data.get('address',profile.address) 
            profile.city=request.data.get('city',profile.city)
            user.save()
            profile.save()
            return Response({'success':True,'message':'Profile updated successfully.'},status=200)
        except Exception as e:
            return Response({'success':False,'error':str(e)},status=400)
        
  
# ============= Order History API View =============
class CustomerOrderHistoryApiView(APIView):
    permission_classes=[IsAuthenticated]
    authentication_classes=[JWTAuthentication]
    
    def get(self,request):
        try:
            user=request.user
            orders=Order.objects.filter(user=user).order_by('status','-created_at')
            order_data=[]
            for order in orders:
                order_data.append({
                    'id':order.id,
                    'products':[{
                        'product_name':item.menu_item.name,
                        'main_image':item.menu_item.image.url if item.menu_item.image else None,
                        'quantity':item.quantity,
                        'price':item.price,
                    } for item in OrderItem.objects.filter(order=order)],
                    'order_number':order.order_number,
                    'total_amount':order.total,
                    'status':order.status,
                    'created_at':order.created_at,
                })
            return Response({'success':True,'orders':order_data},status=200)
        except Exception as e:
            return Response({'success':False,'error':str(e)},status=400)    



# ============= Order Details API View =============
class CustomerOrderDetailsApiView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request, order_id):
        try:
            user = request.user
            order = get_object_or_404(Order, id=order_id, user=user)
            
            order_data = {
                'id': order.id,
                'products': [
                    {
                        'product_name': item.menu_item.name,
                        'main_image': item.menu_item.image.url if item.menu_item.image else None,
                        'quantity': item.quantity,
                        'price': item.price,
                        'shop_name': item.menu_item.restaurant.restaurant_name if item.menu_item.restaurant else None,
                    } 
                    for item in order.items.all() 
                ],
                
                'order_number': order.order_number,
                'subtotal': order.subtotal,
                'shipping_cost': order.shipping_cost,
                'shipping_full_name': order.full_name,
                'shipping_phone': order.phone,
                'shipping_address': order.address,
                'shiiping_city': order.city,
                'shipping_province': order.province,
                'shipping_email': order.email,
                'shipping_postal_code': order.postal_code,
                'discount': order.discount,
                'tax_percentage': order.tax_percentage,
                'tax_amount': order.tax_amount,
                'total_amount': order.total,
                'estimated_delivery_date': order.estimated_delivery_date,
                'status': order.status,
                'created_at': order.created_at,
            }
            return Response({'success': True, 'order': order_data}, status=200)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)
      

# ============= Change Password API View =============
class ChangePasswordApiView(APIView):
    permission_classes=[IsAuthenticated]
    authentication_classes=[JWTAuthentication]
    
    def post(self,request):
        try:
            user=request.user
            current_password=request.data.get('current_password')
            new_password=request.data.get('new_password')
            confirm_password=request.data.get('confirm_password')
            if not user.check_password(current_password):
                return Response({'success':False,'error':'Current password is incorrect.'},status=400)
            if new_password != confirm_password:
                return Response({'success':False,'error':'New passwords do not match.'},status=400)
            user.set_password(new_password)
            user.save()
            return Response({'success':True,'message':'Password changed successfully.'},status=200)
        except Exception as e:
            return Response({'success':False,'error':str(e)},status=400)


# ============= Checkout API View =============


class CheckoutApiView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    
    def post(self, request):
        user = request.user
        cart_items = Cart.objects.filter(user=user).select_related('menu_item', 'menu_item__restaurant')
        if not cart_items.exists():
            return Response({'success': False, 'error': 'Cart is empty.'}, status=400)
        
        full_name = request.data.get('full_name')
        phone = request.data.get('phone')
        email = request.data.get('email')
        address = request.data.get('address')
        city = request.data.get('city')
        province = request.data.get('province')
        payment_method = request.data.get('payment_method', 'cod')
        coupon_code = request.data.get('coupon_code')
        
        subtotal = sum(item.get_total_price() for item in cart_items)
        
        # Calculate delivery fee per restaurant
        restaurant_groups = {}
        for item in cart_items:
            restaurant = item.menu_item.restaurant
            if restaurant not in restaurant_groups:
                restaurant_groups[restaurant] = []
            restaurant_groups[restaurant].append(item)
        
        total_delivery_fee = Decimal('0.00')
        for restaurant, items in restaurant_groups.items():
            delivery_fee = getattr(restaurant, 'delivery_fee', Decimal('0.00')) or Decimal('0.00')
            total_delivery_fee += delivery_fee
        
        discount = Decimal('0.00')
        tax_amount = Decimal('0.00')
        coupon = None
        if coupon_code:
            try:
                coupon = Coupon.objects.get(code=coupon_code)
                is_valid, msg = coupon.is_valid(user=user, cart_items=cart_items)
                if is_valid:
                    discount = coupon.get_discount_amount(subtotal)
                else:
                    return Response({'success': False, 'error': msg}, status=400)
            except Coupon.DoesNotExist:
                return Response({'success': False, 'error': 'Invalid coupon code.'}, status=400)

        tax_rate = TaxRate.objects.first()
        if tax_rate:
            tax_amount = ((subtotal + total_delivery_fee) * tax_rate.tax / 100).quantize(Decimal('0.01'))

        total = subtotal + total_delivery_fee - discount + tax_amount

        try:
            with transaction.atomic():
                order = Order.objects.create(
                    user=user, full_name=full_name, phone=phone, email=email,
                    address=address, city=city, province=province,
                    subtotal=subtotal, shipping_cost=total_delivery_fee,
                    discount=discount, tax_amount=tax_amount, total=total,
                    payment_method=payment_method, coupon=coupon
                )
                
                for item in cart_items:
                    order_item = OrderItem.objects.create(
                        order=order,
                        menu_item=item.menu_item,
                        quantity=item.quantity,
                        price=item.get_item_price()
                    )
                    # If you have options/variants, set them here
                    # order_item.options.set(item.options.all())
                    item.menu_item.in_stock = F('in_stock') - item.quantity
                    item.menu_item.save()
                
                if coupon:
                    CouponUsage.objects.create(user=user, coupon=coupon, order=order)
                    coupon.used_count += 1
                    coupon.save()
                
                Notification.objects.create(
                    user=user,
                    notification_type='order',
                    title=f"Order {order.order_number} Placed",
                    message=f"Your order {order.order_number} has been placed successfully."
                )
                
                cart_items.delete()
            
            return Response({'success': True, 'message': 'Order placed successfully.', 'order_id': order.order_number}, status=201)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)
        
        

# ============= Product Reviews API View =============
class ProductReviewsApiView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request, product_id):
        try:
            reviews = Review.objects.filter(product_id=product_id).order_by('-created_at')
            review_data = [{
                'id': r.id,
                'user': f"{r.user.first_name} {r.user.last_name}",
                'rating': r.rating,
                'comment': r.comment,
                'created_at': r.created_at.strftime("%Y-%m-%d %H:%M:%S")
            } for r in reviews]
            
            return Response({'success': True, 'reviews': review_data}, status=200)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)

    def post(self, request, product_id):
        try:
            user = request.user
            rating = int(request.data.get('rating'))
            comment = request.data.get('comment', '')

            if rating < 1 or rating > 5:
                return Response({'success': False, 'error': 'Rating must be between 1 and 5'}, status=400)

            review, created = Review.objects.update_or_create(
                user=user,
                product_id=product_id,
                defaults={'rating': rating, 'comment': comment}
            )

            return Response({'success': True, 'message': 'Review submitted successfully.'}, status=201)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)
        
        
        

# ============= Coupon Verify API View =============
class CouponVerifyApiView(APIView):
    permission_classes=[IsAuthenticated]
    authentication_classes=[JWTAuthentication]
    
    def post(self, request):
        try:
            code = request.data.get('code')
            if not code:
                 return Response({'success':False, 'error':'Coupon code is required'}, status=400)
            
            try:
                coupon = Coupon.objects.get(code=code)
            except Coupon.DoesNotExist:
                return Response({'success':False, 'error':'Invalid coupon code'}, status=400)
            
            user = request.user
            cart_items = Cart.objects.filter(user=user)
            
            is_valid, message = coupon.is_valid(user=user, cart_items=cart_items)
            
            if is_valid:
                # Calculate potential discount
                subtotal = sum(item.get_total_price() for item in cart_items)
                discount = coupon.get_discount_amount(subtotal)
                return Response({
                    'success':True, 
                    'message': 'Coupon applied successfully',
                    'discount_amount': discount,
                    'code': code
                }, status=200)
            else:
                return Response({'success':False, 'error': message}, status=400)
                
        except Exception as e:
            return Response({'success':False, 'error':str(e)}, status=400)


# ============= Newsletter API View =============
class NewsletterApiView(APIView):
    def post(self, request):
        try:
            email = request.data.get('email')
            if not email:
                return Response({'success':False, 'error':'Email is required'}, status=400)
            
            if Newsletter.objects.filter(email=email).exists():
                return Response({'success':False, 'error':'Email already subscribed'}, status=400)
            
            Newsletter.objects.create(email=email)
            return Response({'success':True, 'message':'Subscribed successfully'}, status=201)
        except Exception as e:
            return Response({'success':False, 'error':str(e)}, status=400)


# ============= Contact API View =============
class ContactApiView(APIView):
    def post(self, request):
        try:
            name = request.data.get('name')
            email = request.data.get('email')
            subject = request.data.get('subject')
            message = request.data.get('message')
            
            if not all([name, email, message]):
                return Response({'success':False, 'error':'Name, email and message are required'}, status=400)
            
            Contact.objects.create(
                name=name,
                email=email,
                subject=subject,
                message=message
            )
            return Response({'success':True, 'message':'Message sent successfully'}, status=201)
        except Exception as e:
            return Response({'success':False, 'error':str(e)}, status=400)


# ============= Notification API View =============
class NotificationApiView(APIView):
    permission_classes=[IsAuthenticated]
    authentication_classes=[JWTAuthentication]
    
    def get(self, request):
        try:
            notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
            data = []
            for n in notifications:
                data.append({
                    'id': n.id,
                    'type': n.notification_type,
                    'title': n.title,
                    'message': n.message,
                    'link': n.link,
                    'is_read': n.is_read,
                    'created_at': n.created_at
                })
            return Response({'success':True, 'notifications': data}, status=200)
        except Exception as e:
            return Response({'success':False, 'error':str(e)}, status=400)




# ================================================================
#     DELIVERY PERSON API - Mobile App
# ================================================================


class DeliveryLoginApiView(APIView):
    def post(self,request):
        try:
            email=request.data.get('email')
            password = request.data.get('password')

            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                return Response({'success':False, 'error':'Invalid email or password'},status=400)
            
            if not user.check_password(password):
                return Response({'success':False,'error': 'Invalid email or password'},status=400)
            
            try:
                delivery_person = DeliveryPerson.objects.get(user=user)
            except DeliveryPerson.DoesNotExist:
                return Response({'success':False , 'error':'You are not a delivery person'},status=400)
            
            if not delivery_person.is_active:
                return Response({'success':False, 'error':'Your account is inactive'},status=400)
            
            refresh = RefreshToken.for_user(user)   

            return Response({
                'success': True,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'delivery_person': {
                    'id': delivery_person.id,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'email': user.email,
                    'phone': delivery_person.phone,
                    'address': delivery_person.address,
                    'is_active': delivery_person.is_active,
                }
            }, status=200)
        

        except Exception as e:
            return Response({'success':False, 'error': str(e)}, status=400)


# ============= Delivery Person Logout =============
class DeliveryLogoutApiView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if not refresh_token:
                return Response({'success': False, 'error': 'Refresh token required'}, status=400)
            
            token = RefreshToken(refresh_token)
            token.blacklist()
            
            return Response({'success': True, 'message': 'Logout successful'}, status=200)
        
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)


# ============= Get Delivery Person Profile =============
class DeliveryProfileApiView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    
    def get(self, request):
        try:
            user = request.user
            delivery_person = DeliveryPerson.objects.get(user=user)
            
            profile_data = {
                'id': delivery_person.id,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'email': user.email,
                'phone': delivery_person.phone,
                'address': delivery_person.address,
                'is_active': delivery_person.is_active,
            }
            
            return Response({'success': True, 'profile': profile_data}, status=200)
        
        except DeliveryPerson.DoesNotExist:
            return Response({'success': False, 'error': 'Delivery person profile not found'}, status=404)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)


# ============= Update Delivery Person Profile =============
class UpdateDeliveryProfileApiView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    
    def post(self, request):
        try:
            user = request.user
            delivery_person = DeliveryPerson.objects.get(user=user)
            
            # Update user fields
            user.first_name = request.data.get('first_name', user.first_name)
            user.last_name = request.data.get('last_name', user.last_name)
            user.save()
            
            # Update delivery person fields
            delivery_person.phone = request.data.get('phone', delivery_person.phone)
            delivery_person.address = request.data.get('address', delivery_person.address)
            delivery_person.save()
            
            return Response({
                'success': True,
                'message': 'Profile updated successfully',
                'profile': {
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'phone': delivery_person.phone,
                    'address': delivery_person.address,
                }
            }, status=200)
        
        except DeliveryPerson.DoesNotExist:
            return Response({'success': False, 'error': 'Delivery person profile not found'}, status=404)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)


# ============= List Delivery Assignments =============
class DeliveryAssignmentsListApiView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    
    def get(self, request):
        try:
            user = request.user
            delivery_person = DeliveryPerson.objects.get(user=user)
            
            assignments = DeliveryAssignment.objects.filter(
                delivery_person=delivery_person
            ).order_by('-assigned_at')
            
            assignments_data = []
            for assignment in assignments:
                assignments_data.append({
                    'id': assignment.id,
                    'order_number': assignment.order.order_number,
                    'customer_name': assignment.order.full_name,
                    'customer_phone': assignment.order.phone,
                    'address': assignment.order.address,
                    'total': str(assignment.order.total),
                    'status': assignment.status,
                    'assigned_at': assignment.assigned_at.strftime('%Y-%m-%d %H:%M') if assignment.assigned_at else None,
                })
            
            return Response({
                'success': True,
                'assignments': assignments_data
            }, status=200)
        
        except DeliveryPerson.DoesNotExist:
            return Response({'success': False, 'error': 'Delivery person not found'}, status=404)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)


# ============= Get Assignment Details =============
class DeliveryAssignmentDetailApiView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    
    def get(self, request, assignment_id):
        try:
            user = request.user
            delivery_person = DeliveryPerson.objects.get(user=user)
            
            assignment = DeliveryAssignment.objects.get(
                id=assignment_id,
                delivery_person=delivery_person
            )
            
            assignment_data = {
                'id': assignment.id,
                'order_number': assignment.order.order_number,
                'customer_name': assignment.order.full_name,
                'customer_phone': assignment.order.phone,
                'customer_email': assignment.order.email,
                'address': assignment.order.address,
                'total': str(assignment.order.total),
                'status': assignment.status,
                'notes': assignment.notes or '',
                'assigned_at': assignment.assigned_at.strftime('%Y-%m-%d %H:%M') if assignment.assigned_at else None,
                'picked_up_at': assignment.picked_up_at.strftime('%Y-%m-%d %H:%M') if assignment.picked_up_at else None,
                'in_transit_at': assignment.in_transit_at.strftime('%Y-%m-%d %H:%M') if assignment.in_transit_at else None,
                'delivered_at': assignment.delivered_at.strftime('%Y-%m-%d %H:%M') if assignment.delivered_at else None,
            }
            
            return Response({
                'success': True,
                'assignment': assignment_data
            }, status=200)
        
        except DeliveryPerson.DoesNotExist:
            return Response({'success': False, 'error': 'Delivery person not found'}, status=404)
        except DeliveryAssignment.DoesNotExist:
            return Response({'success': False, 'error': 'Assignment not found'}, status=404)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)


# ============= Update Assignment Status =============
class UpdateAssignmentStatusApiView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    
    def post(self, request, assignment_id):
        try:
            user = request.user
            delivery_person = DeliveryPerson.objects.get(user=user)
            
            assignment = DeliveryAssignment.objects.get(
                id=assignment_id,
                delivery_person=delivery_person
            )
            
            new_status = request.data.get('status')
            notes = request.data.get('notes', '')
            
            # Validate status
            valid_statuses = ['assigned', 'picked_up', 'in_transit', 'delivered', 'failed']
            if new_status not in valid_statuses:
                return Response({
                    'success': False,
                    'error': f'Invalid status. Must be one of: {", ".join(valid_statuses)}'
                }, status=400)
            
            # Update assignment
            assignment.status = new_status
            if notes:
                assignment.notes = notes
            
            # Update timestamps
            if new_status == 'picked_up' and not assignment.picked_up_at:
                assignment.picked_up_at = timezone.now()
            elif new_status == 'in_transit' and not assignment.in_transit_at:
                assignment.in_transit_at = timezone.now()
            elif new_status == 'delivered' and not assignment.delivered_at:
                assignment.delivered_at = timezone.now()
            
            assignment.save()
            
            return Response({
                'success': True,
                'message': f'Assignment status updated to {new_status}',
                'assignment': {
                    'id': assignment.id,
                    'status': assignment.status,
                    'updated_at': timezone.now().strftime('%Y-%m-%d %H:%M'),
                }
            }, status=200)
        
        except DeliveryPerson.DoesNotExist:
            return Response({'success': False, 'error': 'Delivery person not found'}, status=404)
        except DeliveryAssignment.DoesNotExist:
            return Response({'success': False, 'error': 'Assignment not found'}, status=404)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)


# ============= Upload Delivery Photo =============
class UploadDeliveryPhotoApiView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    
    def post(self, request, assignment_id):
        try:
            user = request.user
            delivery_person = DeliveryPerson.objects.get(user=user)
            
            assignment = DeliveryAssignment.objects.get(
                id=assignment_id,
                delivery_person=delivery_person
            )
            
            if 'photo' not in request.FILES:
                return Response({'success': False, 'error': 'Photo file required'}, status=400)
            
            photo = request.FILES['photo']
            assignment.delivery_photo = photo
            assignment.save()
            
            return Response({
                'success': True,
                'message': 'Delivery photo uploaded successfully',
                'photo_url': assignment.delivery_photo.url
            }, status=200)
        
        except DeliveryPerson.DoesNotExist:
            return Response({'success': False, 'error': 'Delivery person not found'}, status=404)
        except DeliveryAssignment.DoesNotExist:
            return Response({'success': False, 'error': 'Assignment not found'}, status=404)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)


# ============= Delivery Dashboard Stats =============
class DeliveryDashboardApiView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    
    def get(self, request):
        try:
            user = request.user
            delivery_person = DeliveryPerson.objects.get(user=user)
            
            assignments = DeliveryAssignment.objects.filter(delivery_person=delivery_person)
            
            stats = {
                'total_assignments': assignments.count(),
                'assigned': assignments.filter(status='assigned').count(),
                'picked_up': assignments.filter(status='picked_up').count(),
                'in_transit': assignments.filter(status='in_transit').count(),
                'delivered': assignments.filter(status='delivered').count(),
                'failed': assignments.filter(status='failed').count(),
            }
            
            return Response({
                'success': True,
                'stats': stats
            }, status=200)
        
        except DeliveryPerson.DoesNotExist:
            return Response({'success': False, 'error': 'Delivery person not found'}, status=404)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)
        






# ================================================================
#     RESTAURANT & FOOD DELIVERY API 
# ================================================================

# ============= List All Restaurants =============
class RestaurantListApiView(APIView):
    """Get list of all active restaurants with basic info"""
    def get(self, request):
        try:
            city = request.GET.get('city', '').strip()
            cuisine = request.GET.get('cuisine', '').strip()
            search = request.GET.get('search', '').strip()
            
            restaurants = Restaurant.objects.filter(is_active=True, is_open=True)
            
            if city:
                restaurants = restaurants.filter(city__iexact=city)
            
            if search:
                restaurants = restaurants.filter(
                    restaurant_name__icontains=search
                ) | restaurants.filter(
                    description__icontains=search
                )
            
            if cuisine:
                restaurants = restaurants.filter(cuisines__icontains=cuisine)
            
            restaurants = restaurants.order_by('-rating', '-created_at')
            
            restaurant_data = []
            for restaurant in restaurants:
                restaurant_data.append({
                    'id': restaurant.id,
                    'slug': restaurant.slug,
                    'name': restaurant.restaurant_name,
                    'logo': restaurant.logo.url if restaurant.logo else None,
                    'banner': restaurant.banner.url if restaurant.banner else None,
                    'cuisines': restaurant.cuisines,
                    'city': restaurant.city,
                    'rating': float(restaurant.rating),
                    'avg_prep_time': restaurant.avg_prep_time,
                    'delivery_fee': float(restaurant.delivery_fee),
                    'min_order_value': float(restaurant.min_order_value),
                    'is_open': restaurant.is_open,
                    'menu_count': restaurant.menu_items.filter(is_available=True).count(),
                })
            
            return Response({'success': True, 'restaurants': restaurant_data}, status=200)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)


# ============= Restaurant Details =============
class RestaurantDetailsApiView(APIView):
    """Get full restaurant details by ID or slug"""
    def get(self, request, restaurant_id):
        try:
            restaurant = get_object_or_404(Restaurant, id=restaurant_id, is_active=True)
            
            # Get all reviews
            reviews_count = restaurant.reviews.count()
            average_rating = restaurant.get_average_rating()
            
            # Get menu sections count
            sections_count = restaurant.menu_sections.filter(is_active=True).count()
            items_count = restaurant.menu_items.filter(is_available=True).count()
            
            restaurant_data = {
                'id': restaurant.id,
                'slug': restaurant.slug,
                'name': restaurant.restaurant_name,
                'logo': restaurant.logo.url if restaurant.logo else None,
                'banner': restaurant.banner.url if restaurant.banner else None,
                'description': clean_ckeditor_text(restaurant.description),
                'cuisines': restaurant.cuisines,
                'city': restaurant.city,
                'province': restaurant.get_province_display(),
                'phone': restaurant.phone,
                'address': restaurant.address,
                'rating': float(restaurant.rating),
                'average_rating': float(average_rating),
                'reviews_count': reviews_count,
                'avg_prep_time': restaurant.avg_prep_time,
                'delivery_fee': float(restaurant.delivery_fee),
                'min_order_value': float(restaurant.min_order_value),
                'is_open': restaurant.is_open,
                'menu_sections_count': sections_count,
                'menu_items_count': items_count,
                'created_at': restaurant.created_at.strftime('%Y-%m-%d %H:%M'),
            }
            
            return Response({'success': True, 'restaurant': restaurant_data}, status=200)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)


# ============= Restaurant Menu Items (Grouped by Section) =============
class RestaurantMenuApiView(APIView):
    """Get all menu items for restaurant grouped by sections"""
    def get(self, request, restaurant_id):
        try:
            restaurant = get_object_or_404(Restaurant, id=restaurant_id, is_active=True)
            
            # Get all sections with their items
            sections = restaurant.menu_sections.filter(is_active=True).order_by('order')
            
            menu_data = []
            for section in sections:
                # Get items in this section
                items = section.menu_items.filter(is_available=True).order_by('-created_at')
                
                if items.exists():  # Only include sections with items
                    items_data = []
                    for item in items:
                        items_data.append({
                            'id': item.id,
                            'name': item.name,
                            'price': float(item.price),
                            'description': clean_ckeditor_text(item.description)[:100],  # Truncate
                            'image': item.image.url if item.image else None,
                            'is_vegetarian': item.is_vegetarian,
                            'prep_time': item.prep_time,
                            'is_available': item.is_available,
                            'average_rating': float(item.average_rating),
                            'reviews_count': item.reviews.count(),
                        })
                    
                    menu_data.append({
                        'section_id': section.id,
                        'section_name': section.name,
                        'section_description': section.description,
                        'items': items_data,
                    })
            
            return Response({
                'success': True,
                'restaurant_id': restaurant.id,
                'restaurant_name': restaurant.restaurant_name,
                'menu': menu_data
            }, status=200)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)


# ============= Menu Item Details =============
class MenuItemDetailsApiView(APIView):
    """Get full details of a single menu item"""
    def get(self, request, menu_item_id):
        try:
            menu_item = get_object_or_404(MenuItem, id=menu_item_id, is_available=True)
            
            # Get all images
            images = [img.image.url for img in menu_item.images.all().order_by('order')]
            
            # Get dietary tags
            tags = [tag.name for tag in menu_item.dietary_tags.all()]
            
            # Get reviews
            reviews_data = []
            for review in menu_item.reviews.all().order_by('-created_at')[:5]:  # Last 5 reviews
                reviews_data.append({
                    'user': f"{review.user.first_name} {review.user.last_name}",
                    'rating': review.rating,
                    'comment': review.comment,
                    'created_at': review.created_at.strftime('%Y-%m-%d %H:%M'),
                })
            
            menu_item_data = {
                'id': menu_item.id,
                'name': menu_item.name,
                'slug': menu_item.slug,
                'price': float(menu_item.price),
                'cost_price': float(menu_item.cost_price) if menu_item.cost_price else None,
                'description': clean_ckeditor_text(menu_item.description),
                'section_id': menu_item.section.id if menu_item.section else None,
                'section_name': menu_item.section.name if menu_item.section else None,
                'image': menu_item.image.url if menu_item.image else None,
                'gallery_images': images,
                'is_vegetarian': menu_item.is_vegetarian,
                'prep_time': menu_item.prep_time,
                'dietary_tags': tags,
                'is_available': menu_item.is_available,
                'average_rating': float(menu_item.average_rating),
                'reviews_count': menu_item.reviews.count(),
                'recent_reviews': reviews_data,
                'restaurant_id': menu_item.restaurant.id,
                'restaurant_name': menu_item.restaurant.restaurant_name,
                'created_at': menu_item.created_at.strftime('%Y-%m-%d %H:%M'),
            }
            
            return Response({'success': True, 'menu_item': menu_item_data}, status=200)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=400)


# ============= Add Menu Item to Food Cart =============
class AddMenuItemToCartApiView(APIView):
    """Add a menu item to user's food cart"""
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            user = request.user
            menu_item_id = request.data.get('menu_item_id')
            quantity = int(request.data.get('quantity', 1))
            
            if not menu_item_id or quantity < 1:
                return Response({
                    'success': False,
                    'error': 'Invalid menu_item_id or quantity'
                }, status=400)
            
            menu_item = get_object_or_404(MenuItem, id=menu_item_id, is_available=True)
            
            # Check if item already in cart
            cart_item = Cart.objects.filter(user=user, menu_item=menu_item).first()
            
            if cart_item:
                # Update quantity
                cart_item.quantity += quantity
                cart_item.save()
            else:
                # Create new cart item
                cart_item = Cart.objects.create(
                    user=user,
                    menu_item=menu_item,
                    quantity=quantity
                )
            
            # Get updated cart summary
            cart_items = Cart.objects.filter(user=user)
            total_items = cart_items.count()
            total_quantity = sum(item.quantity for item in cart_items)
            
            return Response({
                'success': True,
                'message': f'{menu_item.name} added to cart',
                'menu_item': {
                    'id': menu_item.id,
                    'name': menu_item.name,
                    'price': float(menu_item.price),
                    'quantity': cart_item.quantity,
                    'subtotal': float(menu_item.price * cart_item.quantity),
                },
                'cart_summary': {
                    'total_items': total_items,
                    'total_quantity': total_quantity,
                }
            }, status=201)
        
        except MenuItem.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Menu item not found or not available'
            }, status=404)
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=400)









# ============= Login via E-commerce Token =============
import jwt
from django.contrib.auth import login
@csrf_exempt
@api_view(['POST'])
def login_via_ecommerce_token(request):
    
    """
    Auto-login user from E-commerce JWT token.
    Expects: { "token": "<jwt>" }
    """
    token = request.data.get('token')
    if not token:
        return Response({'success': False, 'error': 'Token required'}, status=400)
    # import ipdb; ipdb.set_trace()

    try:
        # import ipdb; ipdb.set_trace()
        # Decode JWT without verifying signature (for cross-domain SSO)
        decoded = jwt.decode(token, options={"verify_signature": False})

        # Extract user info from token
        user_id = decoded.get('user_id')
        email = decoded.get('email')
        first_name = decoded.get('first_name', '')
        last_name = decoded.get('last_name', '')
        if "email" in decoded:
            email = decoded.get("email")
        else:
            email = request.data.get("email", None)
        if not user_id or not email:
            return Response({'success': False, 'error': 'Email or user_id missing in token'}, status=400)

        # Get or create user by user_id or email
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'username': email,
                'first_name': first_name,
                'last_name': last_name,
                'is_active': True
            }
        )

        # import ipdb;ipdb.set_trace()

        # If user was just created, set up profile and role
        if created:
            UserProfile.objects.create(user=user)
            UserRole.objects.create(user=user, role='customer')

        refresh = RefreshToken.for_user(user)


        


        return Response({
            'success': True,
            'user_id': user.id,
            'created': created,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'refresh': str(refresh),      
            'food_access': str(refresh.access_token),
            'ecommerce_access': token
        
        })

    except Exception as e:
        return Response({'success': False, 'error': f'Error: {str(e)}'}, status=400)