# Test_OpenAPI 좌표 검색
import requests

apiurl = "http://api.vworld.kr/req/address?"
params = {}
params["type"] =  "road"
params["address"] = "경기 시흥시 황고개로 469"
params["key"] = "7C6BD3AE-470E-3987-B972-E8F0D823C9DA"
params["service"] = "address"
params["request"] = "getcoord"
params["crs"] =  "epsg:4326"
params["format"] =  "json"
response = requests.get(apiurl, params=params)

print(response.json())

