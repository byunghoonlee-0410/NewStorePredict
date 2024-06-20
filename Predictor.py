import pandas as pd
import warnings
import yaml
from Preprocess.OriginData import Data_OriginData
from Preprocess.ExternalData import Data_ExternalData
from Preprocess.Preprocess_OriginData import preprocess_Origin
from Preprocess.Preprocess_NewData import preprocess_NewData
import joblib

warnings.filterwarnings('ignore')

global _cfg_predictor
with open(r'./config/config_predictor.yaml','r',encoding='utf-8') as f:
    _cfg_predictor = yaml.load(f,Loader=yaml.FullLoader)

for i in range(5):
    globals()["SimilarStoreInfoList_{}".format(i+1)] = _cfg_predictor["SimilarStoreInfoList"]


def model_load(filepath):
    """
    모델 불러오기
    """
    # return load_model(filepath)
    load_path = filepath
    return joblib.load(open(load_path,"rb"))
    

def predictor(model,json) -> dict:
    """
    Input:
        models (list): machine learning model list
        data_dict (dict): Json Body

    Returns:
        dict: Json Body
    """
    result_dict = _cfg_predictor["return_dict"]
    result_dict["SimilarStoreInfoList"] = [SimilarStoreInfoList_1,
                                            SimilarStoreInfoList_2,
                                            SimilarStoreInfoList_3,
                                            SimilarStoreInfoList_4,
                                            SimilarStoreInfoList_5]
    
    origin_data = Data_OriginData(json)
    origin_data_list = origin_data()
    extenal_data = Data_ExternalData(origin_data_list)
    extenal_data_list = extenal_data()
    if (isinstance(origin_data_list,str)) & (origin_data_list !="800"):
        result_dict["errorCode"] = origin_data_list
        return result_dict
    elif (isinstance(origin_data_list,list))&(origin_data_list[0]=="800")&(isinstance(extenal_data_list,str))&(extenal_data_list!="800"):
        result_dict["errorCode"] = extenal_data_list
        return result_dict
    elif (origin_data_list[0]=="800") & (extenal_data_list[0]=="800"):
        rlestCd,rlestNm = origin_data_list[1]["rlestCd"],origin_data_list[1]["rlestNm"]
        data_list = origin_data_list+extenal_data_list[1:]
        preprocess_Origin_Data = preprocess_Origin(data_list)
        preprocess_New_Data = preprocess_NewData(data_list)
        preprocess_Origin_Data_list = preprocess_Origin_Data()
        preprocess_New_Data_list = preprocess_New_Data()
        if (isinstance(preprocess_Origin_Data_list,str))&(preprocess_Origin_Data_list != "800"):
            result_dict["errorCode"] = preprocess_Origin_Data_list
            return result_dict
        elif ((isinstance(preprocess_Origin_Data_list,list)) & (preprocess_Origin_Data_list[0] == "800")) & ((isinstance(preprocess_New_Data_list,str)) & (str(preprocess_New_Data_list) != "800")):
            result_dict["errorCode"] = preprocess_New_Data_list
            return result_dict
        elif (preprocess_Origin_Data_list[0] == "800") & (preprocess_New_Data_list[0] == "800"):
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
            return result_dict
        else:
            return result_dict
    else:
        return result_dict
