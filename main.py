from flask import Flask, request, render_template
import random # ランダムデータ作成のためのライブラリ
from datetime import datetime # 日付を扱うためのライブラリ

app = Flask(__name__)

# 1. プロジェクトのトップ（じゃんけんアプリや、課題のアプリへのリンクを配置するだけ）
@app.route('/')
def index():
    return render_template('index.html')

# 2. じゃんけんアプリの入力フォーム
@app.route('/janken')
def janken():
    # じゃんけんの入力画面のテンプレートを呼び出し
    return render_template('janken_form.html')

# 3. じゃんけんデータ送信先とじゃんけん結果表示画面
@app.route('/janken/play', methods=["POST"])
def janken_play():
    name = request.form.get("name")
    if not name:
        name = "名無しさん"
    hand = request.form.get("hand", None)
    # チェックが入っているときだけ "on" が入る（外れているときは None）
    is_settai = request.form.get("is_settai")

    if is_settai:
        # 接待モード：後出しでもグーを出したことにして、CPUは必ず負ける手を出す
        if not hand:
            hand = "rock"
        lose_hand = {"rock": "scissor", "scissor": "paper", "paper": "rock"}
        cpu = lose_hand[hand]
    else:
        # リストの中からランダムに選ぶ
        cpu = random.choice(["rock", "scissor", "paper"])

    # プレイヤーが勝ったかどうか（勝ったときだけ True にする）
    is_win = False

    # じゃんけん処理
    if hand == cpu:
        result_message = "あいこ"
    else:
        if hand == "rock":
            if cpu == "scissor":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "scissor":
            if cpu == "paper":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "paper":
            if cpu == "rock":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        else:
            result_message = "後出しはダメです。"
    return render_template('janken_play.html',
                           result_message=result_message,
                           name=name,
                           hand=hand,
                           cpu=cpu,
                           is_win=is_win)

# 占い結果（1〜5）ごとのメッセージ
URANAI_MESSAGES = {
    5: "最高の一日！やりたかったことに挑戦してみよう。",
    4: "いい流れが来ています。人に声をかけると吉。",
    3: "いつも通りが一番。自分のペースで進もう。",
    2: "少しつまずきやすい日。確認を一回多めに。",
    1: "今日はのんびり休むのが正解。早めに寝よう。",
}


def calc_uranai(name, birthday_str):
    """名前と生年月日（yyyy-MM-dd）から占い結果（1〜5）を求める。
    入力不備があるときは None を返す。"""
    if not name or not birthday_str:
        return None
    try:
        birth_date = datetime.strptime(birthday_str, "%Y-%m-%d")
    except ValueError:
        return None

    today_int = int(datetime.now().strftime("%Y%m%d"))  # 現在日付を yyyyMMdd に
    birth_int = int(birth_date.strftime("%Y%m%d"))      # 生年月日を yyyyMMdd に
    diff = abs(today_int - birth_int)                    # 減算結果の絶対値
    index = (diff * len(name)) % 5                       # 名前の文字数を掛けて5で割った余り
    results_table = [5, 1, 3, 2, 4]
    return results_table[index]


# 4. 占いアプリの入力フォーム
@app.route('/uranai')
def uranai():
    return render_template('uranai_form.html')

# 5. 占いデータ送信先と占い結果表示画面
@app.route('/uranai/play', methods=["POST"])
def uranai_play():
    # 前後の空白を取り除いてから未入力チェックをする
    name = request.form.get("name", "").strip()
    birthday = request.form.get("birthday", "").strip()

    rank = calc_uranai(name, birthday)
    if rank is None:
        # 入力不備のときは結果を1にする
        rank = 1
        message = "入力不備で占えませんでした"
        is_error = True
    else:
        message = URANAI_MESSAGES[rank]
        is_error = False

    return render_template('uranai_play.html',
                           name=name,
                           birthday=birthday,
                           rank=rank,
                           message=message,
                           is_error=is_error)

if __name__ == '__main__':
    # portは適宜書き換えてください
    app.run(host="0.0.0.0", port=8888, debug=True)
