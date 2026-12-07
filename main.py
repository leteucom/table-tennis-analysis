import numpy as np
import  pandas as pd
from scipy.optimize import brentq

#この時は35と入力した
p = float(input("相手に対する自分の想定勝率を入力してください（％）")) / 100

# RGBの色の値を計算する関数
def value(x, upper, lower):
  a = 200 / (upper - lower) ** 2
  value = -a * (upper - x) ** 2 + 200
  return int(value)

# 勝利確率に応じてセルの色を決定する関数
def color_probability1(x):
    if pd.isna(x):
        return ''
    elif x <= 0.2:
        #赤から黄色
        B = 200
        G = value(x, 0.2, 0)
        R = 0
    elif x <= 0.5:
        #黄色から緑
        B = value(x, 0.2, 0.5)

        G = 200
        R = 0
    elif x <= 0.8:
        #緑から青緑
        B = 0
        G = 200
        R = value(x, 0.8, 0.5)
    else:
        #青緑から青
        B = 0
        G = value(x, 0.8, 1)
        R = 200

    # RGBの値を使って背景色を指定
    return f'background-color: rgb({R}, {G}, {B})'


def color_probability2(x):
    if pd.isna(x):
        return ''
    elif x <= 0.02:
        #赤から黄色
        B = 200
        G = value(x, 0.02, 0)
        R = 0
    elif x <= 0.06:
        #黄色から緑
        B = value(x, 0.02, 0.06)
        G = 200
        R = 0
    elif x <= 0.14:
        #緑から青緑
        B = 0
        G = 200
        R = value(x, 0.14, 0.06)
    else:
        #青緑から青
        B = 0
        G = value(x, 0.14, 0.5)
        R = 200

    # RGBの値を使って背景色を指定
    return f'background-color: rgb({R}, {G}, {B})'



df = pd.DataFrame(np.zeros((4, 4)))
df.iloc[:, 3] = 1
df.iloc[3, 3] = np.nan

def f(x):
  temp = df.copy()
  temp.iloc[2, 2] = x
  for i in range(2):
    temp.iloc[2, 1-i] = temp.iloc[2, 2-i] * x
    temp.iloc[1-i, 2] = x + temp.iloc[2-i, 2] * (1-x)
  for i in range(2):
    for j in range(2):
      temp.iloc[1-i, 1-j] = temp.iloc[2-i, 1-j] * (1-x) + temp.iloc[1-i, 2-j] * x
  return temp.iloc[0, 0]
x = brentq(lambda x: f(x) - p, 0, 1)
print('一セットを取る確率' + str(x))


# 最終得点の勝利確率は50%
df.iloc[2, 2] = x

# 最終行・最終列を計算
for i in range(2):
  df.iloc[2, 1-i] = df.iloc[2, 2-i] * x
  df.iloc[1-i, 2] = x + df.iloc[2-i, 2] * (1-x)

# その他の得点状況を計算
for i in range(2):
  for j in range(2):
    df.iloc[1-i, 1-j] = df.iloc[2-i, 1-j] * (1-x) + df.iloc[1-i, 2-j] * x

# 表示設定
df.columns.name = '相手のセット数＼自分のセット数'

# DataFrameを装飾して表示
display(
    df.style.set_caption('卓球のセット取得状況に応じた勝利確率')
    .map(color_probability1)
    .format('{:.1%}', na_rep='-')
    .set_table_styles([{'selector': 'caption','props': [('font-size', '40px')]}]))



def percent(a,b):
    # 11x11のDataFrameを作成
    df_set = pd.DataFrame(np.zeros((11, 11)))

    def f(y):
      temp = df_set.copy()
      temp.iloc[10, 10] = y * df.iloc[a, b+1] + (1-y) * df.iloc[a+1, b]
      for i in range(10):
        temp.iloc[10, 9-i] = df.iloc[a+1, b] * (1-y) + temp.iloc[10, 10-i] * y
        temp.iloc[9-i, 10] = df.iloc[a, b+1] * y + temp.iloc[10-i, 10] * (1-y)
      for i in range(10):
        for j in range(10):
          temp.iloc[9-i, 9-j] = temp.iloc[10-i, 9-j] * (1-y) + temp.iloc[9-i, 10-j] * y
      return temp.iloc[0, 0]
    y = brentq(lambda y: f(y) - df.iloc[a, b], 0, 1)

    # グローバルな df（セット数ベース of 勝率）から該当する勝率を取得して初期値とする
    df_set.iloc[10, 10] = y * df.iloc[a, b+1] + (1-y) * df.iloc[a+1, b]

    # 最終行・最終列を計算
    for i in range(10):
      df_set.iloc[10, 9-i] = df.iloc[a+1, b] * (1-y) + df_set.iloc[10, 10-i] * y
      df_set.iloc[9-i, 10] = df.iloc[a, b+1] * y + df_set.iloc[10-i, 10] * (1-y)

    # その他の得点状況を計算
    for i in range(10):
      for j in range(10):
        df_set.iloc[9-i, 9-j] = df_set.iloc[10-i, 9-j] * (1-y) + df_set.iloc[9-i, 10-j] * y

    df_set.columns.name = '相手の点数＼自分の点数'

    return df_set


def win_percentage(a, b):
    df_set = percent(a, b)
    display(
        df_set.style.set_caption(f'(相手-自分)のセットが({a}-{b})の時の得点状況に応じた勝利確率')
        .map(color_probability1)
        .format('{:.3%}', na_rep='-')
        .set_table_styles([{'selector': 'caption','props': [('font-size', '40px')]}]))


for a, b in [
    (2, 0), (2, 1), (1, 0),
    (0, 0), (1, 1), (2, 2),
    (0, 1), (1, 2), (0, 2)
]:
    display(win_percentage(a, b))


def importance(a,b):
    df_set = percent(a, b)
    p = df_set.iloc[9, 10].copy()
    q = df_set.iloc[10, 9].copy()

    for i in range(10):
      for j in range(10):
        df_set.iloc[i, j] = df_set.iloc[i, j+1] - df_set.iloc[i+1, j]

    for i in range(10):
      df_set.iloc[i, 10] = df.iloc[a, b+1] - df_set.iloc[i+1, 10]
      df_set.iloc[10, i] = df_set.iloc[10, i+1] - df.iloc[a+1, b]

    df_set.iloc[10, 10] = p - q

    return df_set


for a, b in [
    (2, 0), (2, 1), (1, 0),
    (0, 0), (1, 1), (2, 2),
    (0, 1), (1, 2), (0, 2)
]:
    display(
        importance(a, b).style.set_caption(f'(相手-自分)のセットが({a}-{b})の時の重要度')
        .map(color_probability2)
        .format('{:.3%}', na_rep='-')
        .set_table_styles([{'selector': 'caption','props': [('font-size', '40px')]}]))




ranking = []

    # 全9種類のセット状況を計算
for a, b in [(2, 0), (2, 1), (1, 0), (0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (0, 2)]:
    df_set = percent(a, b).copy
    df_importance = importance(a, b).copy()


    # ランキング用データに追加
    for i in range(11):
        for j in range(11):
            ranking.append({
                "相手セット": a,
                "自分セット": b,
                "相手得点": i,
                "自分得点": j,
                "重要度": df_importance.iloc[i, j],
                "重要度（絶対値）": abs(df_importance.iloc[i, j])
            })

result = pd.DataFrame(ranking)

# 重要度の絶対値でランキング
result = result.sort_values("重要度（絶対値）", ascending=False).head(20)
result.insert(0, "順位", range(1, len(result)+1))

display(
    result.style.format({"重要度": "{:+.3%}", "重要度（絶対値）": "{:.3%}"})
    .set_caption("試合全体の重要度ランキング"))




def current_win_probability():
    # 現在の試合状況を入力
    opponent_sets = int(input("相手のセット数："))
    my_sets = int(input("自分のセット数："))

    opponent_points = int(input("相手の得点："))
    my_points = int(input("自分の得点："))

    # 入力値の確認
    if not (0 <= opponent_sets <= 2 and 0 <= my_sets <= 2):
        raise ValueError("セット数は0～2で入力してください")

    if not ((0 <= opponent_points <= 10 and 0 <= my_points <= 10) or (11 <= opponent_points and 11 <= my_points and abs(opponent_points - my_points) <= 1)):
        raise ValueError("この点数はありません")

    # 該当するセット状況の勝利確率表を取得
    df_set = percent(opponent_sets, my_sets)

    # 現在の得点に対応する勝利確率
    if opponent_points <= 10 and my_points <= 10:
        probability = df_set.iloc[opponent_points, my_points]

    elif opponent_points == my_points:
        probability = df_set.iloc[10, 10]

    elif opponent_points - my_points == 1:
        probability = df_set.iloc[10, 9]

    else:
        probability = df_set.iloc[9, 10]

    importance_value = importance(a, b).iloc[opponent_points, my_points]

    print(f"現在の勝利確率：{probability:.2%}")
    print(f"次のポイントの重要度：{importance_value:.3%}")

print(current_win_probability())
