# 승히가 부탁한 실행시주행거리 뒤에 있는 숫자만 가져오는 코드
import pandas as pd

df = pd.read_excel('C:/Users/23102410/Desktop/혜리니짱.xlsx')

print(df)
print(df['특이사항'])
df['특이사항'] = df['특이사항'].str.replace(",", "")
df['특이사항'] = df['특이사항'].str.replace(":", "")
df['특이사항'] = df['특이사항'].str.replace(".", "")
print(df['특이사항'])

# Handle missing values in the '특이사항' column
df['특이사항'].fillna(' ', inplace=True)

# Extract only the numeric values following '실행시주행거리' and handle cases where there's no match
df['주행거리'] = df['특이사항'].str.extract('실행시주행거리\s*(\d*)')[0]

# Replace NaN with an empty string
df['주행거리'].fillna('', inplace=True)

# Print the extracted '주행거리' values
print(df['주행거리'].head(10))
print(df)
res=pd.DataFrame()
res = pd.concat([res, df])
res.to_excel('C:/Users/23102410/Desktop/승희에게가는중.xlsx',index=False)
exit()






# 1
# pd.set_option('display.max_columns', None)
df = pd.read_excel('C:/Users/23102410/Desktop/승히2.xlsx')
print(df)

df['특이사항'].fillna(' ', inplace=True)
df['특이사항'] = df['특이사항'].astype(int)
df['특이사항'] = df['특이사항'].astype(str)
print(df['특이사항'])
df = df[~df['특이사항'].str.contains('실행시주행거리')]

# 숫자 추출
df['주행거리'] = df['특이사항'].str.extract('(\d+)').astype(int)

# 결과 출력
print(df['주행거리'])





# 2
df = pd.read_excel('C:/Users/23102410/Desktop/승히2.xlsx')
print(df)

# Handle missing values in the '특이사항' column
df['특이사항'].fillna(' ', inplace=True)

# Convert '특이사항' column to string type
df['특이사항'] = df['특이사항'].astype(str)

# Filter out rows containing '실행시주행거리' in the '특이사항' column
df = df[~df['특이사항'].str.contains('실행시주행거리')]

# Extract numeric values from '특이사항' column and handle potential NaNs
df['주행거리'] = df['특이사항'].str.extract('(\d+)')
df['주행거리'] = df['주행거리'].astype(float)  # Use float to handle potential missing values
df['주행거리'].fillna(0, inplace=True)  # Replace NaNs with 0 or any other placeholder
df['주행거리'] = df['주행거리'].astype(int)

# Print the extracted '주행거리' values
print(df['주행거리'])