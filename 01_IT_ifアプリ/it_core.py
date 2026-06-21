"""IT（if文）ハンズオン 共通ロジック。

app_ensyu.py（演習用・空欄）と app_seikai.py（正解用・記入済み）が、
INITIAL_SNIPPET だけ差し替えて render_app() を呼ぶ。

設計の要点（仕様設計書 §1.3 / §6）:
- 🟢 編集セル（選択肢リストと分岐）だけを参加者に触らせる。
- 🔒 ボタン描画・実行制御は固定領域。
- 編集コードは「限定した名前空間」で exec し、例外は画面に表示（落とさない）。
"""

import streamlit as st

# --- 🔒 安全な実行のための最小ビルトイン（仕様設計書 §6）-----------------
# import / open など I/O 系は渡さない。if 文の体験に必要なものだけ。
SAFE_BUILTINS = {
    "True": True, "False": False, "None": None,
    "len": len, "range": range, "str": str, "int": int, "float": float,
    "bool": bool, "list": list, "dict": dict, "tuple": tuple,
    "min": min, "max": max, "sum": sum, "sorted": sorted, "abs": abs,
    "round": round, "enumerate": enumerate, "zip": zip, "print": print,
}


def run_user_code(code: str):
    """編集セルのコードを限定名前空間で実行する。

    成功時は None、失敗時は例外オブジェクトを返す。
    code 内の st.* 呼び出しがそのまま画面描画になる。
    """
    safe_globals = {"__builtins__": SAFE_BUILTINS, "st": st}
    try:
        exec(code, safe_globals, {})
        return None
    except Exception as e:  # noqa: BLE001  事故防止のため全例外を画面表示
        return e


def render_app(initial_snippet: str, mode_label: str):
    """IT ハンズオン画面を描画する。

    initial_snippet: 編集セルの初期コード（演習用=空欄 / 正解用=記入済み）
    mode_label:      画面に出すモード表示（"演習用" / "正解用"）
    """
    st.set_page_config(page_title="IT ハンズオン｜ボタンとif文", page_icon="🔘")
    st.title("🔘 ボタンとif文で「押す→動く」を作る")
    st.caption(f"商談フェーズを選ぶ → if で分かれる → 案内が変わる（モード：{mode_label}）")

    # --- 🔒 やること一覧表（仕様設計書 §3.2）-----------------------------
    st.markdown(
        """
| | ステップ | あなたの操作 |
|---|---|---|
| 🔒 | アプリの説明・完成イメージを見る | 見るだけ |
| 🟢 | 選択肢に「成約」を1つ足す | ✍️ 編集セルに追記 → 実行 |
| 🟢 | 「成約」の分岐（elif）を足す | ✍️ 編集セルに追記 → 実行 |

> **🔒＝触らないゾーン／🟢＝あなたが触るゾーン**。編集できるのは下の緑のセルだけです。
"""
    )

    st.divider()

    # --- 🟢 編集セル ------------------------------------------------------
    st.subheader("🟢 ここを編集します")
    if "code_area" not in st.session_state:
        st.session_state.code_area = initial_snippet

    st.text_area(
        "コード（選択肢と分岐を足してみよう）",
        key="code_area",
        height=320,
    )

    def do_run():
        st.session_state.executed = True

    def do_reset():
        st.session_state.code_area = initial_snippet
        st.session_state.executed = False

    col1, col2 = st.columns([1, 1])
    col1.button("▶ 実行", type="primary", on_click=do_run, width="stretch")
    col2.button("↺ リセット", on_click=do_reset, width="stretch")

    st.divider()

    # --- 🔒 出力領域（実挙動）--------------------------------------------
    st.subheader("結果")
    if st.session_state.get("executed"):
        err = run_user_code(st.session_state.code_area)
        if err is not None:
            st.error(f"⚠️ エラー: {err}\n\n書いたコードを見直してください。")
    else:
        st.info("「▶ 実行」を押すと、ここに結果が表示されます。")
