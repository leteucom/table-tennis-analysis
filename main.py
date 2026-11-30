
import pandas as pd
import numpy as np

df = pd.DataFrame(np.zeros((11, 11)))
df.iloc[10, 10] = 1/2

for i in range(10):
    df.iloc[10, 9-i] = df.iloc[10, 10-i] / 2
    df.iloc[9-i, 10] = 1 - df.iloc[10, 9-i]

for i in range(10):
    for j in range(10):
        df.iloc[9-i, 9-j] = (
            df.iloc[10-i, 9-j] +
            df.iloc[9-i, 10-j]
        ) / 2

df.columns.name = '相手の点数＼自分の点数'

display(
    df.style
    .set_caption('卓球の得点状況に応じた勝利確率')
    .set_table_styles([
        {'selector': 'caption',
         'props': [('font-size', '40px')]}
    ])
)
