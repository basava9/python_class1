# marks=[80,90,70]
# total=0
# for m in marks:
#     total += m
#     average=total/len(marks)
#     print("Average:",average)

# num=[3,8,12,5,6]
# count=0
# for n in num:
#     if n%2==0:
#         count+=1
#         print("Even numbers:",count)

# profits=[200,450,300]
# max_profit=profits[0]
# for p in profits:
#     if p>max_profit:
#         max_profit=p
#         print("Highest profit:",max_profit)

# profits=[200,450,300]
# min_profit=profits[0]
# for p in profits:
#     if p<min_profit:
#         min_profit=p
# print("minimum profit:",min_profit)

n = int(input())
count = 0
while n >= 5:
    n //= 5
    count +=n
print(count)

