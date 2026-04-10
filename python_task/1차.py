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
        SHEET_COUNT
    FROM TBL_CAR_AUCTION_LIST
    WHERE BIDDING_STATUS ='낙찰'
    AND ACA_ROUND_DATE < '2023-03-01'
    AND MODEL = '그랜저'
    '''

# qurey2 = '''
#     UPDATE TBL_CAR_AUCTION_LIST
#     SET REPLACE_COUNT = (LENGTH(EVAL_TEXT) - LENGTH(REPLACE(EVAL_TEXT, '교환', ''))) / LENGTH('교환')
#     WHERE PRD_SEQ = %(prd_seq)s
#     '''

# qurey3 = '''
#     UPDATE TBL_CAR_AUCTION_LIST
#     SET SHEET_COUNT = (LENGTH(EVAL_TEXT) - LENGTH(REPLACE(EVAL_TEXT, '판금', ''))) / LENGTH('판금')
#     WHERE PRD_SEQ = %(prd_seq)s
#     '''


# cursor = con.cursor(pymysql.cursors.DictCursor)
# cursor.execute(qurey)
# result = cursor.fetchall()
# df = pd.DataFrame(result)
# print(df)

# for rows in result:
#     cursor.execute(qurey2, {'prd_seq': rows['PRD_SEQ']})
#     cursor.execute(qurey3, {'prd_seq': rows['PRD_SEQ']})
#     con.commit()

# con.close()

qurey4='''
        UPDATE TBL_CAR_AUCTION_LIST
        SET LAST_MONTH=TIMESTAMPDIFF(MONTH,FIRST_DATE,NOW())
        WHERE FIRST_DATE IS NOT NULL
        AND PRD_SEQ = %(prd_seq)s
        '''

cursor = con.cursor(pymysql.cursors.DictCursor)
cursor.execute(qurey)
result = cursor.fetchall()
df = pd.DataFrame(result)
print(df)
for rows in result:
    cursor.execute(qurey4, {'prd_seq': rows['PRD_SEQ']})
    con.commit()

con.close()

