from typing import Any
import pandas as pd
import yaml
import joblib

# pd.options.mode.copy_on_write = True
# pd.set_option('future.no_silent_downcasting', True)

class preprocess_NewData:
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
    def __init__(self,*data):
        """
        인풋 데이터 목록:
        keyword_result, # 키워드 검색 결과 신규 : 데이터프레임
        apt_result_new, # 아파트 검색 결과 신규 : 데이터프레임
        pop_result_new, # 인구 검색 결과 신규 : 사전
        public_StatisticsKorea_new, # 지역구 정보 : 사전
        school_new, # 학교 결과 신규 : 사전
        final_seg_result, # 세그먼트 결과 신규 : 사전
        df_bus_new, # 버스 승하차인구 결과 신규 : 데이터프레임
        df_subway_new,# 지하철 승하차인구 결과 신규 : 데이터프레임,
        df_Store_detail # 평형 데이터
        """
 
        with open(r'./config/config_ExternalData_preprocess.yaml','r',encoding='utf-8') as f:
            self._cfg_preprocess = yaml.load(f,Loader=yaml.FullLoader)
            
        with open(r"./config/config_errorcode.yaml","r",encoding="utf-8") as e:
            self._cfg_error = yaml.load(e,Loader=yaml.FullLoader)
        self.data = data[0]
        try:
            if isinstance(self.data,str):
                self.error_code = self.data
                
            elif (isinstance(self.data,tuple)) & (self.data[0] == "800"):
                self.error_code = self.data[0]
                self.df_keyword_result = pd.DataFrame(self.data[-8],index=[0])
                self.df_apt_result_new = pd.DataFrame(self.data[-7],index=[0])
                self.df_pop_result_new = pd.DataFrame(self.data[-6],index=[0])
                self.df_public_StatisticsKorea_new = pd.DataFrame(self.data[-5],index=[0])
                self.df_school_new = pd.DataFrame(self.data[-4],index=[0])
                self.final_seg_result = self.data[-3]
                self.df_bus_new = self.data[-2]
                self.df_subway_new = self.data[-1]
                pyung = self.data[7]["excluExtent"]
                self.new_data_concat = pd.concat([self.df_keyword_result,
                                                self.df_apt_result_new,
                                                self.df_pop_result_new,
                                                self.df_public_StatisticsKorea_new,
                                                self.df_school_new,
                                                self.df_bus_new,
                                                self.df_subway_new],axis=1
                                                )
                self.new_data_concat["pyung"] = pyung
        except:
            self.error_code = '930_01'
            
    @staticmethod
    def load_model(filename):
        """
        데이터 스케일링 모델 로딩
        """
        load_path = filename
        return joblib.load(open(load_path,"rb"))        
        
    def preprocess_public_subway_pop(self):
        "지하철, 버스에 대한 유동인구 데이터 합계 계산"
        try:
            self.new_data_concat["night_public"] = self.new_data_concat.loc[:,self.new_data_concat.columns.str.contains("20_승차|20_하차|21_승차|21_하차|22_승차|22_하차|23_승차|23_하차|24_승차|24_하차|1_승차|1_하차|2_승차|2_하차|3_승차|3_하차|4_승차|4_하차")].sum(axis=1)/30
            self.new_data_concat["gow_public"] = self.new_data_concat.loc[:,self.new_data_concat.columns.str.contains("15_승차|15_하차|16_승차|16_하차|17_승차|17_하차|18_승차|18_하차|19_승차|19_하차")].sum(axis=1)/30
            self.new_data_concat["lunch_public"] = self.new_data_concat.loc[:,self.new_data_concat.columns.str.contains("11_승차|11_하차|12_승차|12_하차|13_승차|13_하차|14_승차|14_하차")].sum(axis=1)/30
            self.new_data_concat["gtw_public"] = self.new_data_concat.loc[:,self.new_data_concat.columns.str.contains("5_승차|5_하차|6_승차|6_하차|7_승차|7_하차|8_승차|8_하차|9_승차|9_하차|10_승차|10_하차")].sum(axis=1)/30
            self.new_data_concat.drop(columns=list(self.new_data_concat.columns[self.new_data_concat.columns.str.contains("승차|하차")]),inplace=True)
        except:
            self.error_code = "930_02"
            return self.error_code
            
    def preprocess_school(self):
        """
        학교 관련 데이터를 별도로 추출
        """
        try:
            self.new_data_concat.drop(columns=['대학교Cnt', '어린이집Cnt', '유치원Cnt', '중학교Cnt', '초등학교Cnt', '특수학교Cnt'])

            self.new_data_concat["초중고_stucnt"] = self.new_data_concat[['고등공민학StuCnt', '고등학교StuCnt','중학교StuCnt', '초등학교StuCnt']].sum(axis=1)
            self.new_data_concat.drop(columns=['고등공민학StuCnt', '고등학교StuCnt','중학교StuCnt', '초등학교StuCnt'],inplace=True)

            self.new_data_concat["유아_stucnt"] = self.new_data_concat[['어린이집StuCnt','유치원StuCnt']].sum(axis=1)
            self.new_data_concat.drop(columns=['어린이집StuCnt','유치원StuCnt'],inplace=True)

            self.new_data_concat["초중고_teacnt"] = self.new_data_concat[['고등공민학TeaCnt', '고등학교TeaCnt', '중학교TeaCnt', '초등학교TeaCnt']].sum(axis=1)
            self.new_data_concat.drop(columns=['고등공민학TeaCnt', '고등학교TeaCnt', '중학교TeaCnt', '초등학교TeaCnt'],inplace=True)

            self.new_data_concat["유아_TeaCnt"] = self.new_data_concat[['어린이집TeaCnt','유치원TeaCnt']].sum(axis=1)
            self.new_data_concat.drop(columns=['어린이집TeaCnt','유치원TeaCnt'],inplace=True)
        except:
            self.error_code = "930_03"
            return self.error_code
        
    def preprocess_pop(self):
        """거주 인구 관련 데이터 전처리"""
        # 빌라
        try:
            self.new_data_concat["V_Age_Over60_male"] = self.new_data_concat[["V인구수남80이상","V인구수남_60~69","V인구수남_70~79"]].sum(axis=1)
            self.new_data_concat.drop(columns=["V인구수남80이상","V인구수남_60~69","V인구수남_70~79"],inplace=True)

            self.new_data_concat["V_Age_Over60_female"] = self.new_data_concat[["V인구수여80이상","V인구수여_60~69","V인구수여_70~79"]].sum(axis=1)
            self.new_data_concat.drop(columns=["V인구수여80이상","V인구수여_60~69","V인구수여_70~79"],inplace=True)

            self.new_data_concat["V_Age_4059_male"] = self.new_data_concat[["V인구수남_40~49","V인구수남_50~59"]].sum(axis=1)
            self.new_data_concat.drop(columns=["V인구수남_40~49","V인구수남_50~59"],inplace=True)

            self.new_data_concat["V_Age_4059_female"] = self.new_data_concat[["V인구수여_40~49","V인구수여_50~59"]].sum(axis=1)
            self.new_data_concat.drop(columns=["V인구수여_40~49","V인구수여_50~59"],inplace=True)

            self.new_data_concat["V_Age_2039_male"] = self.new_data_concat[["V인구수남_20~29","V인구수남_30~39"]].sum(axis=1)
            self.new_data_concat.drop(columns=["V인구수남_20~29","V인구수남_30~39"],inplace=True)

            self.new_data_concat["V_Age_2039_female"] = self.new_data_concat[["V인구수여_20~29","V인구수여_30~39"]].sum(axis=1)
            self.new_data_concat.drop(columns=["V인구수여_20~29","V인구수여_30~39"],inplace=True)

            # 아파트
            self.new_data_concat["A_Age_Over60_male"] = self.new_data_concat[["A인구수남80이상","A인구수남_60~69","A인구수남_70~79"]].sum(axis=1)
            self.new_data_concat.drop(columns=["A인구수남80이상","A인구수남_60~69","A인구수남_70~79"],inplace=True)

            self.new_data_concat["A_Age_Over60_female"] = self.new_data_concat[["A인구수여80이상","A인구수여_60~69","A인구수여_70~79"]].sum(axis=1)
            self.new_data_concat.drop(columns=["A인구수여80이상","A인구수여_60~69","A인구수여_70~79"],inplace=True)

            self.new_data_concat["A_Age_4059_male"] = self.new_data_concat[["A인구수남_40~49","A인구수남_50~59"]].sum(axis=1)
            self.new_data_concat.drop(columns=["A인구수남_40~49","A인구수남_50~59"],inplace=True)

            self.new_data_concat["A_Age_4059_female"] = self.new_data_concat[["A인구수여_40~49","A인구수여_50~59"]].sum(axis=1)
            self.new_data_concat.drop(columns=["A인구수여_40~49","A인구수여_50~59"],inplace=True)

            self.new_data_concat["A_Age_2039_male"] = self.new_data_concat[["A인구수남_20~29","A인구수남_30~39"]].sum(axis=1)
            self.new_data_concat.drop(columns=["A인구수남_20~29","A인구수남_30~39"],inplace=True)

            self.new_data_concat["A_Age_2039_female"] = self.new_data_concat[["A인구수여_20~29","A인구수여_30~39"]].sum(axis=1)
            self.new_data_concat.drop(columns=["A인구수여_20~29","A인구수여_30~39"],inplace=True)

            # 빌라
            self.new_data_concat["H_Age_Over60_male"] = self.new_data_concat[["H인구수남80이상","H인구수남_60~69","H인구수남_70~79"]].sum(axis=1)
            self.new_data_concat.drop(columns=["H인구수남80이상","H인구수남_60~69","H인구수남_70~79"],inplace=True)

            self.new_data_concat["H_Age_Over60_female"] = self.new_data_concat[["H인구수여80이상","H인구수여_60~69","H인구수여_70~79"]].sum(axis=1)
            self.new_data_concat.drop(columns=["H인구수여80이상","H인구수여_60~69","H인구수여_70~79"],inplace=True)

            self.new_data_concat["H_Age_4059_male"] = self.new_data_concat[["H인구수남_40~49","H인구수남_50~59"]].sum(axis=1)
            self.new_data_concat.drop(columns=["H인구수남_40~49","H인구수남_50~59"],inplace=True)

            self.new_data_concat["H_Age_4059_female"] = self.new_data_concat[["H인구수여_40~49","H인구수여_50~59"]].sum(axis=1)
            self.new_data_concat.drop(columns=["H인구수여_40~49","H인구수여_50~59"],inplace=True)

            self.new_data_concat["H_Age_2039_male"] = self.new_data_concat[["H인구수남_20~29","H인구수남_30~39"]].sum(axis=1)
            self.new_data_concat.drop(columns=["H인구수남_20~29","H인구수남_30~39"],inplace=True)

            self.new_data_concat["H_Age_2039_female"] = self.new_data_concat[["H인구수여_20~29","H인구수여_30~39"]].sum(axis=1)
            self.new_data_concat.drop(columns=["H인구수여_20~29","H인구수여_30~39"],inplace=True)
        except:
            self.error_code = "930_04"   
            return self.error_code
            

    def preprocess_scaling(self):
        """데이터 스케일링 진행"""
        try:
            scaler = self.load_model(r"./Models/NewModel/New_Data_Preprocessing")
            self.Df_Final_result_order_scaler = pd.DataFrame(scaler.transform(self.new_data_concat[self._cfg_preprocess["ScalingColumnslist"]]),index = self.new_data_concat.index, columns = self.new_data_concat[self._cfg_preprocess["ScalingColumnslist"]].columns)
        except:
            self.error_code = "930_05"
            return self.error_code
            
    def preprocess_Seg(self):
        """
        세그먼트 데이터 관련 원핫 인코딩
        """
        try:
            # 중간 데이터 리턴에 따른 내용 추가
            self.middle_data = self.new_data_concat[self._cfg_preprocess["ScalingColumnslist"]].copy()
            self.middle_data["SEG"] = self.final_seg_result["seg"]
            self.middle_data.loc[self.middle_data["SEG"]=="SegA",["emd_seg_01_SegA","emd_seg_01_SegB","emd_seg_01_SegC"]] = [1,0,0]
            self.middle_data.loc[self.middle_data["SEG"]=="SegB",["emd_seg_01_SegA","emd_seg_01_SegB","emd_seg_01_SegC"]] = [0,1,0]
            self.middle_data.loc[self.middle_data["SEG"]=="SegC",["emd_seg_01_SegA","emd_seg_01_SegB","emd_seg_01_SegC"]] = [0,0,1]
            self.middle_data.drop(columns=["SEG"],inplace=True)
            
            # 최종 인풋 데이터의 세그먼트 데이터 원핫 인코딩
            self.Df_Final_result_order_scaler["SEG"] = self.final_seg_result["seg"]
            self.Df_Final_result_order_scaler.loc[self.Df_Final_result_order_scaler["SEG"]=="SegA",["emd_seg_01_SegA","emd_seg_01_SegB","emd_seg_01_SegC"]] = [1,0,0]
            self.Df_Final_result_order_scaler.loc[self.Df_Final_result_order_scaler["SEG"]=="SegB",["emd_seg_01_SegA","emd_seg_01_SegB","emd_seg_01_SegC"]] = [0,1,0]
            self.Df_Final_result_order_scaler.loc[self.Df_Final_result_order_scaler["SEG"]=="SegC",["emd_seg_01_SegA","emd_seg_01_SegB","emd_seg_01_SegC"]] = [0,0,1]
            self.Df_Final_result_order_scaler.drop(columns=["SEG"],inplace=True)
        except:
            self.error_code = "930_06"
            return self.error_code
            
    def preprocess_fillna(self):
        try:
            self.Df_Final_result_order_scaler.fillna(0,inplace=True)
        except:
            self.error_code = "930_07"
            return self.error_code
    
    def __call__(self):
        if self.error_code != '800':
            return self.error_code
        else:
            for i in [
            self.preprocess_public_subway_pop(),
            self.preprocess_school(),
            self.preprocess_pop(),
            self.preprocess_scaling(),
            self.preprocess_Seg(),
            self.preprocess_fillna()]:
                if i in self._cfg_error["PreProcess_ExternalData"]:
                    self.error_code = i
                    break
            if self.error_code in self._cfg_error["PreProcess_ExternalData"]:
                return self.error_code
            else:
                return self.error_code,self.Df_Final_result_order_scaler,self.middle_data