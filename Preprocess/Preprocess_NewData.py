from typing import Any
import pandas as pd
import numpy as np
import yaml

pd.options.mode.copy_on_write = True
pd.set_option('future.no_silent_downcasting', True)

global _cfg_preprocess
with open(r'./config_preprocess.yaml','r',encoding='utf-8') as f:
    _cfg_preprocess = yaml.load(f,Loader=yaml.FullLoader)

class preprocess_Origin():
    def __init__(self,
                keyword_result, # 키워드 검색 결과 신규 : 데이터프레임
                apt_result_new, # 아파트 검색 결과 신규 : 데이터프레임
                pop_result_new, # 인구 검색 결과 신규 : 사전
                public_StatisticsKorea_new, # 지역구 정보 : 사전
                school_new, # 학교 결과 신규 : 사전
                final_seg_result, # 세그먼트 결과 신규 : 사전
                df_bus_new, # 버스 승하차인구 결과 신규 : 데이터프레임
                df_subway_new # 지하철 승하차인구 결과 신규 : 데이터프레임
                 ):
        self.df_keyword_result = keyword_result
        self.df_apt_result_new = apt_result_new
        self.df_pop_result_new = pd.DataFrame(pop_result_new,index=[0])
        self.df_public_StatisticsKorea_new = pd.DataFrame(public_StatisticsKorea_new,index=[0])
        self.df_school_new = pd.DataFrame(school_new,index=[0])
        self.df_final_seg_result = pd.DataFrame(final_seg_result,index=[0])
        self.df_bus_new = df_bus_new
        self.df_subway_new = df_subway_new
        
    def Keyword_Preprocess(self):
        """
        신규 키워드 검색 데이터 전처리용
        """
        print(self.df_keyword_result)
        
    def __call__(self):
        self.Keyword_Preprocess()

        return self.Final_df_RFC

