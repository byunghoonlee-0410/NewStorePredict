from Preprocess.OriginData import *
from Preprocess.ExternalData import *
from Preprocess.Preprocess_OriginData import *
from Preprocess.Preprocess_NewData import *
from typing import Any
import pandas as pd
import yaml

pd.options.mode.copy_on_write = True
# pd.set_option('future.no_silent_downcasting', True)

global _cfg_merge
with open(r'./config/config_predictor.yaml','r',encoding='utf-8') as f:
    _cfg_merge = yaml.load(f,Loader=yaml.FullLoader)

for i in range(5):
    globals()["SimilarStoreInfoList_{}".format(i+1)] = _cfg_merge["SimilarStoreInfoList"]



class Data_Merge:
    """
    해당 클래스는 최종 데이터를 머지하는 클래스
    """
    def __init__(self,*data):
        self.error_code = data[0]
        if self.error_code != "800":
            self.error_dict = _cfg_merge["return_dict"]
            self.error_dict["SimilarStoreInfoList"] = [SimilarStoreInfoList_1,
                                                   SimilarStoreInfoList_2,
                                                   SimilarStoreInfoList_3,
                                                   SimilarStoreInfoList_4,
                                                   SimilarStoreInfoList_5]
        else:
            self.rlestCd = data[0]["rlestCd"].values
            self.rlestNm = data[0]["rlestNm"].values
            self.preprocess_origin_data = data[1]
            self.preprocess_external_data = data[2]
            self.similarity_data = data[3]
            
        
    def model_input_data(self):
        self.input_data = pd.concat([self.preprocess_origin_data, 
                                     self.preprocess_external_data],
                                    axis=1)
        
        self.final_inputdata = self.input_data[_cfg_merge["final_input_columns"]]
        
    def __call__(self):
        if self.error_code != "900":
            return self.error_code,self.error_dict
        else:
            self.model_input_data()
            return self.rlestCd, self.rlestNm, self.final_inputdata, self.similarity_data