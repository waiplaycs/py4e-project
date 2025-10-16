import re



x = open('regex_sum_2067900.txt')
z = 0
lst = list()
for line in x:
    
    y = re.findall(r'([0-9]+)' , line)
    if len(y) == 0:
        continue
    else:
        for y2 in y:
            #lst.append(int(y2))
            z = z + int(y2)
#print(sum(lst))
print(z)
""" 
#方法2:
x = open('regex_sum_2067900.txt').read()
num = re.findall('[0-9]+',x)
    
    
print(sum(int(n) for n in num))



#方法3:
print(sum([int(num) for num in re.findall('[0-9]+', open('regex_sum_2067900.txt').read())]))
"""