import pymysql
import streamlit as st


@st.cache_resource
def get_connection():
    return pymysql.connect(
        host="localhost",
        port=3306,
        user="english_app",
        password="English123456",
        database="english_learning",
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor
    )


def query(sql, params=None):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            result = cursor.fetchall()
        conn.commit()
        return result
    except Exception as e:
        conn.rollback()
        st.error(f"数据库操作失败：{e}")
        return []


def execute(sql, params=None):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            affected = cursor.execute(sql, params)
        conn.commit()
        return affected
    except Exception as e:
        conn.rollback()
        st.error(f"数据库操作失败：{e}")
        return 0