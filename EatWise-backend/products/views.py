from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from .models import ProductImage, RecognizedProduct, Product
from accounts.models import UserProfile
# قابل للتعديل او الحذف ؟ عمله : يرجع القيم الاغذائية من spoonacular
from app.services.nutrition_service import get_product_nutrition_by_name


# =========================
# 📌 GET PRODUCTS (POSTGRESQL → FLUTTER)
# =========================
@api_view(["GET"])
@permission_classes([AllowAny])
def get_products(request):
    products = RecognizedProduct.objects.filter(status="confirmed")

    data = []

    for p in products:
        nutrition = get_product_nutrition_by_name(p.name) or {}

        data.append({
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "image_url": p.image.image.url if p.image else "https://via.placeholder.com/150",
            "calories": nutrition.get("calories", 0),
            "protein": nutrition.get("protein", 0),
            "carbs": nutrition.get("carbs", 0),
            "fat": nutrition.get("fat", 0),
        })

    return Response(data)


# =========================
# 📌 UPLOAD IMAGE
# =========================
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def upload_product_image(request):

    image = request.FILES.get("image")

    if not image:
        return Response({"error": "image is required"}, status=400)

    obj = ProductImage.objects.create(
        user=request.user,
        image=image
    )

    return Response({
        "id": obj.id,
        "image_url": obj.image.url
    })


# =========================
# 📌 MY IMAGES
# =========================
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_product_images(request):

    images = ProductImage.objects.filter(user=request.user).order_by("-created_at")

    return Response([
        {
            "id": img.id,
            "image": img.image.url,
            "created_at": img.created_at,
        }
        for img in images
    ])


# =========================
# 📌 ANALYZE IMAGE (MOCK)
# =========================
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def analyze_image(request, image_id):

    try:
        image = ProductImage.objects.get(id=image_id, user=request.user)
    except ProductImage.DoesNotExist:
        return Response({"error": "image not found"}, status=404)

    results = [
        {"name": "Milk", "category": "Dairy", "confidence": 0.92},
        {"name": "Bread", "category": "Bakery", "confidence": 0.87},
    ]

    created = []

    for r in results:
        obj = RecognizedProduct.objects.create(
            image=image,
            name=r["name"],
            category=r["category"],
            confidence=r["confidence"],
            status="pending",
        )

        created.append({
            "id": obj.id,
            "name": obj.name,
            "category": obj.category,
            "confidence": obj.confidence,
            "status": obj.status,
        })

    return Response({
        "image_id": image.id,
        "recognized_products": created
    })


# =========================
# 📌 CONFIRM PRODUCT
# =========================
@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def confirm_product(request, product_id):

    try:
        obj = RecognizedProduct.objects.get(id=product_id, image__user=request.user)
    except RecognizedProduct.DoesNotExist:
        return Response({"error": "product not found"}, status=404)

    obj.name = request.data.get("name", obj.name)
    obj.category = request.data.get("category", obj.category)
    obj.status = "confirmed"
    obj.save()

    return Response({
        "id": obj.id,
        "name": obj.name,
        "category": obj.category,
        "status": obj.status,
    })


# =========================
# 📌 ALLERGY CHECK
# =========================
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def allergy_check(request, image_id):

    profile = UserProfile.objects.filter(user=request.user).first()
    allergies_text = (profile.allergies if profile else "") or ""

    allergy_keywords = [a.strip().lower() for a in allergies_text.split(",") if a.strip()]

    try:
        img = ProductImage.objects.get(id=image_id, user=request.user)
    except ProductImage.DoesNotExist:
        return Response({"error": "image not found"}, status=404)

    products = RecognizedProduct.objects.filter(image=img)

    results = []

    for p in products:
        text = f"{p.name} {p.category}".lower()
        matched = [a for a in allergy_keywords if a in text]

        results.append({
            "product_id": p.id,
            "name": p.name,
            "category": p.category,
            "is_risky": len(matched) > 0,
            "matched_allergies": matched,
        })

    return Response({
        "image_id": img.id,
        "results": results
    })


# =========================
# 📌 CONFIRMED PRODUCTS (FLUTTER FEED)
# =========================
@api_view(["GET"])
@permission_classes([AllowAny])
def confirmed_products(request):

    products = RecognizedProduct.objects.filter(status="confirmed")

    data = []

    for p in products:

        nutrition = get_product_nutrition_by_name(p.name) or {}

        data.append({
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "image_url": p.image.image.url if p.image else "https://via.placeholder.com/150",

            "nutrition": {
                "calories": nutrition.get("calories", 0),
                "protein": nutrition.get("protein", 0),
                "carbs": nutrition.get("carbs", 0),
                "fat": nutrition.get("fat", 0),
            }
        })

    return Response(data)


# =========================
# 📌 GET PRODUCTS FROM POSTGRESQL (MAIN)
# =========================
@api_view(["GET"])
@permission_classes([AllowAny])
def products_list(request):

    products = Product.objects.all()

    return Response([
        {
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "image_url": p.image_url or "https://via.placeholder.com/150",
            "calories": p.calories,
        }
        for p in products
    ])