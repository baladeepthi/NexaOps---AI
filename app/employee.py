from abc import ABC, abstractmethod

class Employee:

    def __init__(self,name,role,salary):
        self.name = name
        self.role = role
        self.__salary = salary

    def introduce(self):
        return f"I am {self.name}, working as {self.role}."
    def get_salary(self):
        return self.__salary
employee1 = Employee("John","AI Engineer", 50000)
# employee2 = Employee("Priya","Data Scientist")
print(employee1.introduce())
print(employee1.get_salary())
# print(employee2.introduce())

# class Manager(Employee):

#     def __init__(self, name, role, team_size):
#         super().__init__(name, role)
#         self.team_size = team_size
#     def manage(self):
#         return f"Managing a team of {self.team_size}."
# manager1 = Manager("Rahul","AI Manager",5)

# print(manager1.introduce())
# print(manager1.manage())
class AIEngineer:

    def work(self):

        return "Building AI models."


class DataScientist:

    def work(self):
        return "Analyzing data"
engineer = AIEngineer()
scientist = DataScientist()

print(engineer.work())
print(scientist.work())


class AIAgent(ABC):

    @abstractmethod
    def execute(self):
        pass

class DocumentAgent(AIAgent):

    def execute(self):
        return "Searching documents..."
agent = DocumentAgent()

print(agent.execute())
