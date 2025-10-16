import sqlite3

conn = sqlite3.connect('C:/Users/User/Desktop/testpython/py4e sample code/pagerank/spider.sqlite')
cur = conn.cursor()

cur.execute('''UPDATE Pages SET new_rank=1.0, old_rank=0.0''')
conn.commit()

cur.close()

print("All pages set to a rank of 1.0")
