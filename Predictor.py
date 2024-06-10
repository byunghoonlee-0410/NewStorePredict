import pandas as pd
import pickle
import warnings
import yaml

warnings.filterwarnings('ignore')

global _cfg
with open(r'config.yaml','r',encoding='utf-8') as f:
    _cfg = yaml.load(f,Loader=yaml.FullLoader)

def load_model(filename):
    """
    모델 불러오기
    """
    load_path = filename
    return pickle.load(open(load_path,"rb"))
    

def predictor(model:dict,input:list) -> dict:
    """
    Input:
        models (list): machine learning model list
        data_dict (dict): Json Body

    Returns:
        dict: Json Body
    """
    originDF = input[0]
    simimilityDF = input[1]
    ErrorCode = input[2]
    positive_inf = float("inf")
    if len(simimilityDF.loc[simimilityDF["SimilarityOpenmate"]==positive_inf]) > 0:
        simimilityDF.loc[simimilityDF["SimilarityOpenmate"]==positive_inf,"SimilarityOpenmate"] = 99.999
    else:
        pass
    # 에러 코드에 따라 결과값 변화 (900/901이 아닌경우 Error 및 0으로 리턴)
    try:
        if ErrorCode not in ['900','901']:
            return_dict ={
        "PredictErrorCode" : ErrorCode,
        "rlestCd": 0,
        "rlestNm": 0,
        "SalesPredict" : 0,
        "SalesPredict_Lower": 0,
        "SalesPredict_Upper": 0,
        "SimilarStoreInfoList":
        [
        { "StoreOriginCD" :0,
            "StoreName": 0,
            "Sales": 0,
            "SimilarityOpenmate": 0},
        { "StoreOriginCD" :0,
            "StoreName": 0,
            "Sales": 0,
            "SimilarityOpenmate": 0},        
        { "StoreOriginCD" :0,
            "StoreName": 0,
            "Sales": 0,
            "SimilarityOpenmate": 0},        
        { "StoreOriginCD" :0,
            "StoreName": 0,
            "Sales": 0,
            "SimilarityOpenmate": 0},        
        { "StoreOriginCD" :0,
            "StoreName": 0,
            "Sales": 0,
            "SimilarityOpenmate": 0}
        ]
        }
            return return_dict
        else:
            Test_Set = pd.DataFrame({i: model[i].predict(originDF) for i in _cfg["model_list"]})
            predict_value = model[_cfg["Final_model_list"][0]].predict(Test_Set)
            return_dict ={
            "PredictErrorCode" : ErrorCode,          # 코드 진행 중 에러코드 발생시 901 이상의 에러코드 발생
            "rlestCd": originDF.index.values[0][0],  # 점포 코드
            "rlestNm": originDF.index.values[0][1],  # 점포명
            "SalesPredict" : round(predict_value[0],3),       # 예측값
            "SalesPredict_Lower": round(predict_value[0] * 0.75,3),  # 예측값 최소
            "SalesPredict_Upper": round(predict_value[0] * 1.15,3),  # 예측값 최대
            "SimilarStoreInfoList":
            [
            { "StoreOriginCD" : simimilityDF.index.values[0][0],
                "StoreName": simimilityDF.index.values[0][1],
                "Sales": round(simimilityDF.iloc[0,1],3),
                "SimilarityOpenmate": round(simimilityDF.iloc[0,0],3)},
            { "StoreOriginCD" : simimilityDF.index.values[1][0],
                "StoreName": simimilityDF.index.values[1][1],
                "Sales": round(simimilityDF.iloc[1,1],3),
                "SimilarityOpenmate": round(simimilityDF.iloc[1,0],3)},
            { "StoreOriginCD" : simimilityDF.index.values[2][0],
                "StoreName": simimilityDF.index.values[2][1],
                "Sales": round(simimilityDF.iloc[2,1],3),
                "SimilarityOpenmate": round(simimilityDF.iloc[2,0],3)},
            { "StoreOriginCD" : simimilityDF.index.values[3][0],
                "StoreName": simimilityDF.index.values[3][1],
                "Sales": round(simimilityDF.iloc[3,1],3),
                "SimilarityOpenmate": round(simimilityDF.iloc[3,0],3)},
            { "StoreOriginCD" : simimilityDF.index.values[4][0],
                "StoreName": simimilityDF.index.values[4][1],
                "Sales": round(simimilityDF.iloc[4,1],3),
                "SimilarityOpenmate": round(simimilityDF.iloc[4,0],3)}
            ]
            }
            return return_dict
    except:
        return_dict ={
        "PredictErrorCode" : '940',
        "rlestCd": 0,
        "rlestNm": 0,
        "SalesPredict" : 0,
        "SalesPredict_Lower": 0,
        "SalesPredict_Upper": 0,
        "SimilarStoreInfoList":
        [
        { "StoreOriginCD" :0,
            "StoreName": 0,
            "Sales": 0,
            "SimilarityOpenmate": 0},
        { "StoreOriginCD" :0,
            "StoreName": 0,
            "Sales": 0,
            "SimilarityOpenmate": 0},        
        { "StoreOriginCD" :0,
            "StoreName": 0,
            "Sales": 0,
            "SimilarityOpenmate": 0},        
        { "StoreOriginCD" :0,
            "StoreName": 0,
            "Sales": 0,
            "SimilarityOpenmate": 0},        
        { "StoreOriginCD" :0,
            "StoreName": 0,
            "Sales": 0,
            "SimilarityOpenmate": 0}
        ]
        }
        return return_dict