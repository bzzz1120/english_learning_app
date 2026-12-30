import pandas as pd
import streamlit as st
from db import query, execute

st.set_page_config(
    page_title="英语学习助手",
    page_icon="📚",
    layout="wide"
)

st.title("📚 英语学习助手")

menu = st.sidebar.radio(
    "功能菜单",
    ["首页", "单词管理", "学习记录", "统计分析"]
)

# ===================== 首页 =====================
if menu == "首页":
    st.subheader("欢迎使用英语学习助手")
    st.write("在这里可以管理单词、记录学习情况，并查看学习统计。")

    word_count = query("SELECT COUNT(*) AS count FROM words")
    record_count = query("SELECT COUNT(*) AS count FROM study_records")

    col1, col2 = st.columns(2)
    col1.metric("单词总数", word_count[0]["count"])
    col2.metric("学习记录总数", record_count[0]["count"])

# ===================== 单词管理 =====================
elif menu == "单词管理":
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
                else:
                    try:
                        execute(
                            """
                            INSERT INTO words (word, meaning, example)
                            VALUES (?, ?, ?)
                            """,
                            (word.strip(), meaning.strip(), example.strip())
                        )
                        st.success("单词添加成功！")
                    except Exception as e:
                        st.error(f"添加失败：{e}")
    # 查询单词
    with tab2:
        st.subheader("查询单词")
        keyword = st.text_input("输入要查询的单词或释义", key="search_word_keyword")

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
                    (f"%{keyword}%", f"%{keyword}%")
                )

                if result:
                    st.dataframe(result, use_container_width=True)
                else:
                    st.info("没有找到匹配的单词。")

    # 修改单词
    with tab3:
        st.subheader("修改单词")
        words = query("SELECT id, word, meaning, example FROM words ORDER BY id")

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
                "SELECT word, meaning, example FROM words WHERE id = %s",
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
                value=current["example"],
                key="edit_word_example"
            )

            if st.button("保存修改", key="edit_word_button"):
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
                except Exception as e:
                    st.error(f"修改失败：{e}")
        else:
            st.info("暂无单词可修改。")

    # 删除单词
    with tab4:
        st.subheader("删除单词")
        words = query("SELECT id, word FROM words ORDER BY id")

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

            st.warning("删除单词后，该单词对应的学习记录也会一起删除。")

            if st.button("确认删除", key="delete_word_button"):
                try:
                    execute("DELETE FROM words WHERE id = %s", (selected_id,))
                    st.success("单词删除成功！")
                except Exception as e:
                    st.error(f"删除失败：{e}")
        else:
            st.info("暂无单词可删除。")

    st.divider()
    st.subheader("全部单词")

    all_words = query(
        """
        SELECT id, word, meaning, example, created_at
        FROM words
        ORDER BY id DESC
        """
    )

    if all_words:
        st.dataframe(all_words, use_container_width=True)
    else:
        st.info("暂无单词。")

# ===================== 学习记录 =====================
elif menu == "学习记录":
    tab1, tab2, tab3, tab4 = st.tabs(
        ["添加记录", "查询记录", "修改记录", "删除记录"]
    )

    # 添加记录
    with tab1:
        st.subheader("添加学习记录")

        words = query("SELECT id, word FROM words ORDER BY id")

        if words:
            options = {
                f"{w['id']} - {w['word']}": w["id"]
                for w in words
            }

            selected_label = st.selectbox(
                "选择单词",
                list(options.keys()),
                key="add_record_word"
            )
            word_id = options[selected_label]

            study_date = st.date_input(
                "学习日期",
                key="add_record_date"
            )
            mastery_level = st.slider(
                "掌握程度",
                min_value=1,
                max_value=5,
                value=3,
                key="add_record_mastery"
            )
            note = st.text_area(
                "备注",
                key="add_record_note"
            )

            if st.button("添加记录", key="add_record_button"):
                try:
                    execute(
                        """
                        INSERT INTO study_records
                            (word_id, study_date, mastery_level, note)
                        VALUES (%s, %s, %s, %s)
                        """,
                        (
                            word_id,
                            study_date,
                            mastery_level,
                            note.strip()
                        )
                    )
                    st.success("学习记录添加成功！")
                except Exception as e:
                    st.error(f"添加失败：{e}")
        else:
            st.warning("请先在“单词管理”中添加单词。")

    # 查询记录
    with tab2:
        st.subheader("查询学习记录")

        keyword = st.text_input(
            "输入单词或备注关键词",
            key="search_record_keyword"
        )

        if st.button("查询", key="search_record_button"):
            if keyword.strip() == "":
                st.warning("请输入查询内容！")
            else:
                result = query(
                    """
                    SELECT r.id, w.word, r.study_date,
                           r.mastery_level, r.note, r.created_at
                    FROM study_records r
                    JOIN words w ON r.word_id = w.id
                    WHERE w.word LIKE %s OR r.note LIKE %s
                    ORDER BY r.study_date DESC, r.id DESC
                    """,
                    (f"%{keyword}%", f"%{keyword}%")
                )

                if result:
                    st.dataframe(result, use_container_width=True)
                else:
                    st.info("没有找到匹配的学习记录。")

    # 修改记录
    with tab3:
        st.subheader("修改学习记录")

        records = query(
            """
            SELECT r.id, w.word, r.study_date,
                   r.mastery_level, r.note
            FROM study_records r
            JOIN words w ON r.word_id = w.id
            ORDER BY r.id DESC
            """
        )

        if records:
            options = {
                f"{r['id']} - {r['word']}": r["id"]
                for r in records
            }

            selected_label = st.selectbox(
                "选择要修改的记录",
                list(options.keys()),
                key="edit_record_select"
            )
            selected_id = options[selected_label]

            current = query(
                """
                SELECT word_id, study_date, mastery_level, note
                FROM study_records
                WHERE id = %s
                """,
                (selected_id,)
            )[0]

            words = query("SELECT id, word FROM words ORDER BY id")
            word_options = {
                f"{w['id']} - {w['word']}": w["id"]
                for w in words
            }

            current_word_label = None
            for label, wid in word_options.items():
                if wid == current["word_id"]:
                    current_word_label = label
                    break

            selected_word_label = st.selectbox(
                "选择单词",
                list(word_options.keys()),
                index=list(word_options.keys()).index(current_word_label),
                key="edit_record_word"
            )
            word_id = word_options[selected_word_label]

            study_date = st.date_input(
                "学习日期",
                value=current["study_date"],
                key="edit_record_date"
            )
            mastery_level = st.slider(
                "掌握程度",
                min_value=1,
                max_value=5,
                value=current["mastery_level"],
                key="edit_record_mastery"
            )
            note = st.text_area(
                "备注",
                value=current["note"],
                key="edit_record_note"
            )

            if st.button("保存修改", key="edit_record_button"):
                try:
                    execute(
                        """
                        UPDATE study_records
                        SET word_id = %s,
                            study_date = %s,
                            mastery_level = %s,
                            note = %s
                        WHERE id = %s
                        """,
                        (
                            word_id,
                            study_date,
                            mastery_level,
                            note.strip(),
                            selected_id
                        )
                    )
                    st.success("学习记录修改成功！")
                except Exception as e:
                    st.error(f"修改失败：{e}")
        else:
            st.info("暂无学习记录可修改。")

    # 删除记录
    with tab4:
        st.subheader("删除学习记录")

        records = query(
            """
            SELECT r.id, w.word
            FROM study_records r
            JOIN words w ON r.word_id = w.id
            ORDER BY r.id DESC
            """
        )

        if records:
            options = {
                f"{r['id']} - {r['word']}": r["id"]
                for r in records
            }

            selected_label = st.selectbox(
                "选择要删除的记录",
                list(options.keys()),
                key="delete_record_select"
            )
            selected_id = options[selected_label]

            if st.button("确认删除", key="delete_record_button"):
                try:
                    execute(
                        "DELETE FROM study_records WHERE id = %s",
                        (selected_id,)
                    )
                    st.success("学习记录删除成功！")
                except Exception as e:
                    st.error(f"删除失败：{e}")
        else:
            st.info("暂无学习记录可删除。")

    st.divider()
    st.subheader("全部学习记录")

    all_records = query(
        """
        SELECT r.id, w.word, r.study_date,
               r.mastery_level, r.note, r.created_at
        FROM study_records r
        JOIN words w ON r.word_id = w.id
        ORDER BY r.study_date DESC, r.id DESC
        """
    )

    if all_records:
        st.dataframe(all_records, use_container_width=True)
    else:
        st.info("暂无学习记录。")

# ===================== 统计分析 =====================
elif menu == "统计分析":
    st.subheader("统计分析")

    word_count = query("SELECT COUNT(*) AS count FROM words")
    record_count = query("SELECT COUNT(*) AS count FROM study_records")
    avg_result = query(
        "SELECT AVG(mastery_level) AS avg_level FROM study_records"
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("单词总数", word_count[0]["count"])
    col2.metric("学习记录总数", record_count[0]["count"])

    if avg_result[0]["avg_level"] is not None:
        col3.metric(
            "平均掌握程度",
            f"{float(avg_result[0]['avg_level']):.2f}"
        )
    else:
        col3.metric("平均掌握程度", "暂无数据")

    st.divider()

    st.subheader("掌握程度分布")

    mastery_data = query(
        """
        SELECT mastery_level, COUNT(*) AS count
        FROM study_records
        GROUP BY mastery_level
        ORDER BY mastery_level
        """
    )

    if mastery_data:
        mastery_df = pd.DataFrame(mastery_data)
        mastery_df = mastery_df.rename(columns={
            "mastery_level": "掌握程度",
            "count": "记录数量"
        })
        st.bar_chart(mastery_df.set_index("掌握程度"))
    else:
        st.info("暂无学习记录，无法生成掌握程度分布图。")

    st.divider()

    st.subheader("每个单词的学习次数")

    word_stat = query(
        """
        SELECT w.word,
               COUNT(r.id) AS record_count,
               AVG(r.mastery_level) AS avg_mastery
        FROM words w
        LEFT JOIN study_records r ON w.id = r.word_id
        GROUP BY w.id, w.word
        ORDER BY record_count DESC
        """
    )

    if word_stat:
        word_df = pd.DataFrame(word_stat)
        word_df = word_df.rename(columns={
            "word": "单词",
            "record_count": "学习次数",
            "avg_mastery": "平均掌握程度"
        })
        word_df["平均掌握程度"] = word_df["平均掌握程度"].round(2)

        st.dataframe(word_df, use_container_width=True)

        chart_df = word_df[["单词", "学习次数"]].set_index("单词")
        st.bar_chart(chart_df)
    else:
        st.info("暂无单词数据。")
