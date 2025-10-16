#!/usr/bin/env python3
import collections
import collections.abc
if hasattr(collections, 'Callable'):
    collections.abc.Callable = collections.Callable
else:
    collections.Callable = collections.abc.Callable

import sqlite3
import urllib.error
import ssl
from urllib.parse import urljoin, urlparse
from urllib.request import urlopen
from bs4 import BeautifulSoup

# 忽略 SSL 憑證錯誤
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# 連接到資料庫（請根據實際路徑調整）
conn = sqlite3.connect('C:/Users/User/Desktop/testpython/py4e sample code/pagerank/spider.sqlite')
cur = conn.cursor()



# 建立新表格
cur.execute('''CREATE TABLE IF NOT EXISTS Pages
    (id INTEGER PRIMARY KEY, url TEXT UNIQUE, html TEXT,
     error INTEGER, old_rank REAL, new_rank REAL)''')

cur.execute('''CREATE TABLE IF NOT EXISTS Links
    (from_id INTEGER, to_id INTEGER, UNIQUE(from_id, to_id))''')

cur.execute('''CREATE TABLE IF NOT EXISTS Webs (url TEXT UNIQUE)''')
conn.commit()

# 檢查是否已有未完成的爬取工作
cur.execute('SELECT id, url FROM Pages WHERE html IS NULL AND error IS NULL ORDER BY RANDOM() LIMIT 1')
row = cur.fetchone()
if row is not None:
    print("Restarting existing crawl.  Remove spider.sqlite to start a fresh crawl.")
else:
    starturl = input('Enter web url or press enter [http://www.dr-chuck.com/]: ')
    if len(starturl) < 1:
        starturl = 'http://www.dr-chuck.com/'
    if starturl.endswith('/'):
        starturl = starturl[:-1]
    web = starturl
    if starturl.endswith('.htm') or starturl.endswith('.html'):
        pos = starturl.rfind('/')
        web = starturl[:pos]

    if len(web) > 1:
        cur.execute('INSERT OR IGNORE INTO Webs (url) VALUES (?)', (web,))
        cur.execute('INSERT OR IGNORE INTO Pages (url, html, new_rank) VALUES (?, NULL, 1.0)', (starturl,))
        conn.commit()

# 取得目前所有的 Webs
cur.execute('SELECT url FROM Webs')
webs = []
for row in cur:
    webs.append(str(row[0]))

print("Webs:", webs)

many = 0

try:
    while True:
        if many < 1:
            sval = input('How many pages: ')
            if len(sval) < 1:
                break
            many = int(sval)
        many = many - 1

        cur.execute('SELECT id, url FROM Pages WHERE html IS NULL AND error IS NULL ORDER BY RANDOM() LIMIT 1')
        row = cur.fetchone()
        if row is None:
            print('No unretrieved HTML pages found')
            break
        fromid = row[0]
        url = row[1]
        print(fromid, url, end=' ')

        # 取得此頁面前，先刪除原有的 Links
        cur.execute('DELETE FROM Links WHERE from_id=?', (fromid,))

        try:
            document = urlopen(url, context=ctx)
            html = document.read()
            if document.getcode() != 200:
                print("Error on page:", document.getcode())
                cur.execute('UPDATE Pages SET error=? WHERE url=?', (document.getcode(), url))
            if document.info().get_content_type() != 'text/html':
                print("Ignore non text/html page")
                cur.execute('DELETE FROM Pages WHERE url=?', (url,))
                conn.commit()
                continue

            print('(' + str(len(html)) + ')', end=' ')
            soup = BeautifulSoup(html, "html.parser")
        except KeyboardInterrupt:
            print('')
            print('Program interrupted by user...')
            break
        except Exception as e:
            print("Unable to retrieve or parse page:", e)
            cur.execute('UPDATE Pages SET error=-1 WHERE url=?', (url,))
            conn.commit()
            continue

        # 將下載的 HTML 存入資料庫
        cur.execute('INSERT OR IGNORE INTO Pages (url, html, new_rank) VALUES (?, NULL, 1.0)', (url,))
        cur.execute('UPDATE Pages SET html=? WHERE url=?', (memoryview(html), url))
        conn.commit()

        # 取得所有 <a> 標籤
        tags = soup('a')
        count = 0
        for tag in tags:
            href = tag.get('href', None)
            if href is None:
                continue
            # 處理相對路徑
            up = urlparse(href)
            if len(up.scheme) < 1:
                href = urljoin(url, href)
            ipos = href.find('#')
            if ipos > 1:
                href = href[:ipos]
            if href.endswith('.png') or href.endswith('.jpg') or href.endswith('.gif'):
                continue
            if href.endswith('/'):
                href = href[:-1]
            if len(href) < 1:
                continue

            # 檢查此 URL 是否屬於我們已指定的網域範圍
            found = False
            for web in webs:
                if href.startswith(web):
                    found = True
                    break
            if not found:
                continue

            cur.execute('INSERT OR IGNORE INTO Pages (url, html, new_rank) VALUES (?, NULL, 1.0)', (href,))
            count = count + 1
            conn.commit()

            cur.execute('SELECT id FROM Pages WHERE url=? LIMIT 1', (href,))
            try:
                row = cur.fetchone()
                toid = row[0]
            except Exception as e:
                print('Could not retrieve id for:', href, ":", e)
                continue
            cur.execute('INSERT OR IGNORE INTO Links (from_id, to_id) VALUES (?, ?)', (fromid, toid))
        print(count)
except Exception as main_e:
    print("An error occurred:", main_e)
finally:
    # 關閉資料庫資源
    cur.close()
    conn.close()
