import pandas as pd
import pymysql
import numpy as np
from sklearn.preprocessing import LabelEncoder

con = pymysql.connect(
    user='daa_car_market',
    passwd='autoplusdaa!@',
    host='139.150.73.218',
    db='CAR_MARKET_DB',
    charset='utf8'
)

qurey='''SELECT
            PRD_SEQ
            ,MODEL AS '모델'
            ,MODEL_DETAIL  AS '모델상세'
            ,GRADE AS '등급'
            ,CAST(YEARS AS INT) AS '년식'
            ,KM AS '주행거리'
            ,COLOR_API  AS '색상'
            ,MISSION AS  '미션'
            ,EVAL_TEXT AS '점검내역'
            ,CAST(IFNULL(BIDDING_PRICE,START_PRICE ) AS INT) AS '판매가격'
            ,'0' AS '교환건수'
            ,'0' AS '판금건수'
            ,TF_COLOR
            ,TF_MISSION
            ,TF_MODEL
            ,TF_MODEL_DETAIL
            ,TF_GRADE
        FROM TBL_CAR_AUCTION_LIST 
        WHERE ACA_ROUND_DATE >='2023-03-01'
        AND COLOR IS NOT NULL
        AND COLOR_API <> ''
        AND BIDDING_STATUS IN ('낙찰','상담체결')
        AND MODEL = '그랜저'
        AND MODEL_DETAIL = '그랜저IG'
'''
cursor = con.cursor(pymysql.cursors.DictCursor)
cursor.execute(qurey)
result = cursor.fetchall()
df = pd.DataFrame(result)
#df = df.astype({'년식':'int64'})
#df = df.astype({'판매가격':'int64'})


for index, rows in df.iterrows():
    df.loc[index,'교환건수'] = str(rows['점검내역']).count('교환')
    df.loc[index,'판금건수'] = str(rows['점검내역']).count('판금')


df = df.astype({'교환건수':'int64'})
df = df.astype({'판금건수':'int64'})


# 데이터 전처리
label_encoder = LabelEncoder()
df['TF_COLOR'] = label_encoder.fit_transform(df['색상'])
df['TF_MISSION'] = label_encoder.fit_transform(df['미션'])
df['TF_MODEL'] = label_encoder.fit_transform(df['모델'])
df['TF_MODEL_DETAIL'] = label_encoder.fit_transform(df['모델상세'])
df['TF_GRADE'] = label_encoder.fit_transform(df['등급'])


print(df)


for index, row in df.iterrows():
    color = row['TF_COLOR']
    mission= row['TF_MISSION']
    model= row['TF_MODEL']
    dmodel= row['TF_MODEL_DETAIL']
    grade = row['TF_GRADE']
    prd_seq = row['PRD_SEQ']
    
    query = f'''
        UPDATE TBL_CAR_AUCTION_LIST
        SET TF_COLOR = {color}
            ,TF_MISSION={mission}
            ,TF_MODEL={model}
            ,TF_MODEL_DETAIL={dmodel}
            ,TF_GRADE={grade}
        WHERE PRD_SEQ = '{prd_seq}'
    '''
    
    cursor.execute(query)
    con.commit()

