try:
    number = int(input("enter a number"))
    print(number)
except ValueError:
    print("Please enter a valid number.")

try:
    number = int(input("enter a number:"))
    result = 100 / number
except ValueError:
    print("Please enter a vaild number.")
except ZeroDivisionError:
    print("Number cannot be zero.")
else:
    print("Result:",result)
finally:
    print("Operation Completed.")

# salary = -50000

# if salary < 0:
#     raise ValueError("Salary cannot be negative")

# print("This line will not execute")

class InvalidSalaryError(Exception):
    pass

salary = -50000

if salary < 0:
    raise InvalidSalaryError("Salary cannot be negative")