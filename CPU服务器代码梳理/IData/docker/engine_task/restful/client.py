import json
import requests
import datetime
# response = requests.post("http://127.0.0.1:6000/SmartEngineTask/api/v1/TelDailyVisit")
response = requests.post("http://127.0.0.1:6000/SmartEngineTask/api/v1/OfflineDailyVisit")
print(response)
print(response.text)

# create_taskUrl = 'https://qdgateway.pharmbrain.com/API-TASK/task/create'
# headers={'accept': '*/*', 'authorization': 'Bearer eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJ2UXR6eGVlMTVHVGhIcTFJZFVqd25fMlZMYWZfMDRUN1A2WUdXdC1ndEdRIn0.eyJleHAiOjE2OTI2MDc0NzAsImlhdCI6MTY5MjYwNzE3MCwianRpIjoiOTZkZjY5MzEtMDExZi00ZjQ3LThiNWQtNDE1MjllNmUwMzA4IiwiaXNzIjoiaHR0cHM6Ly9xZGtleWNsb2FrLnBoYXJtYnJhaW4uY29tL2F1dGgvcmVhbG1zLzNzYmlvaW5jIiwiYXVkIjoiYWNjb3VudCIsInN1YiI6Ijk5M2I5NmVkLTBkZTUtNGJiOC1iZTQ3LTMxNDA3NDM2YTA0MSIsInR5cCI6IkJlYXJlciIsImF6cCI6InB1YmxpYy1sb2dpbi1jbGllbnQiLCJzZXNzaW9uX3N0YXRlIjoiZjg2MDZiMTktZDhlYS00MzUzLWJkNzktMDYyMWE2ZjZiNWM4IiwiYWNyIjoiMSIsImFsbG93ZWQtb3JpZ2lucyI6WyIqIl0sInJlYWxtX2FjY2VzcyI6eyJyb2xlcyI6WyJkZWZhdWx0LXJvbGVzLTNzYmlvaW5jIiwib2ZmbGluZV9hY2Nlc3MiLCJ1bWFfYXV0aG9yaXphdGlvbiJdfSwicmVzb3VyY2VfYWNjZXNzIjp7ImFjY291bnQiOnsicm9sZXMiOlsibWFuYWdlLWFjY291bnQiLCJtYW5hZ2UtYWNjb3VudC1saW5rcyIsInZpZXctcHJvZmlsZSJdfX0sInNjb3BlIjoiZW1haWwgcHJvZmlsZSIsInNpZCI6ImY4NjA2YjE5LWQ4ZWEtNDM1My1iZDc5LTA2MjFhNmY2YjVjOCIsImVtYWlsX3ZlcmlmaWVkIjpmYWxzZSwibmFtZSI6IueuoeeQhuWRmOi0puWPtyIsInByZWZlcnJlZF91c2VybmFtZSI6InFkM3NiaW9pbmMiLCJnaXZlbl9uYW1lIjoi566h55CG5ZGY6LSm5Y-3In0.f5SyFBhbh1BUoLBoreZaoXBmCx2RIQFYKaJwkln2g7UaThB_oIdJ0c4iUDHsHoJv_NXlGdJsrhilt8l2Jx5o08H4c2spvWtHooINseLcQBzPsZY3ooH0ODIoMLuLOfRwwqNmMkBlNnSG9kFCaQcTPLOeKCatQZQ6aVGrU_vUnAzuo5xAJoLnywpWUDhKI4LlfM_PykZaljIxMk0ng6PayscknW8ZVtxH9yafNHGrw9Dg7JqpaNCJRjfOjHf2ox2cCDhfUk9yPYDKjTw4XnBbfljxOpR9IPnJ4I2QUl9zHwNx-nHJAscsWzjLFtIqDMSD91P3gudHIM_leGIrl8UToA'}
# # response = requests.get(create_taskUrl, headers=headers, json={'currencyId': 'yanying', 'recipientId': 'c23c2f6d-a818-41a5-b945-29e934a08a65', 'taskDescription': '您有一个电话拜访任务, 请及时完成。', 'taskCreateTimeType': 'TODAY', 'endTime': '2023-08-28 00:00:00', 'taskType': 'PHONE_VISIT', 'systemRecommend': True})
# response = requests.post(create_taskUrl, headers=headers, json={
#   "currencyId": "hanxiao",
#   "recipientId": "5bb6d990-7956-45d7-8c0e-e0d7c048f901",
#   "taskDescription": "12",
#   "taskCreateTimeType": "TODAY",
#   "endTime": "2023-08-28T03:22:56.457Z",
#   "taskType": "PHONE_VISIT",
#   "systemRecommend": True
# })
# print(response.text)
