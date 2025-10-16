import json
import urllib.request

url = input('Enter url: ')

if len(url) < 1 : 
    url = 'https://py4e-data.dr-chuck.net/comments_42.json'
    
print('Retrieving url', url)
openurl = urllib.request.urlopen(url)
data = openurl.read()
print('Retrieved', len(data),'characters')


data2 = json.loads(data)
print('User count:', len(data2))
#c = data2["comments"]
count = 0
sum = 0
for item in data2["comments"]:
    print('name:', item['name'], 'count:', item['count'])
    
    count += 1
    print('current count:', count)
    sum = sum + item['count']
    print('current sum:', sum)

print('Total count:',count)
print('Total sum:',sum)
print('Type (count):',type(item['count']))



