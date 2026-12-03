# LIST
incidents = [
    {"incident_id": "INC001", "priority": "High"},
    {"incident_id": "INC002", "priority": "Low"},
    {"incident_id": "INC003", "priority": "Medium"}
]
print(incidents[0])
print(incidents[0]["incident_id"])
# DICTIONARY

incident = {
    "incident_id": "INC001",
    "title": "Login issue",
    "priority": "High",
    "status": "Open"
}

print(incident["title"])
print(incident["priority"])

incident["status"] = "Resolved"
incident["assigned_to"] = "AI Support Team"
print(incident)
# Tuple

incident_categories =  ("Login", "Network", "Database", "Security")

print(incident_categories[0])
print(incident_categories[2])
print(len(incident_categories))

# SET
incident_priorities = [
    "High",
    "Low",
    "High",
    "Medium",
    "Low"
]

unique_priorities = set(incident_priorities)

print(unique_priorities)
print(len(unique_priorities))

# list methods

incidentss = ["INC001", "INC002"]

incidentss.append("INC003")
print(incidentss)

incidentss.extend(["INC004", "INC005"])
print(incidentss)

incidentss.remove("INC002")
print(incidentss)

removed_incidentss = incidentss.pop()
print("Removed:", removed_incidentss)
print("Remaining:",incidentss)

# dictionary method
incident = {
    "incident_id" : "INC001",
    "priority" : "High",
    "status": "Open"
}

print(incident.get("priority"))
print(incident.keys())
print(incident.values())
print(incident.items())

incident["status"] = "Resolved"
incident["assigned_to"] = "Support Team"

print(incident)