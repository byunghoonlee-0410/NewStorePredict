import json
import yaml
import pandas as pd

"""
해당 파일은 초기 입력 데이터 (2024년 5월 29일 기준)
RFC가 입력한 데이터를 정제합니다.
초기에 Json으로 입력이 되므로, 각 요청에 맞게끔 정리하고
추후 데이터프레임으로 만들기 위한 초기단계입니다.
2024년 6월 11일 : 입력데이터 비정상에 대한 고민 1차 진행함
=> 만약 가능하다면, yaml에서 별도로 구성하고 만드는 방법으로 고민해봐야할듯함...
"""
pd.options.mode.copy_on_write = True
# pd.set_option('future.no_silent_downcasting', True)

global _cfg
with open(r'./config/config_OriginData.yaml','r',encoding='utf-8') as f:
    _cfg = yaml.load(f,Loader=yaml.FullLoader)
    
    # yaml 재정의 필요
    # yaml 내 Error 코드 추가 필요

class Data_OriginData:
    """
    Origin Data merge
    Input : json
    output : pd.DataFrame
    입력된 Origin 데이터 (RFC 입력 데이터) 를 정렬하여 각 타이틀 단위로 리턴함
    """
    def __init__(self,input:json) -> pd.DataFrame:
        """Json 파일 읽어 오기"""
        try:
            self.error_code = '800'
            if len(input) < 100: # 테스트용을 위한 Json 로드 방법 (파일단위)
                with open(input,"r",encoding="utf-8") as f:
                    self.json_data = json.load(f)
            else: # 실제 운영단위에서 이용하는 방법론
                self.json_data = json.loads(input)
        except:
            self.error_code = '900_01'
    
    @staticmethod
    def DataPullJsonToPandas(json:json,json_parsing:str) -> pd.DataFrame:
        """
        input : json, json_parsing Key 
        output : pandas dataframe
        입력된 Json 데이터를 파싱하여 판다스 데이터 프레임으로 리턴함
        """
        df = pd.DataFrame(json[json_parsing])
        df.fillna(0,inplace=True)
        return df
        
    def Regional_overview(self):
        """지역 개요 데이터 불러오기"""
        try:
            dict_Reginal_overview = {}
            for i in _cfg["Origin_Data"]["Regional_overview"]:
                dict_Reginal_overview[i] = self.json_data[i] 
            self.df_Regional_overview = pd.DataFrame(dict_Reginal_overview,index=[0])
            excluded_col = [i for i in self.df_Regional_overview.columns.to_list() if i not in _cfg["Origin_Data"]["Regional_overview"]] 
            self.df_Regional_overview[excluded_col] = None
        except:
            self.error_code = '900_02'
        
    def Location_type(self):
        try:
            dict_Location_type = {}
            for i in _cfg["Origin_Data"]["Location_type"]:
                dict_Location_type[i] = self.json_data[i]
            self.df_Location_type = pd.DataFrame(dict_Location_type,index=[0])
            excluded_col = [i for i in self.df_Location_type.columns.to_list() if i not in _cfg["Origin_Data"]["Location_type"]] 
            self.df_Location_type[excluded_col] = None
        except:
            self.error_code = '900_03'
        # return _cfg["Regional_overview"]
    
    def residentialHousehold(self):
        try:
            self.df_residentialHousehold = self.DataPullJsonToPandas(self.json_data,"residentialHousehold")
        except:
            self.error_code = '900_04'

        
    def passRate(self):
        try:
            self.df_passRate = self.DataPullJsonToPandas(self.json_data,"passRate")
        except:
            self.error_code = '900_05'
        
    def backFacilWorker(self):
        try:
            self.df_backFacilWorker = self.DataPullJsonToPandas(self.json_data,"backFacilWorker")
        except:
            self.error_code = '900_06'
        
    def passerBy(self):
        try:
            self.df_passerBy = self.DataPullJsonToPandas(self.json_data,"passerBy")
        except:
            self.error_code = '900_07'
    
    def Store_detail(self):
        try:
            dict_Store_detail = {}
            for i in _cfg["Origin_Data"]["Store_detail"]:
                dict_Store_detail[i] = self.json_data[i]
            self.df_Store_detail = pd.DataFrame(dict_Store_detail,index=[0])
            excluded_col = [i for i in self.df_Store_detail.columns.to_list() if i not in _cfg["Origin_Data"]["Store_detail"]] 
            self.df_Store_detail[excluded_col] = None
        except:
            self.error_code = '900_08'
        
    def Competition_Store(self):
        try:
            self.df_competition_Store = self.DataPullJsonToPandas(self.json_data,"competitionStore")
        except:
            self.error_code = '900_09'
    
    def __call__(self):
        for i in [self.Regional_overview(),
        self.Location_type(),
        self.residentialHousehold(),
        self.passRate(),
        self.backFacilWorker(),
        self.passerBy(),
        self.Store_detail(),
        self.Competition_Store()]:
            if self.error_code != '800':
                return self.error_code
        if self.error_code == "800":
            return self.error_code,self.df_Regional_overview,self.df_Location_type, self.df_residentialHousehold,self.df_passRate,self.df_backFacilWorker,self.df_passerBy,self.df_Store_detail,self.df_competition_Store