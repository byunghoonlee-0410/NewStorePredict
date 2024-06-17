from typing import Any
import pandas as pd
import numpy as np
import yaml

pd.options.mode.copy_on_write = True
pd.set_option('future.no_silent_downcasting', True)

global _cfg_preprocess
with open(r'./config_preprocess.yaml','r',encoding='utf-8') as f:
    _cfg_preprocess = yaml.load(f,Loader=yaml.FullLoader)

class preprocess_NewData():
    """
    Origin Data 와 다르게 2차 데이터들을 활용하여 데이터를 전처리함
    인풋 데이터는 각 주석을 확인하면 됨
    변수 통합
    대중교통 승하차 인구 => 시간대별 합계로 변환
    학교데이터 => 학생수, 교원 수 등을 초중고, 유아 등의 합계로 변환
    인구 데이터 => 나이 구간화 + 빌라,아파트,단독주택 유형으로 합계
    스케일링 진행
    Standardscaler Scaling 진행
    """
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
        self.new_data_concat = pd.concat(self.df_keyword_result,
                                         self.df_apt_result_new,
                                         self.df_pop_result_new,
                                         self.df_public_StatisticsKorea_new,
                                         self.df_school_new,
                                         self.df_final_seg_result,
                                         self.df_bus_new,
                                         self.df_subway_new
                                         )
        
    def preprocess_total_data(self):
        pass
        
        
    def __call__(self):
        self.preprocess_total_data()

        return self.new_data_concat

