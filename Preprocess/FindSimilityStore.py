"""
유사점 점포 Search 로직 구현 및 전처리 과정 구현 => Preprocess_total 내에서 모두 사용되는 함수
"""
import re
import pandas as pd
import requests
import numpy as np 
from sklearn.preprocessing import StandardScaler
import yaml
import json

# 글로벌 변수 정의
# _cfg = config 파일 (config 파일 내 모든 설정 값 저장되어있음)
global _cfg
with open(r'./config.yaml','r',encoding='utf-8') as f:
    _cfg = yaml.load(f,Loader=yaml.FullLoader)


def Make_Coordinate(input:list):
    """
    Input : Origin Data Frame (주소가 포함된 데이터 필요)
    Output : 주소 => KATEC 좌표계로 변환 
    """
    df = input[0]
    error_code = input[1]
    if error_code in ["900","901"]: # 에러코드에 따른 전처리 방식 선택 / 900 : 정상 입력, 901 : 필수치 외 결측치 발생 (결과 정상)
        Df_Address = df.copy()
        Address = Df_Address["basicsAddr"].values[0] + " " + Df_Address["detailAddr"].values[0]
        url = _cfg["APIURL"] + Address
        headers = {"Authorization": _cfg["APISetting"]["key"]}
        result = json.loads(str(requests.get(url, headers=headers).text))
        if result["documents"] != []:
            return [[result['documents'][0]["address"]["x"],result['documents'][0]["address"]["y"]],error_code]
        else: 
            Address = Df_Address["oldAddr"]
            old_ADDR_copile = re.compile(r"(.+[0-9]+번지|호$)")
            old_ADDR_copile_parsing = old_ADDR_copile.match(Address[0])
            if old_ADDR_copile_parsing==None:
                result = json.loads(str(requests.get(url, headers=headers).text))
                url = _cfg["APIURL"] + Address
                return [[result['documents'][0]["address"]["x"],result['documents'][0]["address"]["y"]],error_code]
            elif len(old_ADDR_copile_parsing.group(0)) > 0 :
                Address = old_ADDR_copile_parsing.group(0)
                url = _cfg["APIURL"] + Address
                result = json.loads(str(requests.get(url, headers=headers).text))
                return [[result['documents'][0]["address"]["x"],result['documents'][0]["address"]["y"]],error_code]
            else:
                error_code = '920'
                return [[0,0], error_code] # 주소 검색 결과 조회 불가 
    else: return [[0,0] , error_code]
    

class CountByKATECH:
    """
    KATEC 좌표계 기반 사각범위 필터링 
    """
    def __init__(self,input:list,dist:float=150):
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
        # 클래스 변수 정의
        self.df_total = input[0]
        self.error_code = input[1]
        self.dist = dist

    def filter_by_rectangle(self,df):
        """
        사각범위 내 filter
        """
        X_store = self.df_total["str_xcoor"].values[0]
        Y_store = self.df_total["str_ycoor"].values[0]
        # X값 최대 최소 만들기
        X_min = X_store-self.dist
        X_max = X_store+self.dist
        # Y값 최대 최소 만들기
        Y_min = Y_store-self.dist
        Y_max = Y_store+self.dist
        # 각 df 별 해당 구간 내 (사각형 기준) 존재하는 데이터들 추출 로직
        result = df.loc[
        ((df['str_xcoor'] > X_min) &
        (df['str_xcoor'] < X_max) &
        (df['str_ycoor'] > Y_min) &
        (df['str_ycoor'] < Y_max))
        ]
        return result

    def Apart_Preprocess(self):
        """
        오픈메이트 아파트 관련 데이터 X,Y 좌표 기반 추출
        """
        result = self.filter_by_rectangle(self.apart_df)
        self.APT_result_final = pd.DataFrame(result.sum()).T
        return self.APT_result_final.drop(columns=["str_xcoor","str_xcoor"])

    def Bus_Preprocess(self):
        """
        오픈메이트 버스 터미널 관련 데이터 X,Y 좌표 기반 추출
        """
        self.bus_result_final = pd.DataFrame()
        result = self.filter_by_rectangle(self.bus_df)
        self.bus_result_final["bus_count"] = [len(result)]
        return self.bus_result_final
    
    def Pop_Preprocess(self):
        """
        오픈메이트 인구수 정보 관련 데이터 X,Y 좌표 기반 추출
        """
        result = self.filter_by_rectangle(self.pop_df)
        self.pop_result_final = pd.DataFrame(result.sum()).T
        return self.pop_result_final.drop(columns=["str_xcoor","str_xcoor"])
    
    def School_Preprocess(self):
        """
        오픈메이트 학교 정보 관련 데이터 X,Y 좌표 기반 추출
        """
        result = self.filter_by_rectangle(self.school_df)
        result = result[["SchoolName","Student"]]
        self.school_result_final = pd.DataFrame()
        self.school_result_final["School_Count"] = [len(result)]
        self.school_result_final["Student_Count"] = result[["Student"]].sum().values
        return self.school_result_final
    
    def Subway_Preprocess(self):
        """
        오픈 메이트 지하철 정보 추출
        """
        self.subway_result_final = pd.DataFrame()
        result = self.filter_by_rectangle(self.subway_df)
        self.subway_result_final["Subway_count"] = [len(result)]
        self.subway_result_final["Subway_Passenger"] = result[["DayMeanPop"]].sum().values
        return self.subway_result_final
    
    def Train_Preprocess(self):
        """
        기차역 추출
        """
        self.train_result_final = pd.DataFrame()
        result = self.filter_by_rectangle(self.train_df)
        self.train_result_final["train_count"] = [len(result)]
        return self.train_result_final
    
    def Store_Preprocess(self):
        """
        인근 상권 데이터 추출
        """
        result = self.filter_by_rectangle(self.store_df)
        self.store_result_final = result.groupby("UPJONG2_CD").agg({"Name":"count"}).T.reset_index(drop=True)
        list_upjong = _cfg["list_upjong"]
        if len(self.store_result_final) != len(list_upjong):
            for i in list_upjong:
                if i not in self.store_result_final.columns:
                    self.store_result_final[i] = 0
        return self.store_result_final

    
    def merge_data(self):
        """
        해당 점포 기준 거리 기준 (dist) 에 대한 좌표 값을 기준으로 필터링 진행
        추후 데이터 디버깅을 위한 용도로 각 함수로 별도 구성
        """
        try:
            apt = self.Apart_Preprocess()
            bus = self.Bus_Preprocess()
            pop = self.Pop_Preprocess()
            school = self.School_Preprocess()
            subway = self.Subway_Preprocess()
            train = self.Train_Preprocess()
            store = self.Store_Preprocess()
            final_openmate = pd.concat([apt,bus,pop,school,subway,train,store],axis=1)
            del apt,bus,pop,school,subway,train,store
            return [final_openmate,self.error_code]
        except:
            """
            상기 각각의 데이터 매핑에 대한 에러 발생 시 922 에러 리턴
            수식적 에러에 대한 예외처리이며, 수식적 문제 외의 버그현상 발생 시 추가 처리 예정
            """
            final_openmate = pd.DataFrame(_cfg["OpenMate_Origin"])
            self.error_code = '922'
            return [final_openmate,self.error_code]
    
def Find_Simillity_Store(Input:list):
    """
    input : Df_preprocess 
            오픈 메이트 정보가 매핑된 데이터 사용
    output : 유사점 상위 5개 지점 일평균 매출액 (천원 단위) + 유사도 수준 (클수록 유사한 수준이 높음)
    기존점포들에 대한 정보는 AWS 내 코드로 작성되어있음 (유사점의 경우, 기존점포들을 활용하여 진행)
    """
    try:
        Df_SimillityStore = pd.read_parquet(r'./Data/SimilarityTable/sim_store.parquet').reset_index() # 기존 점포 오픈메이트 데이터 불러오기
        Df_SimillityStore.rename(columns={"index":"crnt_str_nm","origin_bizpl_cd":"str_distn_cd"},inplace=True) #데이터 칼럼 정렬
        Df_preprocess = Input[0].copy() #input 데이터 카피
        error_code = Input[1] # 에러 코드 
        Df_preprocess.reset_index(inplace=True) # Data Index 및 칼럼에 대한 정렬
        Df_preprocess.rename(columns={"rlestCd":"str_distn_cd","rlestNm":"crnt_str_nm"},inplace=True) # 칼럼 명칭 재정의
        Df_preprocess.set_index(["str_distn_cd","crnt_str_nm"],inplace=True) # 인덱스 정의
        
        #기존 지점이있을경우 삭제로직 (기존 점포 삭제 로직)
        Df_SimillityStore = Df_SimillityStore.loc[~Df_SimillityStore["crnt_str_nm"].str.contains(Df_preprocess.index.values[0][1])]
        Df_SimillityStore.set_index(["str_distn_cd","crnt_str_nm"],inplace=True) 
        
        # 두 데이터프레임 간 데이터 칼럼 맞추기 (유사점 점포 데이터 기준)
        Df_compare,Df_origin = Df_SimillityStore.drop(columns=["average_amt"]).align(Df_preprocess,join="left",axis=1)
        # 오픈메이트 데이터가 모두 0인값 제외 (매핑되는 데이터 없음 // 일반입지 점포 기준으로 작업하므로 이에따라 0인 데이터들을 삭제)
        Df_compare = Df_compare.loc[Df_compare.sum(axis=1)!=0]
        # 신규점포에 대한 누락값 0으로 채우기
        Df_origin = Df_origin.fillna(0)
        
        # 2023년 9월 26일 업데이트
        # 오리진 데이터의 각 데이터들이 모두 0일경우 에러 코드 처리 진행 
        if Df_origin.sum(axis=1).values!=0: 
            pass
        elif Df_origin.sum(axis=1).values==0: 
            error_code = '924'
            Df_Top5_Sim = pd.DataFrame(_cfg["Sim_Origin"])
            return [Df_Top5_Sim,error_code]
        
        # 모집단[편의점 전체점포]에 대한 오픈 메이트 데이터를 기준으로, 데이터를 정규화 진행
        scaler = StandardScaler()
        Df_compare_scale = pd.DataFrame(scaler.fit_transform(Df_compare),index=Df_compare.index,columns=Df_compare.columns) # 유사점 비교용 데이터 스케일링
        Df_origin_scale = pd.DataFrame(scaler.transform(Df_origin),index=Df_origin.index,columns=Df_origin.columns) # 입력 점포 데이터 스케일링
        new_data = 1/np.sqrt(np.round(((Df_compare_scale-Df_origin_scale.values).fillna(0)**2).sum(axis=1),2)) # 유사도 계산
        new_data = pd.DataFrame(new_data).sort_values(by=0,ascending=False).head(10) # 유사도 기반 데이터 sorting (순위)
        new_data.columns = ["SimilarityOpenmate"] # 최종 데이터 칼럼 정의
        Top5_Info = Df_SimillityStore.loc[new_data.index,"average_amt"] # 유사점 상위 10개 점포 평균 매출액 추출
        Df_Top5_Sim = pd.concat([new_data,Top5_Info],axis=1) # 유사점 테이블 + 신규 점포 데이터 콘캣
        Df_Top5_Sim.columns=["SimilarityOpenmate","Sales"] # 칼럼 정의 (유사점 점포 제공용)
        Df_Top5_Sim["Sales"] = Df_Top5_Sim["Sales"]/1000 # 최종 판매액 1000원단위로 환산
        return [Df_Top5_Sim,error_code]
    
    except:
        # 유사점 검색 에러 발생시 923 에러 발생
        error_code = '923'
        Df_Top5_Sim = pd.DataFrame(_cfg["Sim_Origin"])
        return [Df_Top5_Sim,error_code]