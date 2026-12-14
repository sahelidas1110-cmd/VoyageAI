
from voyageai.agents.itinerary import create_itinerary_agent

agent = create_itinerary_agent()

result = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": """
                Create a one-day walking itinerary for Kyoto, Japan.

                Plan a day around:
                1. Fushimi Inari Taisha
                2. Kiyomizu-dera
                3. Yasaka Shrine

                Search for these attractions using Google Places.
                Use their actual coordinates to calculate walking
                routes between consecutive attractions.

                Include the available route distances and durations
                in route_details for the day.

                Do not invent route information.
                """
            }
        ]
    }
)

print("\nSTRUCTURED ITINERARY:")
print(result["structured_response"].model_dump(mode="json"))

print("\nAGENT MESSAGE HISTORY:")
for message in result["messages"]:
    print(
        message.type,
        getattr(message, "name", None),
        getattr(message, "tool_calls", None),
    )
