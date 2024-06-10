## 해당 코드는 2차 입지 관련 코드 테스트를 위한 코드임
## 목적 외 사용을 금함

# f = open(r"Test_Json/request_FinalVer_Normal_주소테스트2.json",encoding="utf-8")
# py_data = json.loads(f.read())
# Final_output = Preprocess(py_data)
import pandas as pd
import pickle
import warnings
from sklearn.preprocessing import OneHotEncoder, StandardScaler


warnings.filterwarnings('ignore')

def load_model(filename):
    """
    모델 불러오기
    """
    load_path = filename
    return pickle.load(open(load_path,"rb"))

models = load_model(r"Models/ML/MergeModels.pkl")
Scaler = load_model(r"Models/Preprocessing/S_Scaler.pkl")
models_RF1 = models["RF1"]
models_RF2 = models["RF2"]
models_ET = models["ET"]
models_ADA = models["ADA"]
models_elastic = models["elastic"]

Final_Train_x = []

Train_Data = pd.read_csv(r"DataSet_TrainTest/YYK_NEWTEST/trainSet.csv",index_col=0)
Test_Data = pd.read_csv(r"DataSet_TrainTest/YYK_NEWTEST/testSet.csv",index_col=0)
y_train = Train_Data["SalesPredict"]
X_train = Train_Data.drop(columns=["SalesPredict"])
y_test = Test_Data["SalesPredict"]
X_test = Test_Data.drop(columns=["SalesPredict"])

for i in [models_RF1,models_RF2,models_ET,models_ADA]:
    i.fit(X_train,y_train)
    Final_Train_x.append(i.predict(X_train))

print(Final_Train_x)

# Final_Train_x
    