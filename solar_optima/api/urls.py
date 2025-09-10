from django.urls import path
from .views import generate_ai_plan_view

urlpatterns = [
    path('generate-plan/', generate_ai_plan_view, name='generate-ai-plan'),
]
