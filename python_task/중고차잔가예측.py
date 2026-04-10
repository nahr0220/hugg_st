import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
import tensorflow as tf
import pymysql


# 데이터 로드
#data = pd.read_csv('datafile/car_data_20230525.csv' , encoding='CP949')  # 데이터 파일명 및 경로를 적절하게 수정해야 합니다.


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
            ,BIDDING_PRICE
            ,START_PRICE
            ,CAST(IFNULL(BIDDING_PRICE,START_PRICE) AS INT) AS '판매가격'
            ,(CAST(IFNULL(BIDDING_PRICE,START_PRICE) AS INT))/(NEW_PRICE/10000) AS '잔가율'
        FROM TBL_CAR_AUCTION_LIST
        WHERE ACA_ROUND_DATE >='2024-07-01'
        AND COLOR IS NOT NULL
        AND COLOR_API <> ''
        AND BIDDING_STATUS IN ('낙찰','상담체결')
        AND MODEL = '그랜저'
        AND (CAST(IFNULL(BIDDING_PRICE,START_PRICE) AS INT))/(NEW_PRICE/10000)<> 0
        AND MODEL_DETAIL = '그랜저IG'
'''
cursor = con.cursor(pymysql.cursors.DictCursor)
cursor.execute(qurey)
result = cursor.fetchall()
df = pd.DataFrame(result)
#df = df.astype({'년식':'int64'})
#df = df.astype({'판매가격':'int64'})

print(df)


for index, rows in df.iterrows():
    df.loc[index,'교환건수'] = str(rows['점검내역']).count('교환')
    df.loc[index,'판금건수'] = str(rows['점검내역']).count('판금')


df = df.astype({'교환건수':'int64'})
df = df.astype({'판금건수':'int64'})


# 데이터 전처리
label_encoder = LabelEncoder()
df['색상'] = label_encoder.fit_transform(df['색상'])
df['미션'] = label_encoder.fit_transform(df['미션'])
df['모델'] = label_encoder.fit_transform(df['모델'])
df['모델상세'] = label_encoder.fit_transform(df['모델상세'])
df['등급'] = label_encoder.fit_transform(df['등급'])


X = df[['년식', '주행거리', '등급', '미션', '색상']]
y = df['잔가율']
y = y.astype(float)


# 데이터 정규화
scaler = MinMaxScaler()
X = scaler.fit_transform(X)
print(X)
X_df = pd.DataFrame(X, columns=['년식', '주행거리', '등급', '미션', '색상'])
xy=pd.concat([X_df,y],axis=1)
print(xy)
print(xy.corr())
print(y)


# 데이터 분할
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.1, random_state=42)


# 모델 생성
model = tf.keras.models.Sequential([
    #Node 갯수를 숫자로 정의 한다.(결과가 잘 나올때까지 알아서 정하면된다. 그러나 2의 제곱으로 정한다.)
    #마지막 노드는 1개가 나와야함
    tf.keras.layers.Dense(64, activation='relu', input_dim=X_train.shape[1] ),  # node 64개  / activation: 활성 함수 꼭 필요함, sigmoid, tanh, relu ...
    tf.keras.layers.Dense(128, activation='relu'), # Node 128개    
    tf.keras.layers.Dense(256, activation='relu'),
    tf.keras.layers.Dense(128, activation='relu'),
    tf.keras.layers.Dense(64, activation='relu'),
    tf.keras.layers.Dense(1, activation='relu'),   # 마지막은 1개의 값이 나와야 해서 1로 한다.  ( sigmoid 는 0과 1만 나온다.)
])


# 모델 컴파일
#binary_crossentropy 분류
#model.compile(loss='binary_crossentropy', optimizer='adam', metrics=['accuracy'])
model.compile(loss='mean_squared_error', optimizer='adam', metrics=['accuracy'])


# 모델 학습
model.fit(X_train, y_train, epochs=1000, batch_size=32, verbose=1)


# 모델 평가
loss = model.evaluate(X_test, y_test, verbose=0)
print('평균 제곱 오차(Mean Squared Error):', loss)
print(model.summary())


# 새로운 데이터로 예측
new_data = np.array([[2018, 37166, 1, 0, 1]])  # 예측할 데이터를 적절하게 수정해야 합니다.
# 그랜저IG 2.4GDi 1 A/T 0 검정 1 

# new_data[:, 2] = label_encoder.fit_transform(new_data[:, 2])
# new_data[:, 3] = label_encoder.fit_transform(new_data[:, 3])
new_data = scaler.fit_transform(new_data)
prediction = model.predict(new_data)


print('중고차 가격 잔가 예측:', prediction)


# device_name = tf.test.gpu_device_name()


# print("###"+device_name)


# if device_name != '/device:GPU:0':
#     raise SystemError('GPU device not found')
# print('Found GPU at: {}'.format(device_name))
