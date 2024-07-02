import pandas as pd
import yaml
import json
import requests
import pyproj
import numpy as np
import re

"""
주소기반 데이터
오픈메이트 데이터
외부 데이터 수집을 위한 코드입니다 (2024 년 5월 31일 이후 작성)
2024년 6월 5일
SEG데이터는 원천이 아닌곳에서 발생하므로, 추후 Preprocess 절차로 넣을 예정임
"""

pd.options.mode.copy_on_write = True

# Static Method 에서 활용하는 변수이므로 글로벌 변수로 선언하여 활용함
# 원천 데이터에서 필요한 파라미터 불러오기
global _cfg
with open(r'./config/config_OriginData.yaml','r',encoding='utf-8') as f:
    _cfg = yaml.load(f,Loader=yaml.FullLoader)

# 정의된 column 불러오기
global _cfg_columns
with open(r'./config/config_ExternalData_column.yaml','r',encoding='utf-8') as f:
    _cfg_columns = yaml.load(f,Loader=yaml.FullLoader)
    
# API 설정 값 불러오기
global _cfg_API
with open(r'./config/config_ExternalData_API.yaml','r',encoding='utf-8') as f:
    _cfg_API = yaml.load(f,Loader=yaml.FullLoader)
    
class Data_ExternalData:
    """
    주소 데이터 기반 좌표 기반의 데이터 생성
    input Data : Origin 데이터 중 주소 관련 딕셔너리, distance (조회 거리)
    원천 : 오픈메이트
    추출 데이터 : 아파트, 버스, 인구추정, 학교, 주변점포,지하철, 기차역 관련 데이터
    """
    def __init__(self,*data,dist:int=150):
        """
        초기 입력데이터 중 주소와 관련된 데이터를 활용함
        입력 데이터 : data (초기 Tuple로 입력, 각 요소는 데이터프레임으로 구성됨)
        출력 데이터 : 데이터 프레임 묶음 (차후 입력시 Tuple로 입력됨)
        """
        # 에러 코드 처리를 위한 configure 파일 활용
        with open(r"./config/config_errorcode.yaml","r",encoding="utf-8") as e:
            self._cfg_error = yaml.load(e,Loader=yaml.FullLoader)
        # 데이터 입력이 tuple임에 따라, 데이터를 재추출함
        self.data = data[0]
        try:
            # OriginData에서 에러처리가 되어 리턴시 self.data는 str으로 리턴됨
            if isinstance(self.data,str):
                self.error_code = self.data
                # 이에 따라, self.eror_code를 바로 리턴하도록 되어있음.
            # data[0] 으로 추가 추출 시 tuple로 리턴됨에 따라, 조건문은 하기와 같이 설정
            elif (isinstance(self.data,tuple)) & (self.data[0] == "800"):
                self.error_code = self.data[0] # 에러코드 정의 (정상처리이므로 800으로 넘어올 것임)
                self.dict_Reginal_overview = self.data[1] # 지역개요 변수 가져오기
                self.dist = dist # 주변 반경 설정 (별도 변경없을 경우 150m로설정됨)
                # 오픈메이트 정보 활용 
                # 아파트 정보
                self.apart_df = pd.read_parquet(r"./Data/OpenMateTable/apt.parquet")
                # 버스터미널 정보
                self.bus_df = pd.read_parquet(r"./Data/OpenMateTable/bus.parquet")
                # 인구수 정보
                self.pop_df= pd.read_parquet(r"./Data/OpenMateTable/pop.parquet")
                # 학교 정보
                self.school_df= pd.read_parquet(r"./Data/OpenMateTable/school.parquet")
                # 지하철 정보
                self.subway_df= pd.read_parquet(r"./Data/OpenMateTable/subway.parquet")
                # 기차역 정보
                self.train_df= pd.read_parquet(r"./Data/OpenMateTable/train.parquet")
                # 상권 정보 
                self.store_df= pd.read_parquet(r"./Data/OpenMateTable/store.parquet")
        except:
            self.error_code = '910_01' # 상기 에러 발생시 910_01 리턴
            
    @staticmethod
    def Convert_Aixs_WGS84_KATEC_Method(long,lat):
        """
        Class Method 이외의 간단한 전처리용도의 좌표계 변환
        long : 경도
        lat : 위도
        WGS84 => KATEC
        """
        KATEC = _cfg["Coordinate_Setting"]["KATEC"] # 카텍 좌표계 세팅값
        WGS84 = _cfg["Coordinate_Setting"]["WGS84"] # WGS84 좌표계 세팅값
        transformer = pyproj.Transformer.from_crs(WGS84,KATEC) # 두 세팅을 기준으로 클래스 생성
        final = transformer.transform(long,lat) # 클래스 기준 변환 (입력 경도,위도 순)
        x_axis = final[0] # X 좌표
        y_axis = final[1] # Y 좌표
        return x_axis,y_axis
    
    @staticmethod
    def convert_sido_name(name):
        """
        시/도 명칭을 단순 명칭으로 변경함
        Segment할 때 사용하는 변수 변환
        초기 리턴값은 서울특별시 등으로 되어있으나, 특별시 등을 제외하고 서울, 전남, 전북등으로 리턴
        """
        if name in _cfg_API["Convert_Sido"].keys():
            new_sido = _cfg_API["Convert_Sido"][name]
            return new_sido
        else:
            return name
        
    @staticmethod
    def filter_by_rectangle(df,x_axis,y_axis,dist):
        """
        사각범위 내 filter
        """
        # X값 최대 최소 만들기
        X_min = x_axis-dist
        X_max = x_axis+dist
        # Y값 최대 최소 만들기
        Y_min = y_axis-dist
        Y_max = y_axis+dist
        # 각 df 별 해당 구간 내 (사각형 기준) 존재하는 데이터들 추출 로직
        result = df.loc[
        ((df['str_xcoor'] >= X_min) &
        (df['str_xcoor'] <= X_max) &
        (df['str_ycoor'] >= Y_min) &
        (df['str_ycoor'] <= Y_max))
        ]
        return result
    
    def Make_Address_Coordinate(self):
        """
        주소를 좌표로 변환
        1번 로직 : 신주소 기반의 좌표 조회
        2번 로직 : 구주소 기반의 좌표 조회
        데이터 원천 : 카카오 지도 검색 API
        결과 : self.long(경도), self.lat(위도)
        """
        try:
            # 입력된 데이터 중 도로명 주소로 검색을 진행
            Final_Address = self.dict_Reginal_overview["basicsAddr"] + " " +self.dict_Reginal_overview["detailAddr"]
            Final_Address = Final_Address[0]
            if "," in str(Final_Address):
                Final_Address = str(Final_Address).split(",")[0]
            url = _cfg_API["KAKAO"]["KAKAO_ULR_latlong"]
            headers = {"Authorization": _cfg_API["KAKAO"]["KAKAO_Setting_latlong"]["key"]}
            params = {"query":Final_Address}
            self.requests_result = requests.get(url,headers=headers,params=params)
            # 1번 로직 (도로명 주소 정상 처리시 위경도로 바로 리턴함)
            if (self.requests_result.status_code  == 200) & (json.loads(self.requests_result.text)["documents"] !=[]):
                self.result = json.loads(self.requests_result.text)
                self.long,self.lat = self.result["documents"][0]["address"]["x"],self.result["documents"][0]["address"]["y"]
            else: # 2번 로직 (도로명 주소 비정상 처리시 구주소(번지,호)를 기준으로 2차 처리)
                Address = self.dict_Reginal_overview["oldAddr"][0]
                if "," in str(Address):
                    Address = str(Address).split(",")[0]
                old_ADDR_copile = re.compile(r".*(번지|호)$")
                old_ADDR_copile_parsing = old_ADDR_copile.match(Address)
                if old_ADDR_copile_parsing==None:
                    param = {"query":Address}
                    self.result = json.loads(str(requests.get(url, headers=headers,params=param).text))
                    self.long,self.lat = self.result["documents"][0]["address"]["x"],self.result["documents"][0]["address"]["y"]
                elif len(old_ADDR_copile_parsing.group(0)) > 0 :
                    Address = old_ADDR_copile_parsing.group(0)
                    param = {"query":Address}
                    self.result = json.loads(str(requests.get(url, headers=headers,params=param).text))
                    self.long,self.lat = self.result["documents"][0]["address"]["x"],self.result["documents"][0]["address"]["y"]
                else: # 만약 최종적으로 리턴되는 위경도 좌표가 없을 경우 에러 발생
                    self.error_code = '910_02'
                    return self.error_code
        except:
            self.error_code = '910_02'
            return self.error_code
    
    def Convert_Aixs_WGS84_KATEC(self):
        """
        주소 기반 좌표 추출 WGS84 좌표계임 (위경도 좌표계)
        => KATEC 좌표계로 변환 코드 (네비게이션 지도와 유사)
        self.x_axis, self.y_axis 를 기반으로 OpenMate 데이터 추출
        """
        try:
            KATEC = _cfg["Coordinate_Setting"]["KATEC"] 
            WGS84 = _cfg["Coordinate_Setting"]["WGS84"]
            transformer = pyproj.Transformer.from_crs(WGS84,KATEC)
            final = transformer.transform(self.long,self.lat)
            self.x_axis = final[0] 
            self.y_axis = final[1]
        except:
            self.error_code = '910_03'
            return self.error_code
        
    def Apart_Preprocess_Old(self):
        """
        오픈메이트 아파트 관련 데이터 X,Y 좌표 기반 추출 (구)
        """
        try:
            # filter_by_rectangle 해당 함수를 기준으로 150m 사각 필터링 진행
            result = self.filter_by_rectangle(self.apart_df,self.x_axis,self.y_axis,self.dist)
            self.APT_result_old = pd.DataFrame(result.sum()).T.drop(columns=["str_xcoor","str_xcoor"])
        except:
            self.error_code = '910_04'
            return self.error_code
        
    def Bus_Preprocess_Old(self):
        """
        오픈메이트 버스 터미널 관련 데이터 X,Y 좌표 기반 추출 (구)
        """
        try:
            # 아파트와 동일한 방식으로 진행
            self.bus_result_old = pd.DataFrame()
            result = self.filter_by_rectangle(self.bus_df,self.x_axis,self.y_axis,self.dist)
            self.bus_result_old["bus_count"] = [len(result)]
        except:
            self.error_code = '910_05'
            return self.error_code
        
    def Pop_Preprocess_Old(self):
        """
        오픈메이트 인구수 정보 관련 데이터 X,Y 좌표 기반 추출
        """
        try:
            # 버스정류장과 동일한 방식으로 진행행
            result = self.filter_by_rectangle(self.pop_df,self.x_axis,self.y_axis,self.dist)
            self.pop_result_old = pd.DataFrame(result.sum()).T.drop(columns=["str_xcoor","str_xcoor"])
        except:
            self.error_code = "910_06"
            return self.error_code
        
    def School_Preprocess_Old(self):
        """
        오픈메이트 학교 정보 관련 데이터 X,Y 좌표 기반 추출 (구)
        """
        try:
            # 마찬가지로 진행함
            result = self.filter_by_rectangle(self.school_df,self.x_axis,self.y_axis,self.dist)
            result = result[["SchoolName","Student"]]
            self.school_result_old = pd.DataFrame()
            # 학교 숫자 별도 추출
            self.school_result_old["School_Count"] = [len(result)]
            # 학생 수 별도 추출
            self.school_result_old["Student_Count"] = result[["Student"]].sum().values
        except:
            self.error_code = "910_07"
            return self.error_code

    def Subway_Preprocess_Old(self):
        """
        오픈 메이트 지하철 정보 추출
        """
        try:
            # 학교와 동일한 방식으로 활용
            self.subway_result_old = pd.DataFrame()
            result = self.filter_by_rectangle(self.subway_df,self.x_axis,self.y_axis,self.dist)
            self.subway_result_old["Subway_count"] = [len(result)]
            self.subway_result_old["Subway_Passenger"] = result[["DayMeanPop"]].sum().values
        except:
            self.error_code = "910_08"
            return self.error_code

    def Train_Preprocess_Old(self):
        """
        기차역 추출 (구)
        """
        try:
            # 지하철과 동일한 방식으로 진행
            self.train_result_old = pd.DataFrame()
            result = self.filter_by_rectangle(self.train_df,self.x_axis,self.y_axis,self.dist)
            self.train_result_old["train_count"] = [len(result)]
        except:
            self.error_code = "910_09"
            return self.error_code
        
    def Store_Preprocess_Old(self):
        """
        인근 상권 데이터 추출
        """
        try:
            result = self.filter_by_rectangle(self.store_df,self.x_axis,self.y_axis,self.dist)
            # 업종 코드를 기준으로 그룹바이 하여, 주변 상권에 대한 검색 진행
            self.store_result_old = result.groupby("UPJONG2_CD").agg({"Name":"count"}).T.reset_index(drop=True)
            list_upjong = _cfg_columns["list_upjong"]
            # 데이터 프레임의 칼럼을 맞추기 위해서 진행...
            if len(self.store_result_old) != len(list_upjong):
                for i in list_upjong:
                    if i not in self.store_result_old.columns:
                        self.store_result_old[i] = 0
        except:
            self.error_code = '910_10'
            return self.error_code
                    
    ######################신규데이터############################
    
    def KAKAO_data_keyword(self):
        """
        카카오 키워드 검색 (반경 검색)
        """
        try:
            # 카카오 API 검색을 위한 세팅 진행
            # 컨피그 파일에서 쿼리 검색에 필요한 검색어 키 dictionary 불러오기
            self.keyword_result = dict(_cfg_API["KAKAO"]["KAKAO_Setting_Keyword"]["query_dict"])
            # url 불러오기 (API 요청 url)
            url = _cfg_API["KAKAO"]["KAKAO_URL_keyword"]
            # 해더 불러오기 (인증키)
            header = {"Authorization" : _cfg_API["KAKAO"]["KAKAO_Setting_Keyword"]["key"]}
            # 각 쿼리키를 반복하여 요청하면서, 주변의 상권정보를 개수로 카운트함.
            for i in list(_cfg_API["KAKAO"]["KAKAO_Setting_Keyword"]["query_list"]):
                param = {"query":i,"x":self.long,"y":self.lat,"radius":self.dist}
                requset_result = requests.get(url,
                                    headers=header,
                                    params=param)
                if (requset_result.status_code == 200) & ("meta" in json.loads(requset_result.text).keys()):
                    result = int(json.loads(requset_result.text)["meta"]["total_count"])
                    if i in ["마트","편의점"]: # 마트 편의점 검색어는 경쟁점으로 분류 등등... 조건문에 맞게 뿌려줌
                        self.keyword_result["경쟁점"] += result
                    elif i in ["학원","교육"]: self.keyword_result["교육"] += result
                    elif i in ["문화시설","공공기관","공원"]: self.keyword_result["공공시설"] += result
                    elif i in ["관광명소","관광"]: self.keyword_result["관광"] += result
                    elif i in ["음식점","숙박","카페","술집"]: self.keyword_result["번화가"] += result
                    elif i in ["병원"]: self.keyword_result["병원"] += result
                    elif i in ["빌라"]: self.keyword_result["빌라"] += result
                    elif i in ["오피스텔"]: self.keyword_result["오피스텔"] += result
                    else:
                        self.keyword_result["오피스"] += result
        except:
            self.error_code = '910_11'
            return self.error_code
    
    def APT_data_new(self):
        """
        오픈메이트 신규 데이터 기반으로 한 1차 search
        입주 예정 아파트 탐색 (24년 ~ 25년 예정)
        """
        try:
            # 칼럼 목록 불러오기
            self.apt_result_new = _cfg_columns["apt_result_new"]
            # 저장된 데이터 파일 불러오기
            apt_df=pd.read_parquet(r"./Data/NewData/aptinfo_columnschange.parquet")
            # 저장된 데이터파일에서 좌표값을 기준으로 데이터 추출
            apt_df["Distance"] = np.sqrt((apt_df["X좌표"] - self.x_axis)**2 + (apt_df["Y좌표"] - self.y_axis)**2)
            final_apt = apt_df.loc[apt_df["Distance"]<=self.dist]
            # 조건문 기준으로 데이터 정렬
            if len(final_apt) > 0:
                for i in self.apt_result_new.keys():
                    self.apt_result_new[i] += float(final_apt[i].sum())
                forecast_apt = pd.read_csv(r"./Data/NewData/forecast_apt.csv").reset_index(drop=True)
                forecast_apt[["New_x","New_y"]] = forecast_apt.apply(lambda x:self.Convert_Aixs_WGS84_KATEC_Method(x["x"],x["y"]),axis=1,result_type="expand")
                forecast_apt["final_gap"] = np.sqrt((forecast_apt["New_x"] - self.x_axis)**2 + (forecast_apt["New_y"] - self.y_axis)**2)            
                forecastapt_final_df = forecast_apt.loc[forecast_apt["final_gap"]<=self.dist].copy()
                self.apt_result_new["APT_30"] += forecastapt_final_df["세대수"].sum()
            else:
                forecast_apt = pd.read_csv(r"./Data/NewData/forecast_apt.csv").reset_index(drop=True)
                forecast_apt[["New_x","New_y"]] = forecast_apt.apply(lambda x:self.Convert_Aixs_WGS84_KATEC_Method(x["x"],x["y"]),axis=1,result_type="expand")
                forecast_apt["final_gap"] = np.sqrt((forecast_apt["New_x"] - self.x_axis)**2 + (forecast_apt["New_y"] - self.y_axis)**2)            
                forecastapt_final_df = forecast_apt.loc[forecast_apt["final_gap"]<=self.dist].copy()
                self.apt_result_new["APT_30"] += forecastapt_final_df["세대수"].sum()
        except:
            self.error_code = '910_12'
            return self.error_code
        
    def POP_data_new(self):
        """
        거주인구 (오픈메이트 최신버전)
        최종적으로 인풋할때 해당 데이터를 인풋함 (기존 데이터는 삭제)
        """
        try:
            self.pop_result_new = _cfg_columns["pop_result_new"]
            pop_df=pd.read_parquet(r"./Data/NewData/pop.parquet.gzip",engine="pyarrow")
            pop_df["Distance"] = np.sqrt((pop_df["X좌표"] - self.x_axis)**2 + (pop_df["Y좌표"] - self.y_axis)**2)
            final_pop = pop_df.loc[pop_df["Distance"]<=self.dist].drop(columns=["Distance","X좌표","Y좌표"])
            if len(final_pop) != 0 :
                grouped_final_pop = final_pop.groupby("아파트/주택구분").sum().reset_index().melt(id_vars=["아파트/주택구분"])
                grouped_final_pop["New_col"] = grouped_final_pop["아파트/주택구분"] + grouped_final_pop["variable"]
                grouped_final_pop.drop(columns=["아파트/주택구분","variable"],inplace=True)
                grouped_final_pop.loc[(grouped_final_pop["New_col"].str.contains("인구수남|인구수여")&(~grouped_final_pop["New_col"].isin(["A인구수남","H인구수남","V인구수남","V인구수여","A인구수여","H인구수여"])))]
                grouped_final_pop_dict = grouped_final_pop.set_index("New_col").to_dict()["value"]
                for i in grouped_final_pop_dict.keys():
                    self.pop_result_new[i] += round(grouped_final_pop_dict[i],2)
        except:
            self.error_code = '910_14'
            return self.error_code
        
    def find_total_search_upmyundong(self):
        """
        읍면동 기준의 데이터들을 추출
        통계청 API를 활용하며, 인풋 데이터는 오픈예정 점포의 데이터들을 활용함
        """
        try:
            valid_key = requests.get(_cfg_API["Public"]["StatisticsKorea"]["Valid_key_url"],
                    params={"consumer_key":_cfg_API["Public"]["StatisticsKorea"]["sgis_service_id"],
                            "consumer_secret":_cfg_API["Public"]["StatisticsKorea"]["sgis_security_key"]},verify=False)
            if valid_key.status_code == 200:
                valid_key_accestoken = json.loads(valid_key.text)["result"]["accessToken"]
                upmyundong_cd = requests.get(_cfg_API["Public"]["StatisticsKorea"]["cd_serach_url"],
                                            params={"accessToken":valid_key_accestoken,
                                                    "x_coor":self.long,
                                                    "y_coor":self.lat,
                                                    "addr_type":20},verify=False)
                if upmyundong_cd.status_code == 200:
                    self.upmyundong_cd_text = json.loads(upmyundong_cd.text)["result"][0]
                    final_region_code = self.upmyundong_cd_text["sido_cd"] + self.upmyundong_cd_text["sgg_cd"] + self.upmyundong_cd_text["emdong_cd"]
                    worker_result = requests.get(_cfg_API["Public"]["StatisticsKorea"]["worker_serach_url"],
                                params={"accessToken":valid_key_accestoken,
                                        "year":2021,
                                        "adm_cd":final_region_code,
                                        "low_search":0},verify=False)
                    if worker_result.status_code == 200:
                        worker_result_text = json.loads(worker_result.text)["result"]
                        self.public_StatisticsKorea_new = worker_result_text[0]
                    else:
                        self.error_code = '910_15'
                else: 
                    self.error_code = '910_15'
            else: 
                self.error_code = '910_15'
        except:
            self.error_code = '910_15'
            return self.error_code

    def find_school_new(self):
        """
        주변 학교 관련 데이터 검색
        학생수, 교원수, 학교수 데이터 추출
        """
        try:
            self.school_new = _cfg_columns["school_result_new"]
            df_school = pd.read_parquet(r"./Data/NewData/school.parquet.gzip",engine="pyarrow")
            df_school["Distance"] = np.sqrt((df_school["X좌표"] - self.x_axis)**2 + (df_school["Y좌표"] - self.y_axis)**2)
            final_df_school = df_school.loc[df_school["Distance"]<=self.dist].drop(columns=["Distance","Y좌표"])
            if len(final_df_school) > 0:
                final_df = final_df_school.groupby("학교구분").agg({"X좌표":"count","학생수":"sum","교원수":"sum"}).rename(columns={"X좌표":"Cnt","학생수":"StuCnt","교원수":"TeaCnt"}).reset_index().melt(id_vars="학교구분")
                final_df["New"] = final_df["학교구분"] + final_df["variable"]
                final_df.drop(columns = ["학교구분","variable"],inplace=True)
                final_df.set_index("New",inplace=True)
                if len(final_df) > 0 :
                    final_df_dict = final_df.to_dict()["value"]
                    for i in final_df_dict.keys():
                        self.school_new[i] += final_df_dict[i]
        except:
            self.error_code = '910_16'
            return self.error_code

    def Segment_data_search(self):
        """
        세그먼트 데이터 찾기 from 김영욱M
        각 지역별로 세그먼트 되어있는 데이터를 찾아서 추출함
        기존 로직 대비 개선된 로직이며, 편한 로직으로 개선함(Ver2.0 참고)
        """
        try:
            self.final_seg_result = {}
            df_Seg = pd.read_csv(r"./Data/SegTable/SegDataOrigin.csv",encoding="cp949").fillna("")
            addr_1 = self.upmyundong_cd_text["sido_nm"]
            addr_2 = self.upmyundong_cd_text["sgg_nm"]
            addr_3 = self.upmyundong_cd_text["emdong_nm"]
            self.addr_1 = self.convert_sido_name(addr_1)
            df_result_1 = df_Seg.loc[(df_Seg["EMD_KOR_NM"]==addr_3)&(df_Seg["SIG_KOR_NM"]==addr_2)&(df_Seg["CTP_KOR_NM"]==self.addr_1),"SEGMENT"]
            df_result_2 = df_Seg.loc[(df_Seg["SIG_KOR_NM"]==addr_2)&(df_Seg["CTP_KOR_NM"]==self.addr_1),"SEGMENT"]
            df_result_3 = df_Seg.loc[(df_Seg["CTP_KOR_NM"]==self.addr_1),"SEGMENT"]
            if len(df_result_1) == 1:
                self.final_seg_result["seg"] = df_result_1.to_numpy()[0]
            elif (len(df_result_1) == 0) & (len(df_result_2) > 0) :
                self.final_seg_result["seg"] = df_result_2.to_numpy()[-1]
            elif (len(df_result_1) == 0) & (len(df_result_2) == 0) & (len(df_result_3)>0) :
                self.final_seg_result["seg"] = df_result_3.to_numpy()[-1]
            else: # 강제 인풋
                self.final_seg_result["seg"] = "SegB"
            # print(df_result_1,df_result_2,df_result_3)
            # if len(df_result_1) == 1:
            #     self.final_seg_result["seg"] = df_result_1.to_numpy()[0]
            # elif len(df_result_2) ==1:
            #     self.final_seg_result["seg"] = df_result_2.to_numpy()[0]
            # elif len(df_result_3) ==1:
            #     self.final_seg_result["seg"] = df_result_3.to_numpy()[0]
        except:
            self.error_code = '910_17'
            return self.error_code

            
    def Trafficcard_bus(self):
        """
        버스 인구 탐색
        데이터 원천 : 교통카드 빅데이터 시스템
        해당 데이터를 파이프라인으로 만들어 데이터 획득
        데이터 원천 코드 : Make_SubwayBus_PopData.ipynb 참고
        """
        try:
            self.df_bus_new = pd.DataFrame(_cfg_columns["bus_result_new"],index=[0])
            df_search_bus_station = pd.read_csv(r"./Data/NewData/Search_Bus_Station_Step1.csv",index_col=0)
            df_search_pop = pd.read_csv(r"./Data/NewData/Search_Bus_Station_Step2_Pop.csv",index_col=0)
            df_search_bus_station["distance"] = np.sqrt((df_search_bus_station["x_axis"]-self.x_axis)**2 + (df_search_bus_station["y_axis"]-self.y_axis)**2)
            final_search_bus_station = df_search_bus_station.loc[df_search_bus_station["distance"] <= self.dist,["정류장명","depth1"]]
            if len(final_search_bus_station) == 0:
                self.df_bus_new["BusCnt"] = 0
            else:
                station_nm_duplicate = final_search_bus_station[["정류장명","depth1"]].value_counts()
                No_Station = final_search_bus_station[["정류장명","depth1"]].value_counts().sum()
                duplicate_list = station_nm_duplicate[station_nm_duplicate>=2].index.to_list()
                single_list = station_nm_duplicate[station_nm_duplicate==1].index.to_list()
                if len(duplicate_list) >= 1:
                    duplicate_list_station = [i[0] for i in duplicate_list]
                    duplicate_list_name = [i[1] for i in duplicate_list]
                    df_final_search_duple = df_search_pop.loc[(df_search_pop["sttnNm"].str.contains("|".join(duplicate_list_station)))&(df_search_pop["depth1"].str.contains("|".join(duplicate_list_name)))]
                    if len(df_final_search_duple) > 0 :
                        df_final_search_duple_final = pd.DataFrame(df_final_search_duple[_cfg_columns["bus_result_new"].keys()].sum(axis=0)).T/station_nm_duplicate[station_nm_duplicate>=2].sum()
                        self.df_bus_new = pd.concat([self.df_bus_new,df_final_search_duple_final],ignore_index=True)
                if len(single_list) >= 1:
                    single_list_station = [i[0] for i in single_list]
                    single_list_name = [i[1] for i in single_list]
                    df_final_search_single = df_search_pop.loc[(df_search_pop["sttnNm"].str.contains("|".join(single_list_station)))&(df_search_pop["depth1"].str.contains("|".join(single_list_name)))]
                    if len(df_final_search_single) > 0:
                        df_final_search_single_final = pd.DataFrame(df_final_search_single[_cfg_columns["bus_result_new"].keys()].sum(axis=0)).T
                        self.df_bus_new = pd.concat([self.df_bus_new,df_final_search_single_final],ignore_index=True)
                self.df_bus_new.fillna(0,inplace=True)
                self.df_bus_new = pd.DataFrame(self.df_bus_new.sum(axis=0)).T
                self.df_bus_new["BusCnt"] = 0
                self.df_bus_new["BusCnt"] += No_Station
                # if len(station_nm_duplicate_double) >= 1:
                #     double_list = station_nm_duplicate_double.drop_duplicates()
                #     df_final_search_double = df_search_pop.loc[(df_search_pop["sttnNm"].isin(double_list["sttnNm"]))&(df_search_pop["sttnNm"].isin(double_list["depth1"]))]
                #     df_final_search_double_final = df_final_search_double[[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47]].sum(axis=1)
                #     df_final = pd.concat([df_final_search_single_final,df_final_search_double_final],axis=1)
                #     self.df_bus_new = df_final.sum(axis=1)
                #     self.df_bus_new["BusCnt"] = len(final_search_bus_station)
                # else:
                #     self.df_bus_new = df_final_search_single_final[[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47]].sum(axis=1)
                #     self.df_bus_new["BusCnt"] = len(final_search_bus_station)
        except:
            self.error_code = '910_18'
            return self.error_code
                
    def Trafficcard_subway(self):
        """
        지하철 인구 탐색
        bus 와 마찬가지로 데이터 원천에서 별도 데이터로 만들어 구성
        """
        try:
            df_subway_new = pd.DataFrame(_cfg_columns["subway_result_new"],index=[0])
            subway_search_df = pd.read_csv(r"./Data/NewData/Subway_Pop_Final.csv",index_col=0)
            # print(subway_search_df)
            subway_search_df["distance"] = np.sqrt((subway_search_df["x_axis"] - self.x_axis)**2 + (subway_search_df["y_axis"] - self.y_axis)**2)
            final_df = subway_search_df.loc[subway_search_df["distance"]<=self.dist]
            if len(final_df) == 0:
                self.df_subway_new = df_subway_new
                self.df_subway_new["SubwayCnt"] = 0
            else:
                self.df_subway_new = pd.DataFrame(final_df[_cfg_columns["subway_result_new"].keys()].sum()).T     
                self.df_subway_new["SubwayCnt"] = len(final_df)
        except:
            self.error_code = '910_19'
            return self.error_code
        
    def __call__(self):
        if self.error_code != '800':
            return self.error_code
        else:
            for i in (self.Make_Address_Coordinate(),
                self.Convert_Aixs_WGS84_KATEC(),
                self.Apart_Preprocess_Old(),
                self.Bus_Preprocess_Old(),
                self.Pop_Preprocess_Old(),
                self.Subway_Preprocess_Old(),
                self.Train_Preprocess_Old(),
                self.School_Preprocess_Old(),
                self.Store_Preprocess_Old(),
                self.KAKAO_data_keyword(),
                self.APT_data_new(),
                self.POP_data_new(),
                self.find_total_search_upmyundong(),
                self.find_school_new(),
                self.Segment_data_search(),
                self.Trafficcard_bus(),
                self.Trafficcard_subway()):
                if i in self._cfg_error["ExternalData"]:
                    self.error_code = i
                    break
            if self.error_code in self._cfg_error["ExternalData"]:
                return self.error_code
            else:
                return self.error_code,self.APT_result_old,self.bus_result_old,self.pop_result_old,self.school_result_old,self.subway_result_old,self.train_result_old,self.store_result_old,self.keyword_result,self.apt_result_new,self.pop_result_new,self.public_StatisticsKorea_new,self.school_new,self.final_seg_result,self.df_bus_new,self.df_subway_new