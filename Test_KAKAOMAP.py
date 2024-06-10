# 18d074e0687a40a66ac3373c4b36f8f9

import json
import requests

api_key = "18d074e0687a40a66ac3373c4b36f8f9"
def addr_to_lat_lon(addr):
    url = 'https://dapi.kakao.com/v2/local/search/address.json?query={address}'.format(address=addr)
    headers = {"Authorization": "KakaoAK " + api_key}
    result = json.loads(str(requests.get(url, headers=headers).text))
    match_first = result['documents'][0]['address']
    return [float(match_first['x']), float(match_first['y'])]

list_data = addr_to_lat_lon("부산 부산진구 가야동 629")
print(list_data)
# query = {"category_group_code":"PM9","x":list_data[0],"y":list_data[1],"radius":10000}

url = "https://dapi.kakao.com/v2/local/search/category.json?category_group_code={}&x={}&y={}&radius={}".format("CS2",list_data[0],list_data[1],50)
headers = {"Authorization": "KakaoAK " + api_key}
# print(json.loads(str(requests.get(url, headers=headers).text)))
print(requests.get(url,headers=headers).text)

"?category\_group\_code=PM9&radius=20000"