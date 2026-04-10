import pymysql
import numpy as np
import pandas as pd




con = pymysql.connect(
    user='daa_car_market',
    passwd='autoplusdaa!@',
    host='139.150.73.218',
    db='CAR_MARKET_DB',
    charset='utf8'
)




cursor = con.cursor()


'''
CREATE TABLE TBL_CAR_AUCTION_GRUOP (
    MODEL VARCHAR(100),
    MODEL_DETAIL VARCHAR(100),
    YEARS VARCHAR(100),
    COLOR VARCHAR(100),
    GEARBOX VARCHAR(100),
    MIN_PRICE INT(10),
    MAX_PRICE INT(10),
    AVG_PRICE INT(10),
    KIND VARCHAR(100)
)
'''


qurey='''
        SELECT
            MODEL
            ,MODEL_DETAIL
            ,YEARS
            ,COLOR_API AS COLOR
            ,MISSION
            ,MIN(CAST(BIDDING_PRICE AS INTEGER )) AS MIN_PRICE
            ,MAX(CAST(BIDDING_PRICE AS INTEGER )) AS MAX_PRICE
            ,AVG(CAST(BIDDING_PRICE AS INTEGER )) AS AVG_PRICE
            ,COUNT(*) AS COUNT
        FROM TBL_CAR_AUCTION_LIST
        WHERE BIDDING_STATUS = '낙찰'
        AND ACA_ROUND_DATE >='2023-04-01'
        AND MODEL ='그랜저'
        GROUP BY MODEL, MODEL_DETAIL, YEARS,  COLOR_API , MISSION
        ORDER BY YEARS DESC
'''


cursor.execute(qurey)
result = cursor.fetchall()


df = pd.DataFrame(result, columns=['MODEL', 'MODEL_DETAIL', 'YEARS', 'COLOR', 'MISSION', 'MIN_PRICE', 'MAX_PRICE', 'AVG_PRICE', 'COUNT'])


print(df)

for rows in result:
    query1 = "INSERT INTO TBL_CAR_AUCTION_GRUOP (MODEL, MODEL_DETAIL, YEARS, COLOR, GEARBOX, MIN_PRICE, MAX_PRICE, AVG_PRICE, KIND) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
    cursor.execute(query1, (rows[0], rows[1], rows[2], rows[3], rows[4], rows[5], rows[6], rows[7], rows[8]))
    con.commit()

print(query1)

cursor.close()

