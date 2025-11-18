import redis
import sys

r = redis.Redis(host='localhost', port=6379)


file_path = sys.argv[1]

with open(file_path) as f:
	for line in f.readlines():
		line = line.replace('\n','')
		r.sadd(sys.argv[2], line)
						
# 如出现符号问题,可以尝试命令导入
# cat C:/Users/JC/Desktop/xywy_newPage_consult_url_bak.txt | redis-cli --pipe