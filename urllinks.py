# To run this, download the BeautifulSoup zip file
# http://www.py4e.com/code3/bs4.zip
# and unzip it in the same directory as this file

import urllib.request, urllib.parse, urllib.error
from bs4 import BeautifulSoup
import ssl

# Ignore SSL certificate errors
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE




url = input('Enter - ')
position = int(input('Enter position: '))
count = int(input('Enter count: '))



currCount = 0

while currCount < count:
    html = urllib.request.urlopen(url, context=ctx).read()
    soup = BeautifulSoup(html, 'html.parser')
    
    tags = soup('a')
    
    tag = tags[position - 1]
    url = tag.get('href', None)
    print(f'Retrieving {url}')
    
    currCount += 1












"""

while currCount < count:
    html = urllib.request.urlopen(url, context=ctx).read()
    soup = BeautifulSoup(html, 'html.parser')
    
    
    # 提取所有的 <a> 标签
    tags = soup('a')
    
    
    # 重置 currPosition 为 0,每次都从第一个 <a> 标签开始计数
    currPosition = 0
    
    
    # 遍历所有的 <a> 标签以找到目标位置
    for tag in tags:
        currPosition += 1
        if currPosition == position:
            url = tag.get('href', None)
            print('Retrieving: ', url)
            currCount += 1
            break  # 找到目标标签后退出循环，继续处理下一个 URL

"""

            
        
        
        
    
    
