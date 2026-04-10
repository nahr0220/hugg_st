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

df['FIRST_DATE'] = pd.to_datetime(df['FIRST_DATE'])
df['FIRST_DATE']=df['FIRST_DATE'].dt.year
print(df['FIRST_DATE'])
print('최소년도:',min(df['FIRST_DATE']))
print('최대년도:',max(df['FIRST_DATE']))

before_data = []
this_data = []
in_result = []
fin_result = []

grouped_data = df.groupby('FIRST_DATE')

for year, group in grouped_data:
    for idx, row in group.iterrows():
        model = row['MODEL']
        detail_model = row['MODEL_DETAIL']
        year=row['FIRST_DATE']
        price = row['BIDDING_PRICE']
        this_data = [model, detail_model, year, price]
        
        if len(before_data) == 0:
            before_data = this_data
            in_result.append(before_data)
        else:
            if (before_data[0] == model and before_data[1] == detail_model and before_data[2] == year):
                in_result.append(this_data)
            else:
                fin_result.append(in_result)
                in_result = []
                in_result.append(this_data)

            before_data = this_data

fin_result.append(in_result) 

res=pd.DataFrame()
for f_r in fin_result:
    sample_df = pd.DataFrame(f_r, columns=['제조사', '모델명', '연도','가격'])
    sample=sample_df['가격']
    inf = min(sample),max(sample),np.median(sample),np.mean(sample),len(sample)
    name = f_r[0][0], f_r[0][1], f_r[0][2]
    df = pd.DataFrame([inf], index=[name], columns=['최소낙찰가','최대낙찰가', '낙찰 중앙값', '낙찰 평균가','낙찰건수'])
    df.index.name='최종모델명'
    res = pd.concat([res, df])
    print(df.to_markdown())


# for f_r in fin_result :
#     if len(f_r) > 0 :
#         for r in f_r : 
#             print('r >>', r)
#         print('ㅡ'*20)

# for f_r in fin_result:
#     sample_df = pd.DataFrame(f_r, columns=['제조사', '모델명', '상세 모델명'])

