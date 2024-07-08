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
# pd.options.mode.copy_on_write = True # 판다스 에러 제거
# pd.set_option('future.no_silent_downcasting', True)

class Data_OriginData:
    """
    Input : json
    output : pd.DataFrame (many)
    해당 클래스의 활용 용도 : 초기 입력 데이터에서 필요한 데이터만 추출 및 정리
    입력된 Origin 데이터 (RFC 입력 데이터) 를 정렬하여 각 타이틀 단위로 리턴함
    입력 데이터 원천 : 점포개발시스템
    """
    def __init__(self,input):
        """
        init 함수는 Json을 불러오는 용도로 사용
        점포개발시스템에서 Json으로 데이터가 넘어옴
        해당 데이터를 변수화 시켜 사용함
        """
        
        # 초기값 설정 (config 파일로 관리)
        with open(r'./config/config_OriginData.yaml','r',encoding='utf-8') as f:
            self._cfg = yaml.load(f,Loader=yaml.FullLoader) 
        with open(r"./config/config_errorcode.yaml","r",encoding="utf-8") as e:
            self._cfg_error = yaml.load(e,Loader=yaml.FullLoader)
            
        self.error_code = '800' # 800 에러코드는 정상 에러코드임
        # json 데이터 읽어오기
        try:
            if isinstance(input,dict):
                self.json_data = input
            elif len(input) < 100: # 테스트용을 위한 Json 로드 방법 (파일단위, 입력 자체가 100글자 이내라 한정해놓은것임)
                with open(input,"r",encoding="utf-8") as f: 
                    self.json_data = json.load(f) 
            else: # 실제 운영단위에서 이용하는 방법
                self.json_data = json.loads(input)
        except:
            self.error_code = '900_01' # Json 로드 에러시 900_01 에러 발생
    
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
        """
        지역 개요 데이터 불러오기
        """
        try:
            dict_Reginal_overview = {} # 사전 정의
            print(self.json_data)
            for i in self._cfg["Origin_Data"]["Regional_overview"]:
                if i in self.json_data.keys():
                    dict_Reginal_overview[i] = self.json_data[i] # 사전값을 매핑함
            self.df_Regional_overview = pd.DataFrame(dict_Reginal_overview,index=[0]) # 데이터프레임으로 변경
            excluded_col = [i for i in self.df_Regional_overview.columns.to_list() if i not in self._cfg["Origin_Data"]["Regional_overview"]] 
            self.df_Regional_overview.loc[0,excluded_col] = None # 누락칼럼에 대해서 None 대입
        except:
            self.error_code = '900_02' # 에러발생시 900_02 리턴
            return self.error_code
        
    def Location_type(self):
        """
        100점을 기준으로 나눈 Location 값을 각각 찾아서 데이터프레임화 시킴
        상기 Regional_overview 동일한 로직으로 동작함
        """
        try:
            dict_Location_type = {}
            for i in self._cfg["Origin_Data"]["Location_type"]:
                if i in self.json_data.keys():
                    dict_Location_type[i] = self.json_data[i] # 사전값을 매핑함
            self.df_Location_type = pd.DataFrame(dict_Location_type,index=[0])
            excluded_col = [i for i in self.df_Location_type.columns.to_list() if i not in self._cfg["Origin_Data"]["Location_type"]] 
            self.df_Location_type.loc[0,excluded_col] = None
        except:
            self.error_code = '900_03' # 에러 발생시 900_03 리턴
            return self.error_code
    
    def residentialHousehold(self):
        """
        거주 인수 관련 데이터 추출
        """
        try: # DataPullJsonToPandas 의 static 함수를 활용하여 Json에서 해당 값만 추출
            self.df_residentialHousehold = self.DataPullJsonToPandas(self.json_data,"residentialHousehold")
        except:
            self.error_code = '900_04' # 에러 발생시 900_04 리턴
            return self.error_code

    def passRate(self):
        """
        통과율 데이터 추출
        """
        try:
            # residentialHousehold 와 동일한 로직
            self.df_passRate = self.DataPullJsonToPandas(self.json_data,"passRate")
        except:
            self.error_code = '900_05'
            return self.error_code
        
    def backFacilWorker(self):
        """
        주변 근무인수 데이터 추출
        """
        try:
            # residentialHousehold 와 동일한 로직
            self.df_backFacilWorker = self.DataPullJsonToPandas(self.json_data,"backFacilWorker")
        except:
            self.error_code = '900_06'
            return self.error_code
        
    def passerBy(self):
        """
        통행인 데이터 추출
        """
        try:
            # residentialHousehold 와 동일한 로직
            self.df_passerBy = self.DataPullJsonToPandas(self.json_data,"passerBy")
        except:
            self.error_code = '900_07'
            return self.error_code
    
    def Store_detail(self):
        """
        점포 상세 데이터 추출
        """
        try:
            # Location_type 함수와 동일한 로직
            store_columns_list = self._cfg["Origin_Data"]["Store_detail"]
            dict_Store_detail = {}
            for i in store_columns_list:
                if i in self.json_data.keys():
                    dict_Store_detail[i] = self.json_data[i]
            self.df_Store_detail = pd.DataFrame(dict_Store_detail,index=[0])
            excluded_col = [i for i in self.df_Store_detail.columns.to_list() if i not in store_columns_list] 
            self.df_Store_detail[excluded_col] = None
            if len(self.df_Store_detail.columns) != len(store_columns_list):
                self.error_code = '900_08'
                return self.error_code
        except:
            self.error_code = '900_08'
            return self.error_code
        
    def Competition_Store(self):
        """
        경쟁점 데이터 추출
        """
        try:
            if len(self.json_data["competitionStore"]) == 0:
                self.df_competition_Store = pd.DataFrame()
            else:   
                self.df_competition_Store = self.DataPullJsonToPandas(self.json_data,"competitionStore")
        except:
            self.error_code = '900_09'
            return self.error_code
    
    def __call__(self):
        """
        데이터 추출을 위한 각 로직 실행
        """
        for i in [self.Regional_overview(),
        self.Location_type(),
        self.residentialHousehold(),
        self.passRate(),
        self.backFacilWorker(),
        self.passerBy(),
        self.Store_detail(),
        self.Competition_Store()]:
            if i in self._cfg_error["OriginData"]:
                self.error_code = i
                break
        if self.error_code in self._cfg_error["OriginData"]:
            return self.error_code
        else:
            return self.error_code,self.df_Regional_overview,self.df_Location_type, self.df_residentialHousehold,self.df_passRate,self.df_backFacilWorker,self.df_passerBy,self.df_Store_detail,self.df_competition_Store