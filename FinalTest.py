import json
from Preprocess.Preprocess_total import Preprocess
from Predictor import predictor, load_model

#Error 901
# f = open(r"Test_Json/request_FinalVer_Error_location6Delete.json",encoding="utf-8")

#Error 910
# f = open(r"Test_Json/request_FinalVer_Error_residentialHousehold.json",encoding="utf-8")

# 정상
# f = open(r"Test_Json/request_FinalVer_Normal_copy1.json",encoding="utf-8")

f = open(r"Test_Json/테스트.json",encoding="utf-8")
py_data = json.loads(f.read())
Final_output = Preprocess(py_data)

models = load_model(r"./Models/ML/SEGModel.pkl")
final_result = predictor(model=models,input=Final_output)
print(final_result)
# print(models)