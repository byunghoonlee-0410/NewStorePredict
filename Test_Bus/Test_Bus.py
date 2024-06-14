import pandas as pd


def AA_Test():
    df_API = pd.read_csv(r"../Data/OriginDatalist/TrafficCardBigdataOrigin.csv",index_col=[0],dtype=str).reset_index(drop=True)
    df_bus_pop = pd.read_csv(r"../test_bus.csv",index_col=[0])

    final_result = []
    url_result = []
    for i in df_API.index:
        # tcboIdSttn,excclcAreaCdSttn,sttnId,sttnSggCd = final_subway_df.loc[i,"tcboIdSttn"],final_subway_df.loc[i,"excclcAreaCdSttn"],final_subway_df.loc[i,"sttnid"],final_subway_df.loc[i,"sggCd"]
        tcboIdSttn,excclcAreaCdSttn,sttnId,sttnSggCd = df_API.loc[i,"tcboIdSttn"],df_API.loc[i,"excclcAreaCdSttn"],df_API.loc[i,"sttnId"],'%2C'.join(df_API["sggCd"].unique())
        if df_API.loc[df_API.loc[i,["final_name"]].values[0]] in df_bus_pop.index.to_list()
            traffic_card_pop_url = f"https://stcis.go.kr/pivotIndi/indicatorAjax.do?indiCd=Z01710&siteGb=P&indiNm=1234&searchDateGubun=2&searchFromYear=2023&searchToYear=2023&searchFromMonth=2023-04&searchToMonth=2023-04&searchFromDay=2024-02-25&searchFromDayDD=20240225&searchToDay=2024-02-25&zoneSd=&zoneSgg=&zoneEmd=&zoneDstrct=&selectZoneSd=&selectZoneSgg=&tcboId=&excclcAreaCd=&routeId=&routeSdCd=&routeSggCd=&tcboIdSttn={tcboIdSttn}&excclcAreaCdSttn={excclcAreaCdSttn}&sttnId={sttnId}&sttnIdGrp=&sttnSdCd=&sttnSggCd={sttnSggCd}&searchODAreaGubun=&searchODAreaGubun_2=&rdStgptSel=Y&searchStgptZoneSd=&searchStgptZoneSgg=&searchStgptZoneEmd=&rdAlocSel=Y&searchAlocZoneSd=&searchAlocZoneSgg=&searchAlocZoneEmd=&pgngYn=N&daybyTblNm=DM_RUTBY_USECNT_T&mnbyTblNm=DM_MMBY_RUTBY_USECNT_T&yrbyTblNm=&dstrctTblNm=&mnbyDstrctTblNm=&yrbyDstrctTblNm="
            print(traffic_card_pop_url)
            df_subway_new = pd.read_html(traffic_card_pop_url,encoding="utf-8")[-1]
            df_subway_new.replace("조회된 조건에 데이터가 없습니다.",0,inplace=True)
            df_subway_new = df_subway_new.sum(axis=0).to_frame().T
            df_subway_new.index = [df_API.loc[i,["final_name"]]]
            final_result.append(df_subway_new)
            df = pd.concat(final_result)
            df.to_csv(r"../test_bus.csv")
            url_result.append({"name":df_API.loc[i,["final_name"]].values[0],"url":traffic_card_pop_url})
            df_url = pd.DataFrame(url_result)
            df_url.to_csv(r"../url_result_bus.csv")