import pandas as pd
import warnings
import yaml
from Preprocess.OriginData import Data_OriginData
from Preprocess.ExternalData import Data_ExternalData
from Preprocess.Preprocess_OriginData import preprocess_Origin
from Preprocess.Preprocess_NewData import preprocess_NewData
import joblib

warnings.filterwarnings('ignore')

# for i in range(5):
#     globals()["SimilarStoreInfoList_{}".format(i+1)] = _cfg_predictor["SimilarStoreInfoList"]


def model_load(filepath):
    """
    모델 불러오기
    """
    # return load_model(filepath)
    load_path = filepath
    return joblib.load(open(load_path,"rb"))
    

def predictor(model,json) -> dict:
    """
    Input : Model (model_load를 통하여 model loading)
    Output : 결과값 Json (API Response)
    predictor를 통하여 최종 리턴값을 전달해줌
    """
    with open(r'./config/config_predictor.yaml','r',encoding='utf-8') as f:
        _cfg_predictor = yaml.load(f,Loader=yaml.FullLoader)
    
    for i in range(5):
        globals()["SimilarStoreInfoList_{}".format(i+1)] = _cfg_predictor["SimilarStoreInfoList"]
    # 유사점 데이터 불러오기 (사전 형식)
    result_dict = _cfg_predictor["return_dict"]
    result_dict["SimilarStoreInfoList"] = [SimilarStoreInfoList_1,
                                            SimilarStoreInfoList_2,
                                            SimilarStoreInfoList_3,
                                            SimilarStoreInfoList_4,
                                            SimilarStoreInfoList_5]
    origin_input_data = _cfg_predictor["return_error_input_data"]
    try:
        # 파이프라인 싲가
        # 인풋 데이터에서 필요한 데이터 추출 로직
        origin_data = Data_OriginData(json)
        origin_data_list = origin_data()
        # 인풋 데이터에서 주소를 기반으로 한 외부 데이터 추출 로직
        extenal_data = Data_ExternalData(origin_data_list)
        extenal_data_list = extenal_data()
        # 조건에 따라, 전처리 로직 진행 or 에러 코드 리턴
        if (isinstance(origin_data_list,str)) & (origin_data_list !="800"): # 에러코드가 나올경우, 조건은 string으로 반응하며, 800 코드외의 코드가 나옴
            result_dict["errorCode"] = origin_data_list 
            return result_dict,origin_input_data # 에러코드와 결과값을 동시에 내보냄
        elif (isinstance(origin_data_list,tuple))&(origin_data_list[0]=="800")&(isinstance(extenal_data_list,str))&(extenal_data_list!="800"): # 외부 데이터 에러코드 처리
            result_dict["errorCode"] = extenal_data_list
            return result_dict,origin_input_data
        elif (isinstance(origin_data_list,tuple)) & (origin_data_list[0]=="800") & (isinstance(extenal_data_list,tuple)) & (extenal_data_list[0]=="800"): # 정상 코드 처리
            rlestCd,rlestNm = origin_data_list[1]["rlestCd"],origin_data_list[1]["rlestNm"]
            data_list = origin_data_list + extenal_data_list[1:]
            preprocess_Origin_Data = preprocess_Origin(data_list) # 전처리 코드정리
            preprocess_New_Data = preprocess_NewData(data_list)
            preprocess_Origin_Data_list = preprocess_Origin_Data()
            preprocess_New_Data_list = preprocess_New_Data()
            if (isinstance(preprocess_Origin_Data_list,str))&(preprocess_Origin_Data_list != "800"): # 원천 데이터 전처리 로직 에러코드 처리
                result_dict["errorCode"] = preprocess_Origin_Data_list
                return result_dict,origin_input_data
            elif ((isinstance(preprocess_Origin_Data_list,tuple)) & (preprocess_Origin_Data_list[0] == "800")) & ((isinstance(preprocess_New_Data_list,str)) & (str(preprocess_New_Data_list) != "800")):
                result_dict["errorCode"] = preprocess_New_Data_list
                return result_dict,origin_input_data
            elif (isinstance(preprocess_Origin_Data_list,tuple)) & (preprocess_Origin_Data_list[0] == "800") & (isinstance(preprocess_New_Data_list,tuple)) &(preprocess_New_Data_list[0] == "800"):
                origin_input_data = pd.concat([preprocess_Origin_Data_list[3],preprocess_New_Data_list[2]],axis=1)[_cfg_predictor["final_input_columns"]].to_dict(orient="index")[0]
                input_data = pd.concat([preprocess_Origin_Data_list[1],preprocess_New_Data_list[1]],axis=1)
                simility_data = preprocess_Origin_Data_list[2].to_dict(orient="index")
                predict_value = model.predict(input_data[_cfg_predictor["final_input_columns"]])
                result_dict["errorCode"] = "800"
                result_dict["rlestCd"] = rlestCd.values[0]
                result_dict["rlestNm"] = rlestNm.values[0]
                result_dict["SalesPredict"] = predict_value[0]
                result_dict["SalesPredict_Lower"] = predict_value[0] * 0.9
                result_dict["SalesPredict_Upper"] = predict_value[0] * 1.1
                for i in simility_data.keys():
                    globals()["SimilarStoreInfoList_{}".format(i+1)] = simility_data[i]
                result_dict["SimilarStoreInfoList"] =  [SimilarStoreInfoList_1,
                                                SimilarStoreInfoList_2,
                                                SimilarStoreInfoList_3,
                                                SimilarStoreInfoList_4,
                                                SimilarStoreInfoList_5]

                return result_dict,origin_input_data
            else: # 데이터 전처리 로직 에러 발생 시 에러코드 리턴
                result_dict["errorCode"] = "940_01"
                return result_dict,origin_input_data
        else: # Input 데이터 에러 발생 시 에러코드 리턴
            result_dict["errorCode"] = "940_02"
            return result_dict,origin_input_data
    except: # 내부 함수에서 에러 발생 시 에러코드 리턴
        result_dict["errorCode"] = "940_03"
        return result_dict,origin_input_data