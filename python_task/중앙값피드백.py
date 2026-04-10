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
        AND MODEL_DETAIL='그랜저IG'
    '''
cursor = con.cursor(pymysql.cursors.DictCursor)
cursor.execute(qurey)
result = cursor.fetchall()
df = pd.DataFrame(result)
df["BIDDING_PRICE"]=np.where(df["BIDDING_PRICE"] == '0', df["START_PRICE"],df["BIDDING_PRICE"])
df["BIDDING_PRICE"]=pd.to_numeric(df["BIDDING_PRICE"])


# BIDDING_PRICE 컬럼을 오른 차순으로 정렬 (ascending:True 오른차순,  내림차순)
df=df.sort_values(by=["BIDDING_PRICE"], ascending=True )


#index값 초기화(reset)
df = df.reset_index(drop=True)


#짝수 체크 0:짝수, 1:홀수
evenCheck = len(df.index)%2


#가운데 배열숫자
medianArray = math.trunc(len(df.index)/2)


if evenCheck == 0:
    print("짝수>가운데 배열 번호:{0}".format(medianArray))
    avg= math.trunc((int(df.loc[[medianArray],["BIDDING_PRICE"]]) + int(df.loc[[medianArray-1],["BIDDING_PRICE"]]))/2)
    print("AverageValue:{0}".format(avg))
else:
    print("홀수>가운데 배열 번호:{0}".format(medianArray))
    print("SingleValue:{0}".format(df.loc[[medianArray-1],["BIDDING_PRICE"]]))
