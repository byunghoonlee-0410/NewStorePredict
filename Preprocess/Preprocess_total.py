"""
초기 입력 데이터 머지를 위한 함수 기반 데이터 머지
유사점 로직 구현 관련 함수 및 Class 사용
"""
from Preprocess.FindSimilityStore import *
from Preprocess.OriginDataMerge import *
import pyproj
import pickle
import re

global _cfg
with open(r'./config.yaml','r',encoding='utf-8') as f:
    _cfg = yaml.load(f,Loader=yaml.FullLoader)

def Preprocess(py_data):
    """
    최종 전처리 프로세스
    """
    def load_model(filename):
        """
        데이터 스케일링 모델 로딩
        """
        load_path = filename
        return pickle.load(open(load_path,"rb"))
    
    # 원본 데이터 전처리
    Make_Coordinate_input = Origin_data_preprocess(py_data) #입력된 데이터 전처리 진행
    error_code = Make_Coordinate_input[1] # error 코드 가져오기
    final_df = Make_Coordinate_input[0] # 전처리 완료된 최종 데이터 프레임 가져오기
    if error_code in ['900','901']:
        try:
    # 좌표값 부여
            API_Input = Make_Coordinate(Make_Coordinate_input) # 좌표 검색용 함수 불러오기
            print(API_Input)
            API_Result = API_Input[0] # API 결과 가져오기
            error_code = API_Input[1] # error_code 가져오기
            if error_code in ['900','901']:
                x=float(API_Result[0]) # API 결과 중 위도
                y=float(API_Result[1]) # API 결과 중 경도
                error_code = error_code
                KATEC = {'proj': 'tmerc', 'lat_0': '38N', 'lon_0': '128E', 
                    'ellps': 'bessel', 'x_0': '400000', 'y_0': '600000',
                    'k': '0.9999', 'units': 'm',
                    'towgs84': '-115.80,474.99,674.11,1.16,-2.31,-1.63,6.43'}
                WGS84 = {'proj': 'latlong', 'datum': 'WGS84', 'ellps': 'WGS84'}
                katec_proj = pyproj.Proj(**KATEC)
                wgs84_proj = pyproj.Proj(**WGS84)
                transformer = pyproj.transform(wgs84_proj,katec_proj,x,y)  
                final_df["str_xcoor"] = transformer[0] # X 좌표계
                final_df["str_ycoor"] = transformer[1] # Y 좌표계
            else:
                x=y=0
                error_code=error_code
            # 좌표 변환 (위경도 => KATEC)

        except:
            # 에러 코드 처리 (좌표 검색 불가시 931 에러 발생)
            error_code = '931'
            final_df["str_xcoor"] = 0
            final_df["str_ycoor"] = 0
    else:
        # 에러 코드 처리 (기존 에러코드가 잇을 경우 0으로 모두 리턴)
        error_code = error_code
        final_df["str_xcoor"] = 0
        final_df["str_ycoor"] = 0        
    

    # 최종 데이터  + 오픈메이트 데이터 매핑
    try:
        # 좌표를 기반으로 한 OpenMate 데이터 Mapping (약 120개 정도의 칼럼) 
        OpenMate_Origin = CountByKATECH([final_df,error_code]) # 오픈 메이트 데이터 매핑
        merge_result = OpenMate_Origin.merge_data() # 오픈 메이트 데이터 머지 진행
        Df_openmate = merge_result[0] # 머지된 최종 테이블
        error_code = merge_result[1] # error 발생시 error 코드 리턴 (900,901도 리턴되나 정상 로직으로 진행됨)
        # 유사점 로직 진행
        
        if error_code in ['900','901']: 
            Df_Final_result = pd.concat([final_df,Df_openmate],axis=1)
            # 오픈 메이트데이터 + 최종 데이터 합치기
            Df_Final_result.set_index(["rlestCd","rlestNm"],inplace=True)
            # 인덱스 설정
            Output_FSS = Find_Simillity_Store([Df_Final_result,error_code])
            # 유사점 검색 로직 진행 
            Df_Simimility_store = Output_FSS[0]
            # 유사점 테이블 
            error_code = Output_FSS[1]
            # 유사점 테이블 생성시 에러코드 발생 여부 확인
            Df_Final_result["SimStoreMean"] = Df_Simimility_store["Sales"].mean()
            # 유사점 10개 점포 평균값
            Df_Final_result["SimStoreMax"] = Df_Simimility_store["Sales"].max()
            # 유사점 최대값
            Df_Final_result["SimStoreMin"] = Df_Simimility_store["Sales"].min()
            # 유사점 최소값
            Df_Final_result.drop(columns=_cfg["Final_Drop_Columns"],inplace=True)
            # 불필요 칼럼 최종 드랍
            Df_Final_result.drop(columns=_cfg["MultiCoor_Drop_Columns"],inplace=True)
            # 좌표값 칼럼 드랍
            Df_Final_result.fillna(0,inplace=True)
            # 최종 결측치 0으로 대치
        else:
            # 에러 발생 시 모두 0으로 결과 리턴
            Df_Final_result = pd.concat([final_df,Df_openmate],axis=1)
            Df_Final_result.set_index(["rlestCd","rlestNm"],inplace=True)
            Df_Simimility_store = pd.DataFrame({'SimilarityOpenmate': {('0', '0') : 0.0, 
                            ('1', '1'): 0.0, 
                            ('2', '2'): 0.0, 
                            ('3', '3'): 0.0, 
                            ('4', '4'): 0.0},
                            'Sales': {('0', '0'): 0, 
                                        ('1', '1'): 0, 
                                        ('2', '2'): 0, 
                                        ('3', '3'): 0, 
                                        ('4', '4'): 0}})
            Df_Final_result["SimStoreMean"] = 0
            Df_Final_result["SimStoreMax"] = 0
            Df_Final_result["SimStoreMin"] = 0
            Df_Final_result.drop(columns=_cfg["Final_Drop_Columns"],inplace=True)
            Df_Final_result.drop(columns=_cfg["MultiCoor_Drop_Columns"],inplace=True)
            Df_Final_result.fillna(0,inplace=True)  
        if len(Df_Final_result) != len(_cfg["Final_Columns"]):
            Df_Final_result.loc[:,pd.Index(_cfg["Final_Columns"]).difference(Df_Final_result.columns)] = 0
            # 최종 학습 데이터 테이블 간 칼럼 비교 (칼럼 맞추기 & 빈값 0으로 대치)   
        Df_Final_result_order = Df_Final_result[_cfg["Final_Columns"]]
        # 데이터 스케일링 진행
        scaler = load_model(r"./Models/Preprocessing/S_Scaler.pkl")
        # 학습 데이터 셋 scaler 불러오기
        Df_Final_result_order_scaler = pd.DataFrame(scaler.transform(Df_Final_result_order),index = Df_Final_result_order.index, columns = Df_Final_result_order.columns)
        # SEGMENT 명칭 변경
        final_df.rename(columns={"oldAddr":"SEGMENT"},inplace=True)
        
        # 지번 주소 리스트 형태로 리턴하도록 string split 진행
        df_Seg = pd.read_csv(r"./Data/SegTable/SegDataOrigin.csv",encoding="cp949").fillna("")
        list_address = final_df["SEGMENT"].str.split(" ").to_list()[0]
        compile_Gu = re.compile(".+[구]{1}$") # 구단위 검색 정규식
        compile_Upmyundong = re.compile(".+[읍|면|동|가|로]{1}$") #읍면동 포함해서 따로 따기
        compile_Upmyundong_2 = re.compile("(.+)[읍|면|동|가|로]{1}$") # 읍면동 구분없이 따로 따기
        compile_Upmyundong_3 = re.compile("([가-힣]+)[0-9]+$") # 행정동으로 구분되는 경우 파싱(OO2동, OO3동 등)
        if list_address[0] not in ("서울","인천","광주","대구","대전","부산","울산","세종"): # 특별시(1개), 광역시(6개), 세종 제외 후 도단위 탐색
            """
            도 : 경기도, 경상도(남/북), 전라도(남/북), 충청도(남/북), 제주도
            Case 1 : [도, 시/군, 읍면동]
            Case 2 : [도, 시/군, None]
            Case 3 : [도, 시/군 + 구, 읍면동]
            Case 4 : [도, 시/군 + 구, None]
            """
            Do_result = list_address[0] # 도 결과
            compile_SiGun = re.compile(".+[시|군]{1}$") # 시/군 단위 검색 정규식
            SiGun_result = compile_SiGun.findall(list_address[1])[0] # 1차 정규식 파인딩
            if len(compile_Gu.findall(list_address[2])) > 0: # 구가 존재하는 경우
                Gu_result = compile_Gu.findall(list_address[2])[0]
                list_address_result = [Do_result, SiGun_result + " " + Gu_result, ""] # 구까지만 존재하고 없는 케이스
                list_address_result_2 = [Do_result, SiGun_result + " " + Gu_result, ""]
                list_address_result_3 = [Do_result, SiGun_result + " " + Gu_result, ""]
                if len(list_address) >= 4: # 읍면동 케이스 
                        # 읍면동 단위 검색 정규식
                    if len(compile_Upmyundong.findall(list_address[3])) > 0: # [도, [시/군 + 구], 읍/면/동] 으로 2차 구성 진행
                        list_address_result = [Do_result, SiGun_result + " " + Gu_result, compile_Upmyundong.findall(list_address[3])[0]]
                        list_address_result_2 = [Do_result, SiGun_result + " " + Gu_result, compile_Upmyundong_2.findall(list_address[3])[0]]
                        if bool(compile_Upmyundong_3.match(compile_Upmyundong_2.findall(list_address[3])[0])):
                            list_address_result_3 = [Do_result, SiGun_result + " " + Gu_result, compile_Upmyundong_3.findall(compile_Upmyundong_2.findall(list_address[3])[0])[0]]
                    else:
                        list_address_result = [Do_result, SiGun_result + " " + Gu_result, ""]
                        list_address_result_2 = [Do_result, SiGun_result + " " + Gu_result, ""]
                        list_address_result_3 = [Do_result, SiGun_result + " " + Gu_result, ""]
                else:
                    list_address_result = [Do_result, SiGun_result + " " + list_address[2],""]
                    list_address_result_2 = [Do_result, SiGun_result + " " + list_address[2],""]
                    list_address_result_3 = [Do_result, SiGun_result + " " + list_address[2],""]
            else: # 구가 존재하지 않을 경우
                list_address_result = [Do_result, SiGun_result, ""]
                list_address_result_2 = [Do_result, SiGun_result, ""]
                list_address_result_3 = [Do_result, SiGun_result, ""]
                if len(compile_Upmyundong.findall(list_address[2])) > 0:
                    list_address_result = [Do_result, SiGun_result, compile_Upmyundong.findall(list_address[2])[0]]
                    list_address_result_2 = [Do_result, SiGun_result, compile_Upmyundong_2.findall(list_address[2])[0]]
                    if bool(compile_Upmyundong_3.match(compile_Upmyundong_2.findall(list_address[2])[0])):
                        list_address_result_3 = [Do_result, SiGun_result, compile_Upmyundong_3.findall(compile_Upmyundong_2.findall(list_address[2])[0])[0]]
                else:
                    list_address_result = [Do_result, SiGun_result, ""]
                    list_address_result_2 = [Do_result, SiGun_result, ""]
                    list_address_result_3 = [Do_result, SiGun_result, ""]
            
        elif list_address[0] in ("서울","인천","광주","대구","대전","부산","울산","세종"): # 시단위 탐색 진행
            """
            시단위 케이스
            Case 1 : [시, 구, 읍면동]
            Case 2 : [시, 구, None]
            Case 3 : [시, None, 읍면동]
            Case 4 : [시, None, None]
            """
            Si_result = list_address[0] # 시 정의
            # 구단위 검색
            compile_Gu = re.compile(".+[구|군]{1}$") # 구단위 검색 정규식
            if len(compile_Gu.findall(list_address[1])) > 0: # 시단위 내에서 구의 경우만 탐색
                list_address_result = [Si_result, list_address[1], ""]
                list_address_result_2 = [Si_result, list_address[1], ""] # 구가 있을 경우 3단위로 나눠서 가능함.
                list_address_result_3 = [Si_result, list_address[1], ""]
                if len(compile_Upmyundong.findall(list_address[2])) > 0 :
                    list_address_result = [Si_result, list_address[1], compile_Upmyundong.findall(list_address[2])[0]]
                    list_address_result_2 = [Si_result, list_address[1], compile_Upmyundong_2.findall(list_address[2])[0]]
                    if bool(compile_Upmyundong_3.match(compile_Upmyundong_2.findall(list_address[2])[0])):
                        list_address_result_3 = [Si_result, list_address[1], compile_Upmyundong_3.findall(compile_Upmyundong_2.findall(list_address[2])[0])[0]]
                else:
                    list_address_result = [Si_result, list_address[1], ""]
                    list_address_result_2 = [Si_result, list_address[1], ""]
                    list_address_result_3 = [Si_result, list_address[1], ""]
            elif len(compile_Upmyundong.findall(list_address[1])) > 0:
                list_address_result = [Si_result, "", compile_Upmyundong.findall(list_address[1])[0]]
                list_address_result_2 = [Si_result, "", compile_Upmyundong_2.findall(list_address[1])[0]]
                if bool(compile_Upmyundong_3.match(compile_Upmyundong_2.findall(list_address[1])[0])):
                    list_address_result_3 = [Si_result, "", compile_Upmyundong_3.findall(compile_Upmyundong_3.findall(list_address[1])[0])[0]]
            else:
                list_address_result = [Si_result, "", ""]
                list_address_result_2 = [Si_result, "", ""]
                list_address_result_3 = [Si_result, "", ""]
        else:
            list_address_result = ["","",""]
            list_address_result_2 = ["","",""]
            list_address_result_3 = ["","",""]
        # 전처리 코드 끝 
        # SEG 계층 탐색
        if len(df_Seg.loc[(df_Seg["CTP_KOR_NM"]==list_address_result_3[0])&(df_Seg["SIG_KOR_NM"]==list_address_result_3[1])&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result_3[2])))]) >= 2:  #겹치는 케이스가 생길경우
                if len(df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result_2[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result_2[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result_2[2])))]) >= 2: #2단계에서도 겹칠 경우
                    if len(df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result[2])))]) >= 2: # 최종에서 겹치는 경우
                        if len(df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result[2])))&(df_Seg["SEGMENT"]==("SegB"))]) >= 1:
                            df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result[2]))),"Check"] = 1
                            final_df.loc[0,"SEG"] = "SegB"
                        elif len(df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result[2])))&(~df_Seg["SEGMENT"]==("SegB"))&(df_Seg["SEGMENT"]==("SegC"))]) >= 1:
                            df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result[2]))),"Check"] = 1
                            final_df.loc[0,"SEG"] = "SegC"
                        else:
                            df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result[2]))),"Check"] = 1
                            final_df.loc[0,"SEG"] = df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result[2]))),"SEGMENT"]
                    elif len(df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result[2]))),"Check"]) == 1:
                        df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result[2]))),"Check"] = 1
                        final_df.loc[0,"SEG"] = df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result[2]))),"SEGMENT"].values
                    else:
                        final_df.loc[0,"SEG"] = ""
                elif len(df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result_2[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result_2[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result_2[2])))]) == 1:
                    df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result_2[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result_2[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result_2[2]))),"Check"] = 1
                    final_df.loc[0,"SEG"] = df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result_2[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result_2[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result_2[2]))),"SEGMENT"].values
                else:
                    final_df.loc[0,"SEG"] = ""
        elif len(df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result_3[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result_3[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result_3[2])))]) == 1: # 최종 세그가 1개만 잡힐경우
            df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result_3[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result_3[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result_3[2]))),"Check"] = 1
            final_df.loc[0,"SEG"] = df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result_3[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result_3[1]))&((df_Seg["EMD_KOR_NM"].str.startswith(list_address_result_3[2]))),"SEGMENT"].values
        else: # 파이널 세그가 없을 경우 빈값 부여
            final_df.loc[0,"SEG"] = ""
        
        if final_df.loc[0,"SEG"] == "": # 세그 미부여시 앞단으로 부여하기 (최종단계)
            if len(df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result[1]))&(df_Seg["EMD_KOR_NM"]==""),"SEGMENT"]) != 0: 
                final_df.loc[0,"SEG"] = df_Seg.loc[(df_Seg["CTP_KOR_NM"]==(list_address_result[0]))&(df_Seg["SIG_KOR_NM"]==(list_address_result[1]))&(df_Seg["EMD_KOR_NM"]==""),"SEGMENT"].values
            else:
                error_code = "990"
                Df_Final_result_order = pd.DataFrame()
                Df_Final_result_order= {i:0 for i in _cfg["Final_Columns"]}
                Df_Simimility_store = pd.DataFrame({'SimilarityOpenmate': {('0', '0') : 0.0, 
                    ('1', '1'): 0.0, 
                    ('2', '2'): 0.0, 
                    ('3', '3'): 0.0, 
                    ('4', '4'): 0.0},
                    'Sales': {('0', '0'): 0, 
                                ('1', '1'): 0, 
                                ('2', '2'): 0, 
                                ('3', '3'): 0, 
                                ('4', '4'): 0}})
                return [Df_Final_result_order,Df_Simimility_store,error_code]
        
        Df_Final_result_order_scaler["SEG"] = final_df.loc[0,"SEG"]
        print(Df_Final_result_order_scaler)
        # 원핫인코딩 진행
        Df_Final_result_order_scaler.loc[Df_Final_result_order_scaler["SEG"]=="SegA",["B","C"]] = [0,0]
        Df_Final_result_order_scaler.loc[Df_Final_result_order_scaler["SEG"]=="SegB",["B","C"]] = [1,0]
        Df_Final_result_order_scaler.loc[Df_Final_result_order_scaler["SEG"]=="SegC",["B","C"]] = [0,1]
        Df_Final_result_order_scaler.drop(columns=["SEG"],inplace=True)
        
        return [Df_Final_result_order_scaler, Df_Simimility_store,error_code]
    
    except:
        error_code = '932'
        Df_Final_result_order = pd.DataFrame()
        Df_Final_result_order= {i:0 for i in _cfg["Final_Columns"]}
        # Df_Final_result_order_Final = pd.concat([Df_Final_result_order,df_Final_Seg,axis=1])
        Df_Simimility_store = pd.DataFrame({'SimilarityOpenmate': {('0', '0') : 0.0, 
                ('1', '1'): 0.0, 
                ('2', '2'): 0.0, 
                ('3', '3'): 0.0, 
                ('4', '4'): 0.0},
                'Sales': {('0', '0'): 0, 
                            ('1', '1'): 0, 
                            ('2', '2'): 0, 
                            ('3', '3'): 0, 
                            ('4', '4'): 0}})
        return [Df_Final_result_order,Df_Simimility_store,error_code]