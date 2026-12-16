# emp_lst=[]
# guests=["ravi","sita","ravi","amith","sita"]
# for x in guests:
#     if x in emp_lst:
#         pass
#     else:
#         emp_lst.append(x)
#         print(emp_lst)

# guest=["ravi","sita","ravi","amith","sita"]
# print(len(guest))

# print(len(set(guest)))

# s={10,20,30}
# print(s[0])

# s={1,[2,3]}

# s={1,2}
# s.add(3)
# s.add(2)
# s.update([4,5,5])
# print(s)

# s={1,2,3}
# s.discord(9)
# print(s)

# s={1,2,3}
# s.remove(9)
# print(s)

# a={1,2,3,4}
# b={3,4,5,6}
# print(a|b)

# a={1,2,3,4}
# b={3,4,5,6}
# print(a^b)

# a={1,2,3,4}
# b={3,4,5,6}
# print(a-b)

# a={1,2,3,4}
# b={3,4,5,6}
# print(a&b)

# n = int(input("ENTER THE NUMBER:"))

# if n % 2 == 0:
#     print("Even")
# else:
#     print("Odd")

# n = int(input("n:"))
# if n<0:
#     print("negative number")
# elif n>0:
#     print("positive number")
# else:
#     print("zero")

# a = int(input())
# b = int(input())

# if a > b:
#     print(a)
# else:
#     print(b)

# m = int(input("Enter the Marks:"))

# if m >= 80:
#     print("Grade A")
# elif m >=60:
#     print("Grade B")
# elif m >= 40:
#     print("grade c")
# else:
#     print("F")

year = int(input())

if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0):
    print("Leap")
else:
    print("Not leap")