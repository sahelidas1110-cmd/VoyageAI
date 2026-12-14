
from pprint import pprint

from voyageai.agents.itinerary import itinerary_node


state = {
    "travel_request_id": 1,
    "workflow_status": "running",
    "travel_request": {
        "destination": "Kyoto, Japan",
        "trip_duration_days": 1,
        "number_of_adults": 2,
        "number_of_children": 0,
        "number_of_infants": 0,
    },
    "research_results": [
        {
            "destination": "Kyoto, Japan",
            "attractions": [
                "Fushimi Inari Taisha",
                "Kiyomizu-dera",
                "Yasaka Shrine",
            ],
        }
    ],
    "current_task": (
        "Create a one-day walking itinerary using these "
        "three attractions. Search for their locations, "
        "calculate routes between consecutive attractions, "
        "and include route details."
    ),
    "completed_agents": ["supervisor", "research"],
    "execution_log": [],
}

result = itinerary_node(state)

print("\nGENERATED ITINERARY:")
pprint(result["itinerary"])

print("\nCOMPLETED AGENTS:")
print(result["completed_agents"])

print("\nEXECUTION LOG:")
pprint(result["execution_log"])
