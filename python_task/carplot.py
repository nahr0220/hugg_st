import pymysql
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
import plotly.express as px
import seaborn as sns
from statsmodels.formula.api import ols

gvDB = pymysql.connect(
    user='daa_car_market', 
    passwd='autoplusdaa!@', 
    host='139.150.73.218', 
    db='CAR_MARKET_DB', 
    charset='utf8'
)


# 개월수 별로 금액 산정

query = " SELECT                    \
            PRD_SEQ                 \
            ,KM                     \
            ,CORRECT_RESULT         \
            ,PLATES_NUMBER           \
            ,(NEW_PRICE/10000) AS NEW_PRICE        \
            ,(MAKE_PRICE/10000) AS MAKE_PRICE       \
            ,ROUND(START_PRICE) AS START_PRICE            \
            ,ROUND(BIDDING_PRICE) AS BIDDING_PRICE          \
            ,RESIDUAL_RESULT          \
            ,COLOR_DEFINE          \
            ,COLOR_CORRECT          \
            ,REPLACE_CORRECT          \
            ,SHEET_CORRECT          \
        FROM TBL_CAR_AUCTION_LIST   \
        WHERE STATUS ='1'              \
        AND ACA_ROUND_DATE >= '2023-03-01'  \
        AND ACA_ROUND_DATE < '2023-04-01'  \
        AND BIDDING_PRICE > 0  \
        AND MODEL = 'G80'        \
        AND BIDDING_STATUS IN ('낙찰','상담체결') \
        AND RESIDUAL_RESULT IS NOT NULL \
"
#print(query)
cursor = gvDB.cursor(pymysql.cursors.DictCursor)
cursor.execute(query)
result=cursor.fetchall()
df = pd.DataFrame(result)

#print(df)

gvDB.commit()
gvDB.close()

# df.to_csv('mssSummaryData.txt')

df.head()
df.describe()

#statsmodel을 통해 회귀식의 회귀계수(기울기, 절편) 확인
a = ols('CORRECT_RESULT ~ KM', data=df).fit()
a.summary()
#print(a.rsquared)
기울기 =round(a.params[1]*10000,4)
절편 = round(a.params.Intercept,4)*10000

for rows in result:
   
    회기보정값 = (기울기*rows['KM'])+(절편)
    print("\n\n####기울기:{0}##절편:{1}##주행거리:{2}".format((기울기),절편, rows['KM']))
    correctPer = (round(rows['CORRECT_RESULT'],2) - round((회기보정값/10000),2))/round((회기보정값/10000),2)*100
    print("PLATE_NUMBER:"+str(rows['PLATES_NUMBER'])+" | PRD_SEQ:"+str(rows['PRD_SEQ'])+" | NEW_PRICE:"+str(rows['NEW_PRICE'])+" | MAKE_PRICE :"+str(rows['MAKE_PRICE'])+" | START_PRICE: "+str(rows['START_PRICE'])+" | BIDDING_PRICE:"+str(rows['BIDDING_PRICE']))    
    if round(rows['CORRECT_RESULT'],2) < round((회기보정값/10000),2):
        #회귀 보정값이 더 큰 경우
        print("XXXX result:{0} / 보정결과(correct_result):{1}% / 보정회귀값(correct_residul):{2}%".format(correctPer, round(rows['CORRECT_RESULT'],2), round(회기보정값/10000,2) ) )
    else:
        print("OOOO result:{0} / 보정결과(correct_result):{1}% / 보정회귀값(correct_residul):{2}%".format(correctPer, round(rows['CORRECT_RESULT'],2), round(회기보정값/10000,2) ) )
            
    query1 = "UPDATE TBL_CAR_AUCTION_LIST    \
         SET CORRECT_RESIDUAL =  %s     \
            CORRECT_WEIGHT   =  %s       \
        WHERE PRD_SEQ = %s            \
        "
    #queryData = cursor.executemany(회기보정값,기울기,rows['PRD_SEQ'])
    #print(query1)
    #cursor = gvDB.cursor(pymysql.cursors.DictCursor)
    #cursor.execute(query1)

fig = px.scatter(df, x='KM',y='CORRECT_RESULT',trendline="ols", trendline_options=dict(log_x=True))  #비선형
#fig = px.scatter(df, x='KM',y='CORRECT_RESULT',trendline="ols")   #선형
#px.xlabel('KM', labelpad=15)
#px.ylabel('Correct Residual', labelpad=20)
fig.show()


