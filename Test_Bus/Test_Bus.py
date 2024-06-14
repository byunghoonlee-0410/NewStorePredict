import pandas as pd
import os

def AA_Test(args):
    a,b,c,d,e = args[0],args[1],args[2],args[3],args[4]
    traffic_card_pop_url = f"https://stcis.go.kr/pivotIndi/indicatorAjax.do?indiCd=Z01710&siteGb=P&indiNm=1234&searchDateGubun=2&searchFromYear=2023&searchToYear=2023&searchFromMonth=2023-04&searchToMonth=2023-04&searchFromDay=2024-02-25&searchFromDayDD=20240225&searchToDay=2024-02-25&zoneSd=&zoneSgg=&zoneEmd=&zoneDstrct=&selectZoneSd=&selectZoneSgg=&tcboId=&excclcAreaCd=&routeId=&routeSdCd=&routeSggCd=&tcboIdSttn={a}&excclcAreaCdSttn={b}&sttnId={c}&sttnIdGrp=&sttnSdCd=&sttnSggCd={d}&searchODAreaGubun=&searchODAreaGubun_2=&rdStgptSel=Y&searchStgptZoneSd=&searchStgptZoneSgg=&searchStgptZoneEmd=&rdAlocSel=Y&searchAlocZoneSd=&searchAlocZoneSgg=&searchAlocZoneEmd=&pgngYn=N&daybyTblNm=DM_RUTBY_USECNT_T&mnbyTblNm=DM_MMBY_RUTBY_USECNT_T&yrbyTblNm=&dstrctTblNm=&mnbyDstrctTblNm=&yrbyDstrctTblNm="
    df_subway_new = pd.read_html(traffic_card_pop_url,encoding="utf-8")[-1]
    df_subway_new.replace("조회된 조건에 데이터가 없습니다.",0,inplace=True)
    df_subway_new = df_subway_new.sum(axis=0).to_frame().T
    df_subway_new.index = [e]
    if not os.path.exists(r"./test_bus.csv"):
        df_subway_new.to_csv(r"./test_bus.csv",index=True,mode="w")
    else:
        df_subway_new.to_csv(r"./test_bus.csv",index=True,mode="a",header=False)
    with open("./test_bus_url.csv","a",encoding="utf-8") as ff:
        save_name = str({e:traffic_card_pop_url})
        save_name_final = save_name+",\n"
        ff.write(save_name_final)