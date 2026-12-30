import csv
import io
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from db import query, execute

# 兼容不同版本的 Streamlit
try:
    rerun = st.rerun
except AttributeError:
    rerun = st.experimental_rerun

st.set_page_config(
    page_title="英语学习助手",
    page_icon="📘",
    layout="wide"
)

st.title("📘 英语学习助手")

menu = st.sidebar.radio(
    "功能菜单",
    ["单词管理", "学习记录", "统计分析", "数据导出"]
)


def export_csv(data, filename):
    """将字典列表导出为 CSV。"""
    if not data:
        st.warning("暂无可导出的数据。")
        return

    df = pd.DataFrame(data)
    buffer = io.StringIO()
    df.to_csv(buffer, index=False, encoding="utf-8-sig")

    st.download_button(
        label="下载 CSV 文件",
        data=buffer.getvalue(),
        file_name=filename,
        mime="text/csv"
    )


if menu == "单词管理":
    tab1, tab2, tab3, tab4 = st.tabs(
        ["添加单词", "查询单词", "修改单词", "删除单词"]
    )

    # 添加单词
    with tab1:
        st.subheader("添加单词")

        word = st.text_input("单词", key="add_word_text")
        meaning = st.text_area("中文释义", key="add_word_meaning")
        example = st.text_area("例句", key="add_word_example")

        if st.button("添加", key="add_word_button"):
            if word.strip() == "":
                st.warning("请输入单词！")
            elif meaning.strip() == "":
                st.warning("请输入中文释义！")
            else:
                try:
                    execute(
                        """
                        INSERT INTO words (word, meaning, example)
                        VALUES (%s, %s, %s)
                        """,
                        (
                            word.strip(),
                            meaning.strip(),
                            example.strip()
                        )
                    )
                    st.success("单词添加成功！")
                    rerun()
                except Exception as e:
                    st.error(f"添加失败：{e}")

    # 查询单词
    with tab2:
        st.subheader("查询单词")

        keyword = st.text_input(
            "输入要查询的单词或释义",
            key="search_word_keyword"
        )

        if st.button("查询", key="search_word_button"):
            if keyword.strip() == "":
                st.warning("请输入查询内容！")
            else:
                result = query(
                    """
                    SELECT id, word, meaning, example, created_at
                    FROM words
                    WHERE word LIKE %s OR meaning LIKE %s
                    ORDER BY id DESC
                    """,
                    (
                        f"%{keyword.strip()}%",
                        f"%{keyword.strip()}%"
                    )
                )

                if result:
                    st.dataframe(
                        pd.DataFrame(result),
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.info("没有找到匹配的单词。")

    # 修改单词
    with tab3:
        st.subheader("修改单词")

        words = query(
            """
            SELECT id, word, meaning, example
            FROM words
            ORDER BY id
            """
        )

        if words:
            options = {
                f"{w['id']} - {w['word']}": w["id"]
                for w in words
            }

            selected_label = st.selectbox(
                "选择要修改的单词",
                list(options.keys()),
                key="edit_word_select"
            )

            selected_id = options[selected_label]

            current = query(
                """
                SELECT word, meaning, example
                FROM words
                WHERE id = %s
                """,
                (selected_id,)
            )[0]

            new_word = st.text_input(
                "单词",
                value=current["word"],
                key="edit_word_text"
            )

            new_meaning = st.text_area(
                "中文释义",
                value=current["meaning"],
                key="edit_word_meaning"
            )

            new_example = st.text_area(
                "例句",
                value=current["example"] or "",
                key="edit_word_example"
            )

            if st.button("保存修改", key="edit_word_button"):
                if new_word.strip() == "" or new_meaning.strip() == "":
                    st.warning("单词和中文释义不能为空！")
                else:
                    try:
                        execute(
                            """
                            UPDATE words
                            SET word = %s, meaning = %s, example = %s
                            WHERE id = %s
                            """,
                            (
                                new_word.strip(),
                                new_meaning.strip(),
                                new_example.strip(),
                                selected_id
                            )
                        )
                        st.success("单词修改成功！")
                        rerun()
                    except Exception as e:
                        st.error(f"修改失败：{e}")
        else:
            st.info("暂时没有单词可以修改。")

    # 删除单词
    with tab4:
        st.subheader("删除单词")

        words = query(
            """
            SELECT id, word, meaning
            FROM words
            ORDER BY id
            """
        )

        if words:
            options = {
                f"{w['id']} - {w['word']}": w["id"]
                for w in words
            }

            selected_label = st.selectbox(
                "选择要删除的单词",
                list(options.keys()),
                key="delete_word_select"
            )

            selected_id = options[selected_label]

            current = query(
                """
                SELECT word, meaning
                FROM words
                WHERE id = %s
                """,
                (selected_id,)
            )[0]

            st.write(f"即将删除：**{current['word']}**")
            st.write(f"释义：{current['meaning']}")

            confirm = st.checkbox(
                "我确认要删除这个单词及其学习记录",
                key="delete_confirm"
            )

            if st.button("确认删除", key="delete_word_button"):
                if not confirm:
                    st.warning("请先勾选确认删除。")
                else:
                    try:
                        execute(
                            "DELETE FROM words WHERE id = %s",
                            (selected_id,)
                        )
                        st.success("单词删除成功！")
                        rerun()
                    except Exception as e:
                        st.error(f"删除失败：{e}")
        else:
            st.info("暂时没有单词可以删除。")


elif menu == "学习记录":
    st.subheader("学习记录")

    words = query(
        """
        SELECT id, word, meaning
        FROM words
        ORDER BY id
        """
    )

    if words:
        options = {
            f"{w['id']} - {w['word']}": w["id"]
            for w in words
        }

        selected_label = st.selectbox(
            "选择单词",
            list(options.keys()),
            key="record_word_select"
        )

        selected_word_id = options[selected_label]

        study_date = st.date_input(
            "学习日期",
            key="study_date"
        )

        mastery_level = st.slider(
            "掌握程度（1～5）",
            min_value=1,
            max_value=5,
            value=3,
            key="mastery_level"
        )

        note = st.text_area(
            "学习备注",
            key="study_note"
        )

        if st.button("添加学习记录", key="add_record_button"):
            try:
                execute(
                    """
                    INSERT INTO study_records
                        (word_id, study_date, mastery_level, note)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        selected_word_id,
                        study_date.strftime("%Y-%m-%d"),
                        mastery_level,
                        note.strip()
                    )
                )
                st.success("学习记录添加成功！")
                rerun()
            except Exception as e:
                st.error(f"添加失败：{e}")

        st.divider()
        st.write("### 该单词的学习记录")

        records = query(
            """
            SELECT
                r.id,
                w.word,
                r.study_date,
                r.mastery_level,
                r.note,
                r.created_at
            FROM study_records r
            JOIN words w ON r.word_id = w.id
            WHERE r.word_id = %s
            ORDER BY r.study_date DESC, r.id DESC
            """,
            (selected_word_id,)
        )

        if records:
            st.dataframe(
                pd.DataFrame(records),
                use_container_width=True,
                hide_index=True
            )

            st.divider()
            st.write("### 修改或删除学习记录")

            record_options = {
                f"{r['id']} | {r['study_date']} | 掌握程度 {r['mastery_level']}": r["id"]
                for r in records
            }

            selected_record_label = st.selectbox(
                "选择要操作的学习记录",
                list(record_options.keys()),
                key="record_select"
            )

            selected_record_id = record_options[selected_record_label]

            current_record = query(
                """
                SELECT
                    word_id,
                    study_date,
                    mastery_level,
                    note
                FROM study_records
                WHERE id = %s
                """,
                (selected_record_id,)
            )[0]

            edit_date = st.date_input(
                "修改学习日期",
                value=pd.to_datetime(current_record["study_date"]).date(),
                key="edit_record_date"
            )

            edit_mastery = st.slider(
                "修改掌握程度（1～5）",
                min_value=1,
                max_value=5,
                value=int(current_record["mastery_level"]),
                key="edit_record_mastery"
            )

            edit_note = st.text_area(
                "修改学习备注",
                value=current_record["note"] or "",
                key="edit_record_note"
            )

            col1, col2 = st.columns(2)

            with col1:
                if st.button("保存修改", key="edit_record_button"):
                    try:
                        execute(
                            """
                            UPDATE study_records
                            SET study_date = %s,
                                mastery_level = %s,
                                note = %s
                            WHERE id = %s
                            """,
                            (
                                edit_date.strftime("%Y-%m-%d"),
                                edit_mastery,
                                edit_note.strip(),
                                selected_record_id
                            )
                        )
                        st.success("学习记录修改成功！")
                        rerun()
                    except Exception as e:
                        st.error(f"修改失败：{e}")

            with col2:
                confirm_delete = st.checkbox(
                    "确认删除这条学习记录",
                    key="delete_record_confirm"
                )

                if st.button("删除记录", key="delete_record_button"):
                    if not confirm_delete:
                        st.warning("请先勾选确认删除。")
                    else:
                        try:
                            execute(
                                "DELETE FROM study_records WHERE id = %s",
                                (selected_record_id,)
                            )
                            st.success("学习记录删除成功！")
                            rerun()
                        except Exception as e:
                            st.error(f"删除失败：{e}")
        else:
            st.info("还没有学习记录。")
    else:
        st.info("请先在“单词管理”中添加单词。")


elif menu == "统计分析":
    st.subheader("学习统计分析")

    word_count = query("SELECT COUNT(*) AS count FROM words")
    record_count = query("SELECT COUNT(*) AS count FROM study_records")

    col1, col2 = st.columns(2)
    col1.metric("单词总数", word_count[0]["count"] if word_count else 0)
    col2.metric("学习记录总数", record_count[0]["count"] if record_count else 0)

    # 掌握程度分布
    mastery_data = query(
        """
        SELECT mastery_level, COUNT(*) AS count
        FROM study_records
        GROUP BY mastery_level
        ORDER BY mastery_level
        """
    )

    if mastery_data:
        st.write("### 掌握程度分布")

        mastery_df = pd.DataFrame(mastery_data)
        mastery_df.columns = ["掌握程度", "记录数量"]

        fig1 = px.bar(
            mastery_df,
            x="掌握程度",
            y="记录数量",
            text="记录数量",
            title="学习记录掌握程度分布"
        )
        st.plotly_chart(fig1, use_container_width=True)
    else:
        st.info("暂无学习记录，无法生成掌握程度图表。")

    # 每日学习次数
    daily_data = query(
        """
        SELECT study_date, COUNT(*) AS count
        FROM study_records
        GROUP BY study_date
        ORDER BY study_date
        """
    )

    if daily_data:
        st.write("### 每日学习次数")

        daily_df = pd.DataFrame(daily_data)
        daily_df.columns = ["学习日期", "学习次数"]

        fig2 = px.line(
            daily_df,
            x="学习日期",
            y="学习次数",
            markers=True,
            title="每日学习记录数量变化"
        )
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("暂无学习记录，无法生成每日学习趋势图。")

    # 单词学习次数排行
    ranking_data = query(
        """
        SELECT
            w.word,
            COUNT(r.id) AS record_count,
            AVG(r.mastery_level) AS avg_mastery
        FROM words w
        LEFT JOIN study_records r ON w.id = r.word_id
        GROUP BY w.id, w.word
        ORDER BY record_count DESC, avg_mastery DESC
        LIMIT 10
        """
    )

    if ranking_data:
        st.write("### 单词学习次数排行")

        ranking_df = pd.DataFrame(ranking_data)
        ranking_df.columns = ["单词", "学习次数", "平均掌握程度"]
        ranking_df["平均掌握程度"] = ranking_df["平均掌握程度"].round(2)

        st.dataframe(
            ranking_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("暂无单词数据。")


elif menu == "数据导出":
    st.subheader("数据导出")

    export_type = st.radio(
        "选择要导出的数据",
        ["单词表", "学习记录"],
        horizontal=True
    )

    if export_type == "单词表":
        words = query(
            """
            SELECT id, word, meaning, example, created_at
            FROM words
            ORDER BY id
            """
        )

        if words:
            st.dataframe(
                pd.DataFrame(words),
                use_container_width=True,
                hide_index=True
            )
            export_csv(words, "words.csv")
        else:
            st.info("暂无单词数据。")

    else:
        records = query(
            """
            SELECT
                r.id,
                w.word,
                r.study_date,
                r.mastery_level,
                r.note,
                r.created_at
            FROM study_records r
            JOIN words w ON r.word_id = w.id
            ORDER BY r.study_date DESC, r.id DESC
            """
        )

        if records:
            st.dataframe(
                pd.DataFrame(records),
                use_container_width=True,
                hide_index=True
            )
            export_csv(records, "study_records.csv")
        else:
            st.info("暂无学习记录。")
