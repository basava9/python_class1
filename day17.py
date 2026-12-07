age=int(input("age"))
gender=input("enter the gender:")
if gender=="male":
    if age>=18 and age<=65:
        print("eligible to vote")
    else:
        print("not eligible to vote")
elif gender=="female":
    if age>=18 and age<=45:
        print("eligible to vote")
    else:
         print("not eligible to vote")

  