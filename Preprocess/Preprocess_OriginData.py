from typing import Any
import pandas as pd
import numpy as np
import yaml
from sklearn.preprocessing import OneHotEncoder, StandardScaler
import joblib

pd.options.mode.copy_on_write = True
# pd.set_option('future.no_silent_downcasting', True)

class preprocess_Origin:
    """
    해당 클래스는 1차 개발용도에서 활용하였던 데이터를 전처리하는 클래스
    초기 개발 당시 RFC + 오픈메이트 일부 데이터들을 활용하여 데이터를 사용함
    데이터 전처리는 변수 통합 + 경쟁점 데이터 활용 + 표준화 스케일링 (StandardScaler 활용)
    """
    def __init__(self,*data):
        self.data = data[0]
        with open(r'./config/config_OriginData_preprocess.yaml','r',encoding='utf-8') as f:
            self._cfg_preprocess = yaml.load(f,Loader=yaml.FullLoader)
        try:
            if isinstance(self.data,str):
                self.error_code = self.data
                
            elif (isinstance(self.data,tuple))  & (self.data[0] == "800"):
                self.error_code = self.data[0]
                self.df_Reginal_overview_old = self.data[1] # 지역개요
                self.df_Location_type_old = self.data[2]  # 입지유형
                self.df_residentialHousehold_old = self.data[3] # 주거세대
                self.df_passRate_old = self.data[4] # 통과율
                self.df_backFacilWorker_old = self.data[5] # 배후시설 근무인
                self.df_passerBy_old = self.data[6] # 통행인
                self.df_Store_detail_old = self.data[7] # 점포세부
                self.df_competition_Store_old = self.data[8] # 경쟁점 점포
                self.df_APT_result_old = self.data[9] # 오픈메이트 아파트 결과
                self.df_bus_result_old = self.data[10] # 오픈메이트 버스 정류장 결과
                self.df_pop_result_old = self.data[11] #  오픈메이트 인구수 결과
                self.df_school_result_old = self.data[12] # 오픈메이트 학교 결과
                self.df_subway_result_old = self.data[13] # 오픈메이트 지하철 결과
                self.df_train_result_old = self.data[14] # 오픈메이트 기차역 결과 
                self.df_store_result_old = self.data[15] # 오픈메이트 주변상권 결과
            else:
                self.error_code = '920_01'
        except:
            self.error_code = '920_01'

    @staticmethod
    def load_model(filename):
        """
        데이터 스케일링 모델 로딩
        """
        load_path = filename
        return joblib.load(open(load_path,"rb"))
    
    def ResidentialHousehold_PreoProcess(self):
        """
        주거세대 데이터 전처리용 (RFC 입력 데이터)
        """
        try:
            self.df_residentialHousehold_old_sum = pd.concat([self.df_residentialHousehold_old.loc[self.df_residentialHousehold_old["gridSpNm"]=="GRID1"].sum(),
                                                            self.df_residentialHousehold_old.loc[self.df_residentialHousehold_old["gridSpNm"]!="GRID1"].sum()],
                                                            axis=1).T
            # 주거인 데이터 GRID1 / GRID 2 - 9까지의 합계 계산
            self.df_residentialHousehold_old_sum.loc[self.df_residentialHousehold_old_sum["gridSpNm"]!="GRID1","gridSpNm"] = "GRIDALL"
            # GRID 2 - 9 까지의 합계 명칭 변경 (GRID ALL)
            self.df_residentialHousehold_old_sum = self.df_residentialHousehold_old_sum.melt("gridSpNm")
            # 기존 데이터 프레임 녹이기 (melt) => gridSpNm 값 기준  // https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.melt.html 판다스 공식 문서 참조
            # GRID 는 두개로 구분됨 (GRID1 / GRIDALL)
            self.df_residentialHousehold_old_sum["variable"] = self.df_residentialHousehold_old_sum["variable"] + "_"+self.df_residentialHousehold_old_sum["gridSpNm"]
            # melt 후 생성된 variable(주거종류) 값과 gridSPNm 의 String 합치기 진행
            self.df_residentialHousehold_old_sum.drop(columns=["gridSpNm"],inplace=True)
            # gridSpNM 칼럼 제거 
            self.df_residentialHousehold_old_sum.set_index("variable",inplace=True)
            # index를 variable로 생성함
            self.final_df_residentialHousehold_old_sum_final  = self.df_residentialHousehold_old_sum.T.reset_index(drop=True)[self._cfg_preprocess["residentialHousehold_columns"]]
            # 데이터프레임 전치 후 데이터 최종 정리
        except:
            self.error_code = '920_02'
            
    def passRate_PreProcess(self):
        # 통과율 관련 데이터프레임화
        try:
        # pass_rate (높음~낮음) 까지의 범주형 데이터를 숫자형 범주로 변경
            self.df_passRate_old["passRateSelCd"] = self.df_passRate_old["passRateSelCd"].astype(int)
            self.df_passRate_old["passRateSelCd"] = self.df_passRate_old["passRateSelCd"].map(self._cfg_preprocess["pass_rate"]) 
            self.df_passRate_old["passRateSelCd"] = self.df_passRate_old["passRateSelCd"].astype(int)
            # GRID 기준 합계 및 평균 계산 (GRID1 / GRID 2~9)
            self.final_df_passRate = pd.DataFrame({"passRate_GRID1":[self.df_passRate_old.loc[self.df_passRate_old["gridSpNm"]=="GRID1","passRateSelCd"].sum()],"passRate_GRIDALL":np.round([self.df_passRate_old.loc[self.df_passRate_old["gridSpNm"]!="GRID1","passRateSelCd"].mean()])})
        except:
            self.error_code = '920_03'
    
    def backfacilworker_PreProcess(self):
        try:
            # 배후시설근무인 데이터프레임화
            self.df_backFacilWorker_old.loc[self.df_backFacilWorker_old["gridSpNm"]=="GRID1","GRID"] = "GRID1"
            self.df_backFacilWorker_old.loc[self.df_backFacilWorker_old["gridSpNm"]!="GRID1","GRID"] = "GRIDALL"
            # 그리드 합계를 위한 데이터 전처리
            self.df_backFacilWorker_grouped = self.df_backFacilWorker_old.groupby(["GRID","bzcatCd"]).agg({"maleWrkrCnt":"sum","fmaleWrkrCnt":"sum"}).reset_index().melt(["GRID","bzcatCd"])
            # GRID, 업종별 근무인 기준 대한 남 + 여 합계 계산 => GRID / 업종별 근무인 기준 데이터 프레임 melt 진행
            self.df_backFacilWorker_grouped["Name"] = "backFacilWorker"+"_"+self.df_backFacilWorker_grouped["GRID"]+"_"+self.df_backFacilWorker_grouped["bzcatCd"]+"_"+self.df_backFacilWorker_grouped["variable"]
            # 데이터 열을 만들기 위한 Name 으로 대치 => GRID + bzcatCd + variable (남/녀 구분)
            self.df_backFacilWorker_grouped.drop(columns=["GRID","bzcatCd","variable"],inplace=True)
            # 불필요 칼럼 제거
            self.df_backFacilWorker_grouped.set_index("Name",inplace=True)
            # 인덱스 설정 (Name 기준)
            self.Final_df_backFacilWorker_grouped_final = self.df_backFacilWorker_grouped.T.reset_index(drop=True)[self._cfg_preprocess["backfacilworker_columns"]]
            # 데이터 프레임 전치 후 인덱스 정리
        except:
            self.error_code = '920_04'
    
    
    def passCnt_PreProcess(self):
        try:
        # 통행인 데이터 데이터프레임화
            df_passerBy_Pre = pd.DataFrame()
            df_passerBy_Pre["passCnt1"] = self.df_passerBy_old["passCnt1G1"] + self.df_passerBy_old["passCnt1G2"]
            df_passerBy_Pre["passCnt2"] = self.df_passerBy_old["passCnt2G1"] + self.df_passerBy_old["passCnt2G2"]
            df_passerBy_Pre["passCnt3"] = self.df_passerBy_old["passCnt3G1"] + self.df_passerBy_old["passCnt3G2"]
            df_passerBy_Pre["passCnt4"] = self.df_passerBy_old["passCnt4G1"] + self.df_passerBy_old["passCnt4G2"]
            df_passerBy_Pre["passCnt5"] = self.df_passerBy_old["passCnt5G1"] + self.df_passerBy_old["passCnt5G2"]
            df_passerBy_Pre["passCnt6"] = self.df_passerBy_old["passCnt6G1"] + self.df_passerBy_old["passCnt6G2"]
            # G1(남) / G2 (여) 합계 계산 [나이대 기준]
            df_passerBy_Pre["timeZoneCd"] = self.df_passerBy_old["timeZoneCd"]
            df_passerBy_Pre = pd.concat({"0812":df_passerBy_Pre.loc[df_passerBy_Pre["timeZoneCd"].isin(["08","10","12"]),df_passerBy_Pre.columns.difference(["timeZoneCd"])].sum(),
                    "1418":df_passerBy_Pre.loc[df_passerBy_Pre["timeZoneCd"].isin(["14","16","18"]),df_passerBy_Pre.columns.difference(["timeZoneCd"])].sum(),
                            "2024" :df_passerBy_Pre.loc[df_passerBy_Pre["timeZoneCd"].isin(["20","22","24"]),df_passerBy_Pre.columns.difference(["timeZoneCd"])].sum()},axis=1).T.reset_index().melt("index")
            # 시간대별 구분자 생성
            df_passerBy_Pre["variable"] = df_passerBy_Pre["variable"] + "_" + df_passerBy_Pre["index"]
            # 칼럽에 입력할 칼럼 명칭 생성
            df_passerBy_Pre.drop(columns=["index"],inplace=True)
            # 인덱스 칼럼 삭제
            df_passerBy_Pre.set_index("variable",inplace=True)
            # 인덱스 고정 
            self.df_passerBy_Pre_Final = df_passerBy_Pre.T.reset_index(drop=True)[self._cfg_preprocess["passCnt_columns"]]
            # 데이터 프레임 전치 진행
        except:
            self.error_code = '920_05'
    
    def Competition_Store(self):
        try:
            # 경쟁점 데이터 데이터 프레임화
            if self.df_competition_Store_old.empty: # 경쟁점 정보 데이터가 없을 경우
                # 빈 데이터프레임 리턴
                self.df_competitionStore_Final = pd.DataFrame(self._cfg_preprocess["df_competitionStore"],index=[0])
            else:
                self.df_competition_Store_old.drop(columns=["gridSpCd"],inplace=True) # 불필요 칼럼 제거
                df_competitionStore_Final = pd.DataFrame()
                df_competitionStore_Final["competitionStore_GRID1"] = [len(self.df_competition_Store_old.loc[self.df_competition_Store_old["gridSpNm"]=="GRID1"])]
                df_competitionStore_Final["competitionStore_GRIDALL"] = [len(self.df_competition_Store_old.loc[self.df_competition_Store_old["gridSpNm"]!="GRID1"])]
                # 경쟁점 GRID별 개수로 변경
                df_competitionStore_temp = self.df_competition_Store_old.groupby("regnRivalBizTypeCd").agg({"coNm":"count","avgDdSalesAmt":"mean","excluSqmtExtent":"mean"}).melt(ignore_index=False).reset_index()
                # 경쟁점 Type 에 따른 (Type 코드 상세는 문서 참조) // # 경쟁점 타입 코드 별 개수 / 매출액 평균 / 점포 사이즈 평균
                df_competitionStore_temp["columns"] = "competitionStore" + "_" + df_competitionStore_temp["variable"]+"_"+df_competitionStore_temp["regnRivalBizTypeCd"]
                # 칼럼 정리
                df_competitionStore_temp.drop(columns=["regnRivalBizTypeCd","variable"],inplace=True)
                # 불필요 칼럼 제거
                self.Fillcolumns = self.df_competitionStore_Final = pd.DataFrame(self._cfg_preprocess["df_competitionStore"],index=[0])
                self.df_competitionStore_Final = pd.concat([df_competitionStore_Final,df_competitionStore_temp.set_index("columns").T.reset_index(drop=True)],axis=1)
                # 경쟁점 데이터 최종 머지
                if len(self.df_competitionStore_Final.columns) != 17:
                    null_columns = [i for i in self.Fillcolumns if i not in self.df_competitionStore_Final.columns]
                    self.df_competitionStore_Final[null_columns] = 0
        except:
            self.error_code = '920_06'
        
    def Origin_Table_RFC(self):
        try:
            # 데이터셋을 Concat 하여, 다음 절차로 넘기기 위한 작업
            self.Final_df_old = pd.concat([self.df_Reginal_overview_old,
                                        self.df_Location_type_old,
            self.final_df_residentialHousehold_old_sum_final,
            self.final_df_passRate,
            self.Final_df_backFacilWorker_grouped_final,
            self.df_passerBy_Pre_Final,
            self.df_competitionStore_Final,
            self.df_Store_detail_old,
            self.df_APT_result_old, # 아파트 결과 과거 : 데이터프레임 
            self.df_bus_result_old, # 버스 결과 과거 : 데이터프레임
            self.df_pop_result_old, # 인구추정 결과 과거 : 데이터프레임
            self.df_school_result_old, # 학교 결과 과거 : 데이터프레임
            self.df_subway_result_old, #지하철 결과 과거 : 데이터프레임
            self.df_train_result_old, # 열차 결과 과거 : 데이터프레임
            self.df_store_result_old],
            axis=1).fillna(0)
        except:
            self.error_code = '920_07'
        
    def PreProcess_originData(self):
        try:
            # 데이터 스케일링 진행 & 부족한 데이터 채워넣기
            self.Final_df_old[self._cfg_preprocess["Columns_Fillna"]["string"]] = self.Final_df_old[self._cfg_preprocess["Columns_Fillna"]["string"]].fillna("missing")
            self.Final_df_old[self._cfg_preprocess["Columns_Fillna"]["binary"]] = self.Final_df_old[self._cfg_preprocess["Columns_Fillna"]["binary"]].fillna("N")
            self.Final_df_old.fillna(0,inplace=True)
            
            # 시도 데이터의 원핫 인코딩을 위한 시도 데이터 추출
            self.Final_df_old["Address"] = self.df_Reginal_overview_old["oldAddr"].str.split(" ",expand=True)[0].values[0]
            # 주소 단위 네이밍 변환 (한글 => 영문으로 변경) [추후 One-hot 인코딩을 통한 지역별 매출 분포 반영을 하기 위함]        
            self.Final_df_old["Address"] = self.Final_df_old["Address"].map(self._cfg_preprocess["convert_address"])
            
            # One-hot Encoding [categorical 데이터 / Binary 데이터 2종 모두 전처리 변환]
            encoder1_list = [self._cfg_preprocess[i] for i in self._cfg_preprocess["encoder_list1"]]
            encoder2_list = [self._cfg_preprocess[i] for i in self._cfg_preprocess["fillna_YN"]]
            encoder_Ibji1 = OneHotEncoder(categories=encoder1_list)
            encoder_Ibji2 = OneHotEncoder(categories=encoder2_list,drop="if_binary")
            # 2분류 값은 나머지 1개값 제거
            test_df_corr_ohe = encoder_Ibji1.fit_transform(self.Final_df_old[self._cfg_preprocess["encoder_list1"]])
            test_df_corr_ohe_2 = encoder_Ibji2.fit_transform(self.Final_df_old[self._cfg_preprocess["fillna_YN"]])
            # 최종 데이터 변환
            df_test_df_corr_ohe = pd.DataFrame(test_df_corr_ohe.toarray(),columns=encoder_Ibji1.get_feature_names_out(),index=self.Final_df_old.index)
            df_test_df_corr_ohe_2 =  pd.DataFrame(test_df_corr_ohe_2.toarray(),columns=encoder_Ibji2.get_feature_names_out(),index=self.Final_df_old.index)
            # 최종 데이터 프레임화
            drop_list = self._cfg_preprocess["encoder_list1"] + self._cfg_preprocess["fillna_YN"]
            self.df_test_final = pd.concat([self.Final_df_old.drop(columns=drop_list),df_test_df_corr_ohe,df_test_df_corr_ohe_2],axis=1)
        except:
            self.error_code = '920_08'
            
    def Find_Similility_Store(self):
        """
        input : Df_preprocess 
                오픈 메이트 정보가 매핑된 데이터 사용
        output : 유사점 상위 5개 지점 일평균 매출액 (천원 단위) + 유사도 수준 (클수록 유사한 수준이 높음)
        기존점포들에 대한 정보는 AWS 내 코드로 작성되어있음 (유사점의 경우, 기존점포들을 활용하여 진행)
        """
        try:
            Df_preprocess = self.df_test_final.copy() #input 데이터 카피
            Df_preprocess.reset_index(inplace=True) # Data Index 및 칼럼에 대한 정렬
            Df_preprocess.rename(columns={"rlestCd":"str_distn_cd","rlestNm":"crnt_str_nm"},inplace=True) # 칼럼 명칭 재정의
            Df_preprocess.set_index(["str_distn_cd","crnt_str_nm"],inplace=True) # 인덱스 정의
            
            Df_SimillityStore = pd.read_parquet(r'./Data/SimilarityTable/sim_store.parquet').reset_index() # 기존 점포 오픈메이트 데이터 불러오기
            Df_SimillityStore.rename(columns={"index":"crnt_str_nm","origin_bizpl_cd":"str_distn_cd"},inplace=True) #데이터 칼럼 정렬
            Df_SimillityStore = Df_SimillityStore.loc[~Df_SimillityStore["crnt_str_nm"].str.contains(Df_preprocess.index.values[0][1])]
            Df_SimillityStore.set_index(["str_distn_cd","crnt_str_nm"],inplace=True) 

            #기존 지점이있을경우 삭제로직 (기존 점포 삭제 로직)
            
            # 두 데이터프레임 간 데이터 칼럼 맞추기 (유사점 점포 데이터 기준)
            Df_compare,Df_origin = Df_SimillityStore.drop(columns=["average_amt"]).align(Df_preprocess,join="left",axis=1)
            
            # 오픈메이트 데이터가 모두 0인값 제외 (매핑되는 데이터 없음 // 일반입지 점포 기준으로 작업하므로 이에따라 0인 데이터들을 삭제)
            Df_compare = Df_compare.loc[Df_compare.sum(axis=1)!=0]
            
            # 신규점포에 대한 누락값 0으로 채우기
            Df_origin = Df_origin.fillna(0)
            
            # 2023년 9월 26일 업데이트
            # 오리진 데이터의 각 데이터들이 모두 0일경우 에러 코드 처리 진행 
            # if Df_origin.sum(axis=1).values!=0: 
            #     pass
            # elif Df_origin.sum(axis=1).values==0: 
            #     error_code = '924'
            #     Df_Top5_Sim = pd.DataFrame(self._cfg_preprocess["Sim_Origin"])
            #     return [Df_Top5_Sim,error_code]
            
            # 모집단[편의점 전체점포]에 대한 오픈 메이트 데이터를 기준으로, 데이터를 정규화 진행
            scaler = StandardScaler()
            Df_compare_scale = pd.DataFrame(scaler.fit_transform(Df_compare),index=Df_compare.index,columns=Df_compare.columns) # 유사점 비교용 데이터 스케일링
            Df_origin_scale = pd.DataFrame(scaler.transform(Df_origin),index=Df_origin.index,columns=Df_origin.columns) # 입력 점포 데이터 스케일링
            new_data = 1/np.sqrt(np.round(((Df_compare_scale-Df_origin_scale.values).fillna(0)**2).sum(axis=1),2)) # 유사도 계산 (0을 제외하기위한 역수 계산)
            new_data = pd.DataFrame(new_data).sort_values(by=0,ascending=False).head(10) # 유사도 기반 데이터 sorting (순위)
            new_data.columns = ["SimilarityOpenmate"] # 최종 데이터 칼럼 정의
            Top5_Info = Df_SimillityStore.loc[new_data.index,"average_amt"] # 유사점 상위 10개 점포 평균 매출액 추출
            self.Df_Top5_Sim = pd.concat([new_data,Top5_Info],axis=1) # 유사점 테이블 + 신규 점포 데이터 콘캣
            self.Df_Top5_Sim.columns=["SimilarityOpenmate","Sales"] # 칼럼 정의 (유사점 점포 제공용)
            self.Df_Top5_Sim["Sales"] = self.Df_Top5_Sim["Sales"]/1000 # 최종 판매액 1000원단위로 환산
            self.Df_Top5_Sim.reset_index(inplace=True)
            self.Df_Top5_Sim.columns = ["StoreOriginCD","StoreName","SimilarityOpenmate","Sales"]
            self.Df_Top5_Sim = self.Df_Top5_Sim[["StoreOriginCD","StoreName","Sales","SimilarityOpenmate"]].head(5)
            # 유사점 데이터
            df_simdata = pd.DataFrame.from_dict({"SimStoreMean":[self.Df_Top5_Sim["Sales"].mean()],
                        "SimStoreMax":[self.Df_Top5_Sim["Sales"].max()],
                        "SimStoreMin":[self.Df_Top5_Sim["Sales"].min()]})
            
            self.df_test_final = pd.concat([self.df_test_final,df_simdata],axis=1)
            
        except:
            self.error_code = '920_09'
            
    def select_columns(self):
        try:
            self.df_test_final = self.df_test_final[self._cfg_preprocess["Final_Columns"]]
        except:
            self.error_code = '920_10'

    
    def Scaling_Old_Data(self):
        try:
            # 데이터 스케일링 진행
            scaler = self.load_model(r"./Models/Preprocessing/S_Scaler.pkl")
            self.Df_Final_result_order_scaler = pd.DataFrame(scaler.transform(self.df_test_final),index = self.df_test_final.index, columns = self.df_test_final.columns)
        except:
            self.error_code = '920_11'
            
    def final_columns_delete(self):
        try:
            # Ver 3.0에 따른 최종 칼럼 목록 Drop 하기
            self.Df_Final_result_order_scaler.drop(columns=self._cfg_preprocess["drop_columns_list"],inplace=True)
        except:
            self.error_code = '920_12'
            
    def preprocess_fillna(self):
        try:
            self.Df_Final_result_order_scaler.fillna(0,inplace=True)
        except:
            self.error_code = '920_13'
            
    def __call__(self):
        if self.error_code != '800':
            return self.error_code
        else:
            for i in [
            self.ResidentialHousehold_PreoProcess(),
            self.passRate_PreProcess(),
            self.backfacilworker_PreProcess(),
            self.passCnt_PreProcess(),
            self.Competition_Store(),
            self.Origin_Table_RFC(),
            self.PreProcess_originData(),
            self.Find_Similility_Store(),
            self.select_columns(),
            self.Scaling_Old_Data(),
            self.final_columns_delete(),
            self.preprocess_fillna()]:
                if i in ["920_01",
                            "920_02",
                            "920_03",
                            "920_04",
                            "920_05",
                            "920_06",
                            "920_07",
                            "920_08",
                            "920_09",
                            "920_10",
                            "920_11",
                            "920_12",
                            "920_13",
                            ]:
                    return self.error_code
            if self.error_code == "800":
                return self.error_code,self.Df_Final_result_order_scaler,self.Df_Top5_Sim