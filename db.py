import re
import pymysql
import streamlit as st
from pymysql.cursors import DictCursor


def get_connection():
    """创建 TiDB/MySQL 数据库连接。"""
    return pymysql.connect(
        host=st.secrets["DB_HOST"],
        port=int(st.secrets.get("DB_PORT", 4000)),
        user=st.secrets["DB_USER"],
        password=st.secrets["DB_PASSWORD"],
        database=st.secrets["DB_NAME"],
        charset="utf8mb4",
        cursorclass=DictCursor,
        ssl={
            "ca": st.secrets.get("DB_CA_CERT_PATH", None)
        } if st.secrets.get("DB_CA_CERT_PATH") else None,
        connect_timeout=10,
        read_timeout=30,
        write_timeout=30,
    )


def convert_placeholders(sql):
    """将 SQLite 的 ? 占位符转换为 MySQL 的 %s。"""
    return re.sub(r"\?", "%s", sql)


def query(sql, params=None):
    """执行查询并返回字典列表。"""
    sql = convert_placeholders(sql)
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params or ())
            return cursor.fetchall()
    finally:
        conn.close()


def execute(sql, params=None):
    """执行新增、修改或删除语句。"""
    sql = convert_placeholders(sql)
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            affected_rows = cursor.execute(sql, params or ())
            conn.commit()
            return affected_rows
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
