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
                 dict_Reginal_overview, # 지역 개요 : 사전
                 dict_Location_type, # 입지유형 : 사전
                 df_residentialHousehold, # 주거세대 :데이터프레임
                 df_passRate, # 통과율 : 데이터프레임
                 df_backFacilWorker, # 배후시설 근무인 : 데이터프레임
                 df_passerBy, # 통행인 : 데이터프레임
                 dict_Store_detail, # 점포세부 : 사전
                 df_competition_Store, # 경쟁점 점포 : 데이터프레임
                 APT_result_old, # 아파트 결과 과거 : 데이터프레임 
                 bus_result_old, # 버스 결과 과거 : 데이터프레임
                 pop_result_old, # 인구추정 결과 과거 : 데이터프레임
                 school_result_old, # 학교 결과 과거 : 데이터프레임
                 subway_result_old, #지하철 결과 과거 : 데이터프레임
                train_result_old, # 열차 결과 과거 : 데이터프레임
                store_result_old, # 주변상권 결과 과거 : 데이터프레임
                keyword_result, # 키워드 검색 결과 신규 : 데이터프레임
                apt_result_new, # 아파트 검색 결과 신규 : 데이터프레임
                pop_result_new, # 인구 검색 결과 신규 : 사전
                public_StatisticsKorea_new, # 지역구 정보 : 사전
                school_new, # 학교 결과 신규 : 사전
                final_seg_result, # 세그먼트 결과 신규 : 사전
                df_bus_new, # 버스 승하차인구 결과 신규 : 데이터프레임
                df_subway_new # 지하철 승하차인구 결과 신규 : 데이터프레임
                 ):
        self.df_Reginal_overview = pd.DataFrame(dict_Reginal_overview,index=[0])
        self.df_Location_type = pd.DataFrame(dict_Location_type,index=[0])
        self.df_residentialHousehold = df_residentialHousehold
        self.df_passRate = df_passRate
        self.df_backFacilWorker = df_backFacilWorker
        self.df_passerBy = df_passerBy
        self.df_Store_detail = pd.DataFrame(dict_Store_detail,index=[0])
        self.df_competition_Store = df_competition_Store
        self.df_APT_result_old = APT_result_old
        self.df_bus_result_old = bus_result_old
        self.df_pop_result_old = pop_result_old
        self.df_school_result_old = school_result_old
        self.df_subway_result_old = subway_result_old
        self.df_train_result_old = train_result_old
        self.df_store_result_old = store_result_old
        self.df_keyword_result = keyword_result
        self.df_apt_result_new = apt_result_new
        self.df_pop_result_new = pd.DataFrame(pop_result_new,index=[0])
        self.df_public_StatisticsKorea_new = pd.DataFrame(public_StatisticsKorea_new,index=[0])
        self.df_school_new = pd.DataFrame(school_new,index=[])
        self.df_final_seg_result = pd.DataFrame(final_seg_result,index=[0])
        self.df_bus_new = df_bus_new
        self.df_subway_new = df_subway_new

    def ResidentialHousehold_PreoProcess(self):
        """
        주거세대 데이터 전처리용 (RFC 입력 데이터)
        """
        
        self.df_residentialHousehold = pd.concat([self.df_residentialHousehold.loc[self.df_residentialHousehold["gridSpNm"]=="GRID1"].sum(),self.df_residentialHousehold.loc[self.df_residentialHousehold["gridSpNm"]!="GRID1"].sum()],axis=1).T
        # 주거인 데이터 GRID1 / GRID 2 - 9까지의 합계 계산
        self.df_residentialHousehold.loc[self.df_residentialHousehold["gridSpNm"]!="GRID1","gridSpNm"] = "GRIDALL"
        # GRID 2 - 9 까지의 합계 명칭 변경 (GRID ALL)
        self.df_residentialHousehold = self.df_residentialHousehold.melt("gridSpNm")
        # 기존 데이터 프레임 녹이기 (melt) => gridSpNm 값 기준  // https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.melt.html 판다스 공식 문서 참조
        # GRID 는 두개로 구분됨 (GRID1 / GRIDALL)
        self.df_residentialHousehold["variable"] = self.df_residentialHousehold["variable"] + "_"+self.df_residentialHousehold["gridSpNm"]
        # melt 후 생성된 variable(주거종류) 값과 gridSPNm 의 String 합치기 진행
        self.df_residentialHousehold.drop(columns=["gridSpNm"],inplace=True)
        # gridSpNM 칼럼 제거 
        self.df_residentialHousehold.set_index("variable",inplace=True)
        # index를 variable로 생성함
        self.final_df_residentialHousehold  = self.df_residentialHousehold.T.reset_index(drop=True)[_cfg_preprocess["residentialHousehold_columns"]]
        # 데이터프레임 전치 후 데이터 최종 정리
        print(self.final_df_residentialHousehold)
        
    def passRate_PreProcess(self):
        # 통과율 관련 데이터프레임화
        # pass_rate (높음~낮음) 까지의 범주형 데이터를 숫자형 범주로 변경
        self.df_passRate["passRateSelCd"] = self.df_passRate["passRateSelCd"].astype(int)
        self.df_passRate["passRateSelCd"] = self.df_passRate["passRateSelCd"].map(_cfg_preprocess["pass_rate"]) 
        self.df_passRate["passRateSelCd"] = self.df_passRate["passRateSelCd"].astype(int)
        # GRID 기준 합계 및 평균 계산 (GRID1 / GRID 2~9)
        self.final_df_passRate = pd.DataFrame({"passRate_GRID1":[self.df_passRate.loc[self.df_passRate["gridSpNm"]=="GRID1","passRateSelCd"].sum()],"passRate_GRIDALL":np.round([self.df_passRate.loc[self.df_passRate["gridSpNm"]!="GRID1","passRateSelCd"].mean()])})
    
    def backfacilworker_PreProcess(self):
        # 배후시설근무인 데이터프레임화
        self.df_backFacilWorker.loc[self.df_backFacilWorker["gridSpNm"]=="GRID1","GRID"] = "GRID1"
        self.df_backFacilWorker.loc[self.df_backFacilWorker["gridSpNm"]!="GRID1","GRID"] = "GRIDALL"
        # 그리드 합계를 위한 데이터 전처리
        self.df_backFacilWorker = self.df_backFacilWorker.groupby(["GRID","bzcatCd"]).agg({"maleWrkrCnt":"sum","fmaleWrkrCnt":"sum"}).reset_index().melt(["GRID","bzcatCd"])
        # GRID, 업종별 근무인 기준 대한 남 + 여 합계 계산 => GRID / 업종별 근무인 기준 데이터 프레임 melt 진행
        self.df_backFacilWorker["Name"] = "backFacilWorker"+"_"+self.df_backFacilWorker["GRID"]+"_"+self.df_backFacilWorker["bzcatCd"]+"_"+self.df_backFacilWorker["variable"]
        # 데이터 열을 만들기 위한 Name 으로 대치 => GRID + bzcatCd + variable (남/녀 구분)
        self.df_backFacilWorker.drop(columns=["GRID","bzcatCd","variable"],inplace=True)
        # 불필요 칼럼 제거
        self.df_backFacilWorker.set_index("Name",inplace=True)
        # 인덱스 설정 (Name 기준)
        self.Final_df_backFacilWorker = self.df_backFacilWorker.T.reset_index(drop=True)[_cfg_preprocess["backfacilworker_columns"]]
        # 데이터 프레임 전치 후 인덱스 정리
    
    def passCnt_PreProcess(self):
        # 통행인 데이터 데이터프레임화
        df_passerBy_New = pd.DataFrame()
        df_passerBy_New["passCnt1"] = self.df_passerBy["passCnt1G1"] + self.df_passerBy["passCnt1G2"]
        df_passerBy_New["passCnt2"] = self.df_passerBy["passCnt2G1"] + self.df_passerBy["passCnt2G2"]
        df_passerBy_New["passCnt3"] = self.df_passerBy["passCnt3G1"] + self.df_passerBy["passCnt3G2"]
        df_passerBy_New["passCnt4"] = self.df_passerBy["passCnt4G1"] + self.df_passerBy["passCnt4G2"]
        df_passerBy_New["passCnt5"] = self.df_passerBy["passCnt5G1"] + self.df_passerBy["passCnt5G2"]
        df_passerBy_New["passCnt6"] = self.df_passerBy["passCnt6G1"] + self.df_passerBy["passCnt6G2"]
        # G1(남) / G2 (여) 합계 계산 [나이대 기준]
        df_passerBy_New["timeZoneCd"] = self.df_passerBy["timeZoneCd"]
        df_passerBy_New = pd.concat({"0812":df_passerBy_New.loc[df_passerBy_New["timeZoneCd"].isin(["08","10","12"]),df_passerBy_New.columns.difference(["timeZoneCd"])].sum(),
                "1418":df_passerBy_New.loc[df_passerBy_New["timeZoneCd"].isin(["14","16","18"]),df_passerBy_New.columns.difference(["timeZoneCd"])].sum(),
                        "2024" :df_passerBy_New.loc[df_passerBy_New["timeZoneCd"].isin(["20","22","24"]),df_passerBy_New.columns.difference(["timeZoneCd"])].sum()},axis=1).T.reset_index().melt("index")
        # 시간대별 구분자 생성
        df_passerBy_New["variable"] = df_passerBy_New["variable"] + "_" + df_passerBy_New["index"]
        # 칼럽에 입력할 칼럼 명칭 생성
        df_passerBy_New.drop(columns=["index"],inplace=True)
        # 인덱스 칼럼 삭제
        df_passerBy_New.set_index("variable",inplace=True)
        # 인덱스 고정 
        self.df_passerBy_New = df_passerBy_New.T.reset_index(drop=True)[_cfg_preprocess["passCnt_columns"]]
        # 데이터 프레임 전치 진행
    
    def Competition_Store(self):
        # 경쟁점 데이터 데이터 프레임화
        if self.df_competition_Store.empty: # 경쟁점 정보 데이터가 없을 경우
            # 빈 데이터프레임 리턴
            self.df_competitionStore_Final = pd.DataFrame(_cfg_preprocess["df_competitionStore"],index=[0])
        else:
            self.df_competition_Store.drop(columns=["gridSpCd"],inplace=True) # 불필요 칼럼 제거
            df_competitionStore_Final = pd.DataFrame()
            df_competitionStore_Final["competitionStore_GRID1"] = [len(self.df_competition_Store.loc[self.df_competition_Store["gridSpNm"]=="GRID1"])]
            df_competitionStore_Final["competitionStore_GRIDALL"] = [len(self.df_competition_Store.loc[self.df_competition_Store["gridSpNm"]!="GRID1"])]
            # 경쟁점 GRID별 개수로 변경
            df_competitionStore_temp = self.df_competition_Store.groupby("regnRivalBizTypeCd").agg({"coNm":"count","avgDdSalesAmt":"mean","excluSqmtExtent":"mean"}).melt(ignore_index=False).reset_index()
            # 경쟁점 Type 에 따른 (Type 코드 상세는 문서 참조) // # 경쟁점 타입 코드 별 개수 / 매출액 평균 / 점포 사이즈 평균
            df_competitionStore_temp["columns"] = "competitionStore" + "_" + df_competitionStore_temp["variable"]+"_"+df_competitionStore_temp["regnRivalBizTypeCd"]
            # 칼럼 정리
            df_competitionStore_temp.drop(columns=["regnRivalBizTypeCd","variable"],inplace=True)
            # 불필요 칼럼 제거
            self.Fillcolumns = self.df_competitionStore_Final = pd.DataFrame(_cfg_preprocess["df_competitionStore"],index=[0])
            self.df_competitionStore_Final = pd.concat([df_competitionStore_Final,df_competitionStore_temp.set_index("columns").T.reset_index(drop=True)],axis=1)
            # 경쟁점 데이터 최종 머지
            if len(self.df_competitionStore_Final.columns) != 17:
                null_columns = [i for i in self.Fillcolumns if i not in self.df_competitionStore_Final.columns]
                self.df_competitionStore_Final[null_columns] = 0
        
    def Origin_Table_RFC(self):
        # RFC 입력데이터 데이터프레임화
        self.Final_df_RFC = pd.concat([self.df_Reginal_overview,
        self.df_residentialHousehold,
        self.df_passRate,
        self.df_backFacilWorker,
        self.df_passerBy_New,
        self.df_competitionStore_Final],axis=1)
        print(self.Final_df_RFC)
        
    def __call__(self):
        self.ResidentialHousehold_PreoProcess()
        self.passRate_PreProcess()
        self.backfacilworker_PreProcess()
        self.passCnt_PreProcess()
        self.Competition_Store()
        self.Origin_Table_RFC()