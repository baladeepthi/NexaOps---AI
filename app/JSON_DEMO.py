import json

# employee = {
#     "name": "John",
#     "role": "AI Engineer",
#     "experience": 2
# }

# json_data = json.dumps(employee)

# print(json_data)

# json_data = '{"name": "John", "role": "AI Engineer"}'

# employee = json.loads(json_data)

# print(employee)
# print(employee["name"])


# with open("data/employee.json", "r") as file:
#     employee_data = json.load(file)

# print(employee_data)
# print(employee_data["name"])


# new_employee = {
#     "name": "Priya",
#     "role": "Data Scientist",
#     "experience": 3
# }

# with open("data/new_employee.json", "w") as file:
#     json.dump(new_employee, file, indent=4)

# # with open("data/new_employee.json", "a") as file:
# #      file.write("NexaOps operation completed\n")

# # with open("data/new_employee.json", "r") as file:
# #      content = file.read()

# # print(content)

# # with open("data/new_employee.json", "r") as file:
# #      all_lines = file.readlines()
# # print(all_lines)

# with open("data/new_employee.json", "r") as file:
#      data = json.load(file)

# print(data)
# print(data["role"])

# data["experience"] = 4

# print(data)

# with open("data/new_employee.json", "w") as file:
#     json.dump(data, file, indent=4)

# employees = [
#     {
#         "name": "Priya",
#         "role": "Data Scientist"
#     },
#     {"name": "john",
#     "role": "AI Engineer"
#     }
# ]

# print(employees)

# with open("data/employees.json", "w") as file:
#     json.dump(employees, file, indent=4)

# with open("data/employees.json", "r") as file:
#     employee_list = json.load(file)
# print(employee_list)

# print(employee_list[0]["name"])
# print(employee_list[1]["role"])
with open("data/incident.json", "r") as file:
    incident = json.load(file)

print("Incident ID:", incident["incident_id"])
print("Priority:", incident["priority"])
print("Status:", incident["status"])