import json
import datetime

# This is a mock implementation of the AI energy plan generation.
# In a real system, this would involve a call to a live LLM API.

def generate_energy_plan(user_context, system_state, environmental_forecast, market_forecast):
    """
    Generates a 24-hour energy plan by simulating a call to an LLM.
    """

    # The master prompt would be constructed here and sent to the LLM.
    # For this mock, we will return a hardcoded, valid plan.

    mock_plan = []
    # In a real implementation, we would use the timestamp from the system_state
    # For this mock, we'll just create a 24-hour plan starting from hour 0.

    # Let's create a more realistic mock plan based on the logic in the prompt

    for i in range(24):
        hour = i
        action = "IDLE"
        justification = "Default action."

        # Morning: Solar starts ramping up
        if 6 <= hour < 10:
            action = "CHARGE_FROM_SOLAR"
            justification = "Morning sun is good for charging the battery for later use."
        # Mid-day: Peak solar
        elif 10 <= hour < 16:
            action = "SELL_TO_GRID"
            justification = "Peak solar production, battery is likely full. Sell excess for profit."
        # Evening: Peak consumption
        elif 16 <= hour < 22:
            action = "DISCHARGE_TO_HOME"
            justification = "High home consumption, using stored battery energy to avoid grid costs."
        # Night: Low prices
        elif 22 <= hour or hour < 6:
            action = "BUY_FROM_GRID"
            justification = "Low overnight electricity prices. Pre-charging battery for the next day."

        mock_plan.append({
            "hour": hour,
            "action": action,
            "justification": justification
        })

    return mock_plan
