from django.urls import path
from .views import (
    meal_nutrition,
    recommendations,
    save_recipe,
    my_saved_recipes,
    delete_saved_recipe  # استيراد دالة الحذف
)

urlpatterns = [
    path('nutrition/', meal_nutrition, name='meal-nutrition'),
    path('recommendations/', recommendations, name='recommendations'),
    path('save/', save_recipe, name='save-recipe'),
    path('saved/', my_saved_recipes, name='my-saved-recipes'),
    
    # مسار الحذف
    path('delete/<int:meal_id>/', delete_saved_recipe, name='delete-saved-recipe'),
]