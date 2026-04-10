import pymysql
import numpy as np
import pandas as pd
from datetime import datetime
import math

con = pymysql.connect(
    user='daa_car_market',
    passwd='autoplusdaa!@',
    host='139.150.73.218',
    db='CAR_MARKET_DB',
    charset='utf8'
)


qurey='''SELECT
            START_PRICE
            ,BIDDING_PRICE
            ,KM
            ,YEARS
            ,FIRST_DATE
            ,EVAL_TEXT
            ,CHECK_TEXT
            ,REPLACE_CORRECT
            ,SHEET_CORRECT
            ,REPLACE_COUNT
            ,SHEET_COUNT
            ,LAST_MONTH
        FROM TBL_CAR_AUCTION_LIST
        WHERE BIDDING_STATUS IN ('상담체결','낙찰')
        AND ACA_ROUND_DATE >='2023-03-01'
        AND MODEL='그랜저'
        AND MODEL_DETAIL='그랜저IG'
'''
cursor = con.cursor(pymysql.cursors.DictCursor)
cursor.execute(qurey)
result = cursor.fetchall()
df = pd.DataFrame(result)
df["BIDDING_PRICE"]=np.where(df["BIDDING_PRICE"] == '0', df["START_PRICE"],df["BIDDING_PRICE"])
df["BIDDING_PRICE"]=pd.to_numeric(df["BIDDING_PRICE"])


idx=df[(df["BIDDING_PRICE"] == '0') & (df["START_PRICE"] == '0')].index
df.drop(idx, inplace=True)


df=df.sort_values(by=["BIDDING_PRICE"], ascending=True)
mid=np.median(df['BIDDING_PRICE'])
avg=np.mean(df['BIDDING_PRICE'])
print('중앙값:',mid)
print('평균:',avg)

if mid>avg:
    value=avg
else:
    value=mid

max=value+value*0.6
min=value-value*0.6
print('최댓값:',max)
print('최소값:',min)
df=df[(df['BIDDING_PRICE']<=max) & (df['BIDDING_PRICE']>=min)]
print(df)


