import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone

from .models import AIEnergyPlan, SolarSystem, User
from .services import generate_energy_plan

@csrf_exempt
def generate_ai_plan_view(request):
    """
    A view to trigger the AI energy plan generation.
    This is a simplified version for demonstration.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST method is allowed'}, status=405)

    # In a real app, we'd get the user/system from the authenticated request.
    # For now, let's try to find the first user and their system.
    user = User.objects.first()
    if not user:
        # If no user, we can't proceed with business logic, but we can still generate a plan.
        # Let's create a dummy user for the purpose of the demo if none exists.
        user = User.objects.create_user(email='demo@example.com', password='password', full_name='Demo User')
        user.save()


    system = SolarSystem.objects.filter(user=user).first()
    if not system:
        # If no system, create a dummy one for the demo.
        system = SolarSystem.objects.create(
            user=user,
            inverter_api_key='dummy_key',
            inverter_brand='ENPHASE',
            battery_capacity_kwh=10.0,
            panel_peak_power_kw=5.0
        )
        system.save()


    # 1. Construct the input payload for the AI engine
    # These would be fetched from live data sources in a real system.
    user_context = {
        "latitude": user.latitude or 40.7128,
        "longitude": user.longitude or -74.0060
    }
    system_state = {
        "timestamp_utc": timezone.now().isoformat(),
        "battery_soc_percent": 65.0,
        "current_production_watts": 3500,
        "current_consumption_watts": 800
    }
    environmental_forecast = [
        {"hour": (timezone.now().hour + i) % 24, "ghi": 850 - i * 50} for i in range(24)
    ]
    market_forecast = [
        {"hour": (timezone.now().hour + i) % 24, "price_per_kwh": 0.12 + (i % 6) * 0.01} for i in range(24)
    ]

    # 2. Call the AI service to generate the plan
    plan_data = generate_energy_plan(
        user_context,
        system_state,
        environmental_forecast,
        market_forecast
    )

    # 3. Persist the new plan to the database
    AIEnergyPlan.objects.create(
        system=system,
        plan_data=plan_data
    )

    # 4. Return the plan to the client
    return JsonResponse({'status': 'success', 'plan': plan_data})
