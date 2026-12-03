from app.services.incident_service import get_all_incidents

incidents =  get_all_incidents()

for incident in incidents:
    print(incident)