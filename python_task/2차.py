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



qurey = '''
    SELECT
        PRD_SEQ,
        ACA_ROUND,
        ACA_ROUND_DATE,
        MODEL,
        MODEL_DETAIL,
        GRADE,
        GRADE_DETAIL,
        COLOR_API,
        MAKE_PRICE,
        START_PRICE,
        BIDDING_PRICE,
        KM,
        YEARS,
        FIRST_DATE,
        EVAL_TEXT,
        CHECK_TEXT,
        REPLACE_CORRECT,
        SHEET_CORRECT,
        REPLACE_COUNT,
        SHEET_COUNT,
        LAST_MONTH
    FROM TBL_CAR_AUCTION_LIST
    WHERE BIDDING_STATUS ='낙찰'
    AND ACA_ROUND_DATE < '2023-03-01'
    AND MODEL = '그랜저'
    '''

cursor = con.cursor(pymysql.cursors.DictCursor)
cursor.execute(qurey)
result = cursor.fetchall()
df = pd.DataFrame(result)
print(df)

df['REPLACE_COUNT'] = df['EVAL_TEXT'].str.count('교환')
df['SHEET_COUNT'] = df['EVAL_TEXT'].str.count('판금')
print(df)

for index, row in df.iterrows():
    prd_seq = row['PRD_SEQ']
    replace_count = row['REPLACE_COUNT']
    sheet_count = row['SHEET_COUNT']

    update_query = f'''
        UPDATE TBL_CAR_AUCTION_LIST
        SET REPLACE_COUNT = {replace_count}, SHEET_COUNT = {sheet_count}
        WHERE PRD_SEQ = {prd_seq}
    '''
    cursor.execute(update_query)

# nowDate = datetime.today()
# print(type(nowDate))

# for rows in result:
#     #최초 등록일을 날짜 타입으로 변환
#     firstDate = datetime.strptime(rows['FIRST_DATE'],'%Y-%m-%d')
#     print("firstDate:{0}  ==> nowDate:{1}".format(firstDate, nowDate))
    
#     #년도 차이를 기준으로 개월수 구함(*12)
#     yearDiff=(nowDate.year - firstDate.year)*12


#     #개월수 차이를 구함
#     monthDiff = nowDate.month - firstDate.month


#     #년도 기준 구한 개월수 차이에서 실제 개월6수 차이를 더함(-값이면 빼기됨)
#     print("====>months:{0}".format(yearDiff+monthDiff))
#     totalmonth=yearDiff+monthDiff
#     update_query = "UPDATE TBL_CAR_AUCTION_LIST SET LAST_MONTH = %s WHERE PRD_SEQ = %s"
#     cursor.execute(update_query, (totalmonth, rows['PRD_SEQ']))
   


con.commit()
con.close() 