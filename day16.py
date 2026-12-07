age = int(input("Enter age: "))
gender = input("Enter gender: ")

match gender:
    case "male":
        if age >= 18 and age <= 65:
            print("Eligible to vote")
        else:
            print("Not eligible to vote")

    case "female":
        if age >= 18 and age <= 45:
            print("Eligible to vote")
        else:
            print("Not eligible to vote")

    case _:
        print("Invalid gender")