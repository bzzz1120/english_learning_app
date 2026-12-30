import streamlit as st
from db import query, execute

st.set_page_config(page_title="英语学习助手", page_icon="📘")

st.title("📘 英语学习助手")

menu = st.sidebar.radio(
    "功能菜单",
    ["单词管理", "学习记录"]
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
                    WHERE word LIKE ? OR meaning LIKE ?
                    ORDER BY id DESC
                    """,
                    (
                        f"%{keyword.strip()}%",
                        f"%{keyword.strip()}%"
                    )
                )

                if result:
                    st.dataframe(
                        result,
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.info("没有找到匹配的单词。")

    # 修改单词
    with tab3:
        st.subheader("修改单词")

        words = query(
            "SELECT id, word, meaning, example FROM words ORDER BY id"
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
                WHERE id = ?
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
                            SET word = ?, meaning = ?, example = ?
                            WHERE id = ?
                            """,
                            (
                                new_word.strip(),
                                new_meaning.strip(),
                                new_example.strip(),
                                selected_id
                            )
                        )
                        st.success("单词修改成功！")
                        st.rerun()
                    except Exception as e:
                        st.error(f"修改失败：{e}")
        else:
            st.info("暂时没有单词可以修改。")

    # 删除单词
    with tab4:
        st.subheader("删除单词")

        words = query(
            "SELECT id, word, meaning FROM words ORDER BY id"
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
                "SELECT word, meaning FROM words WHERE id = ?",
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
                            "DELETE FROM words WHERE id = ?",
                            (selected_id,)
                        )
                        st.success("单词删除成功！")
                        st.rerun()
                    except Exception as e:
                        st.error(f"删除失败：{e}")
        else:
            st.info("暂时没有单词可以删除。")

elif menu == "学习记录":
    st.subheader("学习记录")

    words = query(
        "SELECT id, word, meaning FROM words ORDER BY id"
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
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        selected_word_id,
                        study_date.strftime("%Y-%m-%d"),
                        mastery_level,
                        note.strip()
                    )
                )
                st.success("学习记录添加成功！")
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
            WHERE r.word_id = ?
            ORDER BY r.study_date DESC, r.id DESC
            """,
            (selected_word_id,)
        )

        if records:
            st.dataframe(
                records,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("还没有学习记录。")
    else:
        st.info("请先在“单词管理”中添加单词。")
