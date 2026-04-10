import pymysql
import numpy as np
import pandas as pd
from datetime import datetime
from scipy import stats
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
list = {"value":[], "count":[]}
df["BIDDING_PRICE"]=(pd.to_numeric(np.where(df["BIDDING_PRICE"] == '0', df["START_PRICE"],df["BIDDING_PRICE"])))
array = []


for index, rows in df.iterrows():    
    if rows["BIDDING_PRICE"] in list["value"]:
        index = list["value"].index(rows["BIDDING_PRICE"])
        list["count"][index] = list["count"][index]+1
    else:
        list["value"].append(rows["BIDDING_PRICE"])
        list["count"].append(1)
   
array = [i for i, ele in enumerate(list["count"]) if ele == max(list["count"]) ]
print(array)
for rows in array:
    print(list["value"][rows])
   
con.commit()
con.close()
