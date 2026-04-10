import pymysql
import numpy as np
import pandas as pd
from datetime import datetime
from scipy import stats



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


def mode(numbers):
    count_dict = {} # 딕셔너리 생성
    max_count = 0  # 카운트 변수 생성 
    mode_values = [] # 리스트 생성

    for num in numbers:    # 각 요소의 개수 저장
        if num in count_dict:
            count_dict[num] += 1
        else:
            count_dict[num] = 1

        if count_dict[num] > max_count:
            max_count = count_dict[num]

    for num, count in count_dict.items():   # 최종 최빈값을 리스트에 추가
        if count == max_count:
            mode_values.append(num)

    return mode_values

bidding_prices = df['BIDDING_PRICE'].astype(float).tolist()
mode_price = mode(bidding_prices)

print("최빈값:", mode_price)
