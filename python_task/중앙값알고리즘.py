import pymysql
import numpy as np
import pandas as pd
from datetime import datetime



con = pymysql.connect(
    user='daa_car_market',
    passwd='autoplusdaa!@',
    host='139.150.73.218',
    db='CAR_MARKET_DB',
    charset='utf8'
)

qurey='''SELECT
        PRD_SEQ
        ,ACA_ROUND
        ,ACA_ROUND_DATE
        ,MODEL
        ,MODEL_DETAIL
        ,GRADE
        ,GRADE_DETAIL
        ,COLOR_API
        ,MAKE_PRICE
        ,START_PRICE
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
    AND MODEL_DETAIL='그랜저IG';
    '''

cursor = con.cursor(pymysql.cursors.DictCursor)
cursor.execute(qurey)
result = cursor.fetchall()
df = pd.DataFrame(result)

for index, row in df.iterrows():
    prd_seq = row['PRD_SEQ']
    bidding_price = float(row['BIDDING_PRICE'])
    start_price = float(row['START_PRICE'])
    
    if bidding_price == 0:
        update_query = f"UPDATE TBL_CAR_AUCTION_LIST SET BIDDING_PRICE = {start_price} WHERE PRD_SEQ = {prd_seq}"
        cursor.execute(update_query)


con.commit()
con.close() 

def median(data):
    data2=sorted(data)   # 데이터 정렬
    n=len(data2)  # 개수 구하기 
    if n%2==0:   # 데이터 개수가 짝수인 경우
        num=n//2
        med=(data2[num]+data2[num-1])/2

    else :   # 데이터 개수가 홀수인 경우
        num=n//2
        med=data2[num]
    return med


bidding_prices = df['BIDDING_PRICE'].astype(float).tolist()
median_price = median(bidding_prices)

print("중앙값:", median_price)
