# import sys
# lst=[1,2,23,55]
# print(sys.getsizeof(list))

# import sys
# tup=(1,2,23,55)
# print(sys.getsizeof(tup))

# from geopy.geocoders import nominatim
# geolocator = nominatim(user_agent="geoapi")
# location=geolocator.reverse()
# print(location.address)

# point=10,20
# print(point)
# x,y=point
# print(x,y)

# first,*rest=(1,2,3,4)
# print(first)
# print(rest)

# from collections import namedtuple
# point = namedtuple("point",["x","y"])
# p = point(10,20)
# print(p.x,p.y)
# print(p)

# a = (2,3)
# b = (4,5)
# dot_product = a[0] * b[0] + a[1] * b[1]
# print("Dot product:",dot_product)

colors=("red","green","blue")
for i,c in enumerate(colors):
    print(i,c)
