"""
Origin Data 정리를 위한 전처리 과정 구현 => Preprocess_total 내에서 모두 사용되는 함수
"""
from sklearn.preprocessing import OneHotEncoder
import numpy as np
import pandas as pd
import yaml

# yaml 파일을 _cfg 변수로 할당하여 글로벌 변수로 사용 (모든 py 파일에 해당함)
# _cfg = config.yaml 파일임 (해당 파일보다 상위경로 참조)
global _cfg
with open(r'./config.yaml','r',encoding='utf-8') as f:
    _cfg = yaml.load(f,Loader=yaml.FullLoader)

def Origin_data_preprocess(py_data):
    """
    Origin_Dictionary Data to Pandas Dataframe
    """
    try:
        # Error Code 관련 설명 : https://wiki.gsretail.com/display/~byunghoon.lee/5-2-2-1.+Error+Code
        # 900 : 정상
        # 901 : 필수 수치 제외 결측 가능 데이터 에러
        # 910 : 필수 수치 입력 누락
        error_code = '900'
        
        missing_column_list = [i for i in _cfg["Origin"] if i not in py_data.keys()] # 누락 칼럼 리스트 업
        # 조건문 정의 : 입력치의 결측이 발생했을 경우 에러 2가지 종류로 분리되어 진행 
        if len(missing_column_list) > 0:
            necessary_missing_list = [j for j in _cfg["Necessary_columns"] if j in missing_column_list] # 누락 칼럼 리스트 중 필수 값 리스트 업
            # 필수 칼럼 누락 시 910 에러 발생시킴
            if len(necessary_missing_list) > 0:
                error_code = '910'
                df_test_final = pd.DataFrame(_cfg["origin_key_Error"])
                return [df_test_final,error_code] 
            
            # 필수 칼럼 외 누락 시 칼럼 생성 및 Null로 대체함
            elif len(necessary_missing_list) == 0:
                error_code = '901'
                dict_missing = {i:None for i in missing_column_list} # 누락 칼럼 dictionary 화
                py_data.update(dict_missing) # py_data(dict) 누락 칼럼 업데이트
        
        # 결측치 처리 진행    
        NA_columns_list = [i for i in py_data.keys() if py_data[i]=="" or py_data[i]==None]
        for i in NA_columns_list:
            if i in _cfg["Columns_Fillna"]["float"]: # float 데이터 결측치 0 으로 대치
                py_data[i] = 0
            elif i in _cfg["Columns_Fillna"]["string"]: # string 데이터 결측치 missing 으로 대치
                py_data[i] = "missing"
            elif i in _cfg["Columns_Fillna"]["binary"]: # 이분류 데이터 결측치 N 으로 대치
                py_data[i] = "N"
            else:
                py_data[i] = 0  # 최종 데이터 0으로 모두 결측 처리
        
        # 입력 데이터 데이터 프레임화
        df_origin = pd.DataFrame({i:py_data[i] for i in py_data.keys() if i not in _cfg["OriginKey"]},index=[0]) # 매장 코드 등 데이터 프레임화
        df_residentialHousehold = pd.DataFrame(py_data[_cfg["OriginKey"]["residentialHousehold"]]) # 거주인 데이터 프레임화
        df_passRate = pd.DataFrame(py_data[_cfg["OriginKey"]["passRate"]]) # 통행률 데이터 프레임화
        df_backFacilWorker = pd.DataFrame(py_data[_cfg["OriginKey"]["backFacilWorker"]]) # 배후시설 인원 데이터 프레임화
        df_passerBy = pd.DataFrame(py_data[_cfg["OriginKey"]["passerBy"]]) # 통행인 데이터 프레임화
        df_competitionStore = pd.DataFrame(py_data[_cfg["OriginKey"]["competitionStore"]]) # 경쟁점 데이터 프레임화
        
        def compare_columns(df,index):
            # missing된 칼럼에 대한 비교 및 columns 채워넣기 로직
            missing_columns = [i for i in index if i not in df.columns]
            if len(missing_columns) != 0:
                df[missing_columns] = np.nan
                
        # 만약 경쟁점 데이터가 비어있을 경우, GRID 전처리는 진행하지 않음
        # 경쟁점 데이터가 있을 경우 GRID 변수에 대한 전처리를 추가적으로 진행함      
        # 필수 칼럼 외 누락된 칼럼 추가 및 결측값 0으로 대치
        [compare_columns(i,j) for i,j in zip([df_origin,df_residentialHousehold,df_passRate,df_backFacilWorker,df_passerBy,df_competitionStore],[list(_cfg["DataTypeList"]["Origin"].keys()),list(_cfg["DataTypeList"]["residentialHousehold"].keys()),list(_cfg["DataTypeList"]["passRate"].keys()),list(_cfg["DataTypeList"]["backFacilWorker"].keys()),list(_cfg["DataTypeList"]["passerBy"].keys()),list(_cfg["DataTypeList"]["competitionStore"].keys())])]
        # 해당 데이터들은 수치형 데이터로 결측 대치를 0으로 입력
        [i.fillna(0,inplace= True) for i in [df_origin,df_residentialHousehold,df_passRate,df_backFacilWorker,df_passerBy]]
        # 필요 없는 칼럼 제거 (config 파일 참조)
        [i.drop(columns=_cfg["drop_Columns"],inplace=True) for i in [df_residentialHousehold,df_passRate,df_backFacilWorker]]
        
        # 주거인 데이터 전처리 및 데이터 프레임화
        try:
            df_residentialHousehold = pd.concat([df_residentialHousehold.loc[df_residentialHousehold["gridSpNm"]=="GRID1"].sum(),df_residentialHousehold.loc[df_residentialHousehold["gridSpNm"]!="GRID1"].sum()],axis=1).T
            # 주거인 데이터 GRID1 / GRID 2 - 9까지의 합계 계산
            df_residentialHousehold.loc[df_residentialHousehold["gridSpNm"]!="GRID1","gridSpNm"] = "GRIDALL"
            # GRID 2 - 9 까지의 합계 명칭 변경 (GRID ALL)
            df_residentialHousehold = df_residentialHousehold.melt("gridSpNm")
            # 기존 데이터 프레임 녹이기 (melt) => gridSpNm 값 기준  // https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.melt.html 판다스 공식 문서 참조
            # GRID 는 두개로 구분됨 (GRID1 / GRIDALL)
            df_residentialHousehold["variable"] = df_residentialHousehold["variable"] + "_"+df_residentialHousehold["gridSpNm"]
            # melt 후 생성된 variable(주거종류) 값과 gridSPNm 의 String 합치기 진행
            df_residentialHousehold.drop(columns=["gridSpNm"],inplace=True)
            # gridSpNM 칼럼 제거 
            df_residentialHousehold.set_index("variable",inplace=True)
            # index를 variable로 생성함
            df_residentialHousehold  = df_residentialHousehold.T.reset_index(drop=True)
            # 데이터프레임 전치 후 데이터 최종 정리
        except:
            # 주거인 데이터 전처리 에러시 911 에러 발생
            error_code = '911'
            # 911 에러 발생 시 config 파일 내 에러 대치값으로 대치 (0으로 리턴)
            df_residentialHousehold = pd.DataFrame(_cfg["Preprocess_Subdata_Errorreturn"]["df_residentialHousehold"])
        
        # 통과율 데이터 전처리 및 데이터 프레임화
        # GRID1 / GRID 2-9 (평균)
        try:
            df_passRate["passRateSelCd"] = df_passRate["passRateSelCd"].astype(int)
            df_passRate["passRateSelCd"] = df_passRate["passRateSelCd"].map(_cfg["pass_rate"]) 
            df_passRate["passRateSelCd"] = df_passRate["passRateSelCd"].astype(int)
            # pass_rate (높음~낮음) 까지의 범주형 데이터를 숫자형 범주로 변경
            df_passRate = pd.DataFrame({"passRate_GRID1":[df_passRate.loc[df_passRate["gridSpNm"]=="GRID1","passRateSelCd"].sum()],"passRate_GRIDALL":np.round([df_passRate.loc[df_passRate["gridSpNm"]!="GRID1","passRateSelCd"].mean()])})
            # GRID 기준 합계 및 평균 계산 (GRID1 / GRID 2~9)
        except:
            # 통과율 전처리 에러 시 912 에러 발생
            error_code = '912'
            # 912 에러 발생 시 config 파일 내 에러 대치값으로 대치 (0으로 리턴)
            df_passRate = pd.DataFrame(_cfg["Preprocess_Subdata_Errorreturn"]["df_passRate"])
        
        # 배후시설 근무인 데이터 전처리 및 데이터프레임화
        # GRID1 / GRID 2-9 (합계)
        try:
            df_backFacilWorker.loc[df_backFacilWorker["gridSpNm"]=="GRID1","GRID"] = "GRID1"
            df_backFacilWorker.loc[df_backFacilWorker["gridSpNm"]!="GRID1","GRID"] = "GRIDALL"
            # 그리드 합계를 위한 데이터 전처리
            df_backFacilWorker = df_backFacilWorker.groupby(["GRID","bzcatCd"]).agg({"maleWrkrCnt":"sum","fmaleWrkrCnt":"sum"}).reset_index().melt(["GRID","bzcatCd"])
            # GRID, 업종별 근무인 기준 대한 남 + 여 합계 계산 => GRID / 업종별 근무인 기준 데이터 프레임 melt 진행
            df_backFacilWorker["Name"] = "backFacilWorker"+"_"+df_backFacilWorker["GRID"]+"_"+df_backFacilWorker["bzcatCd"]+"_"+df_backFacilWorker["variable"]
            # 데이터 열을 만들기 위한 Name 으로 대치 => GRID + bzcatCd + variable (남/녀 구분)
            df_backFacilWorker.drop(columns=["GRID","bzcatCd","variable"],inplace=True)
            # 불필요 칼럼 제거
            df_backFacilWorker.set_index("Name",inplace=True)
            # 인덱스 설정 (Name 기준)
            df_backFacilWorker = df_backFacilWorker.T.reset_index(drop=True)
            # 데이터 프레임 전치 후 인덱스 정리
        except:
            # 배후 시설 전처리 에러 시 913 에러 발생
            error_code = '913'
            df_backFacilWorker = pd.DataFrame(_cfg["Preprocess_Subdata_Errorreturn"]["df_backFacilWorker"])
        
        # 통행인 관련 데이터 전처리 및 데이터프레임화
        try:
            df_passerBy_New = pd.DataFrame()
            df_passerBy_New["passCnt1"] = df_passerBy["passCnt1G1"] + df_passerBy["passCnt1G2"]
            df_passerBy_New["passCnt2"] = df_passerBy["passCnt2G1"] + df_passerBy["passCnt2G2"]
            df_passerBy_New["passCnt3"] = df_passerBy["passCnt3G1"] + df_passerBy["passCnt3G2"]
            df_passerBy_New["passCnt4"] = df_passerBy["passCnt4G1"] + df_passerBy["passCnt4G2"]
            df_passerBy_New["passCnt5"] = df_passerBy["passCnt5G1"] + df_passerBy["passCnt5G2"]
            df_passerBy_New["passCnt6"] = df_passerBy["passCnt6G1"] + df_passerBy["passCnt6G2"]
            # G1(남) / G2 (여) 합계 계산 [나이대 기준]
            df_passerBy_New["timeZoneCd"] = df_passerBy["timeZoneCd"]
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
            df_passerBy_New = df_passerBy_New.T.reset_index(drop=True)
            # 데이터 프레임 전치 진행
        except:
            # 통행인 관련 데이터 전처리 에러시 914 에러 발생
            error_code = '914'
            df_passerBy_New = pd.DataFrame(_cfg["Preprocess_Subdata_Errorreturn"]["df_passerBy"])
        
        # 경쟁점 데이터 데이터 프레임화 및 전처리
        try:
            if df_competitionStore.empty: # 경쟁점 정보 데이터가 없을 경우
                column = pd.Series([i for i in _cfg["Final_Columns"]])
                column = column[column.str.contains("competitionStore")]
                df_competitionStore_Final = pd.DataFrame(columns = column)
                df_competitionStore_Final.loc[0,:]=0
                # 빈 데이터프레임으로 리턴하는 형태
            else:
                if (df_competitionStore["gridSpNm"]=='').sum() > 0: # 그리드 넘버가 넘어오지 않았을 경우 에러 처리
                    error_code = '915'
                    df_competitionStore_Final = pd.DataFrame(_cfg["Preprocess_Subdata_Errorreturn"]["df_competitionStore"])
                else: # 그리드 넘버가 정상적으로 넘어왔을 경우
                    df_competitionStore.drop(columns=_cfg["drop_Columns"],inplace=True)
                    # 불필요 칼럼 제거
                    df_competitionStore_Final = pd.DataFrame()
                    df_competitionStore_Final["competitionStore_GRID1"] = [len(df_competitionStore.loc[df_competitionStore["gridSpNm"]=="GRID1"])]
                    df_competitionStore_Final["competitionStore_GRIDALL"] = [len(df_competitionStore.loc[df_competitionStore["gridSpNm"]!="GRID1"])]
                    # 경쟁점 GRID별 개수로 변경
                    df_competitionStore_temp = df_competitionStore.groupby("regnRivalBizTypeCd").agg({"coNm":"count","avgDdSalesAmt":"mean","excluSqmtExtent":"mean"}).melt(ignore_index=False).reset_index()
                    # 경쟁점 Type 에 따른 (Type 코드 상세는 문서 참조) // # 경쟁점 타입 코드 별 개수 / 매출액 평균 / 점포 사이즈 평균
                    df_competitionStore_temp["columns"] = "competitionStore" + "_" + df_competitionStore_temp["variable"]+"_"+df_competitionStore_temp["regnRivalBizTypeCd"]
                    # 칼럼 정리
                    df_competitionStore_temp.drop(columns=["regnRivalBizTypeCd","variable"],inplace=True)
                    # 불필요 칼럼 제거
                    df_competitionStore_Final = pd.concat([df_competitionStore_Final,df_competitionStore_temp.set_index("columns").T.reset_index(drop=True)],axis=1)
                    # 경쟁점 데이터 최종 머지
        except:
            # 경쟁점 데이터 전처리 에러시 915 에러 발생
            error_code = '915'
            df_competitionStore_Final = pd.DataFrame(_cfg["Preprocess_Subdata_Errorreturn"]["df_competitionStore"])
        
        # 최종 데이터 Concat
        Final_df = pd.concat([df_origin,
                df_residentialHousehold,
                df_passRate,
                df_backFacilWorker,
                df_passerBy_New,
                df_competitionStore_Final],axis=1)
        
        # 결측치 최종 전처리 진행
        Final_df[_cfg["Columns_Fillna"]["string"]] = Final_df[_cfg["Columns_Fillna"]["string"]].fillna("missing")
        Final_df[_cfg["Columns_Fillna"]["binary"]] = Final_df[_cfg["Columns_Fillna"]["binary"]].fillna("N")
        Final_df.fillna(0,inplace=True)
        
        # 주소 데이터 시/도 단위 나누기
        Final_df["Address"] = Final_df["basicsAddr"].str.split(" ",expand=True)[0]
        
        # 주소 단위 네이밍 변환 (한글 => 영문으로 변경) [추후 One-hot 인코딩을 통한 지역별 매출 분포 반영을 하기 위함]
        Final_df["Address"] = Final_df["Address"].map(_cfg["convert_address"])
        
        # One-hot Encoding [categorical 데이터 / Binary 데이터 2종 모두 전처리 변환]
        encoder1_list = [_cfg[i] for i in _cfg["encoder_list1"]]
        encoder2_list = [_cfg[i] for i in _cfg["fillna_YN"]]
        encoder_Ibji1 = OneHotEncoder(categories=encoder1_list)
        encoder_Ibji2 = OneHotEncoder(categories=encoder2_list,drop="if_binary")
        # 2분류 값은 나머지 1개값 제거
        test_df_corr_ohe = encoder_Ibji1.fit_transform(Final_df[_cfg["encoder_list1"]])
        test_df_corr_ohe_2 = encoder_Ibji2.fit_transform(Final_df[_cfg["fillna_YN"]])
        # 최종 데이터 변환
        df_test_df_corr_ohe = pd.DataFrame(test_df_corr_ohe.toarray(),columns=encoder_Ibji1.get_feature_names_out(),index=Final_df.index)
        df_test_df_corr_ohe_2 =  pd.DataFrame(test_df_corr_ohe_2.toarray(),columns=encoder_Ibji2.get_feature_names_out(),index=Final_df.index)
        # 최종 데이터 프레임화
        drop_list = _cfg["encoder_list1"] + _cfg["fillna_YN"]
        df_test_final = pd.concat([Final_df.drop(columns=drop_list),df_test_df_corr_ohe,df_test_df_corr_ohe_2],axis=1)
        # 불필요 칼럼 제거
        return [df_test_final,error_code]
        
    except:
        # 에러 코드 리턴에 대한 문제점 해결 
        # 에러 코드에 따라, 에러코드를 리턴하도록 수정
        if error_code in ('910','911','912','913','914','915'):
            error_code = error_code
            df_test_final = pd.DataFrame(_cfg["origin_key_Error"])
            return [df_test_final,error_code]
        else:
        # 916 : Data Merge 에러  
            df_test_final = pd.DataFrame(_cfg["origin_key_Error"])
            error_code = '916' 
            return [df_test_final,error_code]