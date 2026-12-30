import socket
import tempfile
import pymysql
import streamlit as st


def get_connection():
    """创建 TiDB/MySQL 数据库连接。"""
    host = st.secrets["DB_HOST"]
    port = int(st.secrets.get("DB_PORT", 4000))
    user = st.secrets["DB_USER"]
    password = st.secrets["DB_PASSWORD"]
    database = st.secrets["DB_NAME"]

    # 临时用于确认 Streamlit 容器能否解析 TiDB 域名
    try:
        ip = socket.gethostbyname(host)
        st.write(f"DNS 解析成功：{host} -> {ip}")
    except Exception as e:
        st.error(f"DNS 解析失败：{e}")
        raise

    # PyMySQL 的 ssl_ca 需要证书文件路径，不能直接传证书文本
    ssl_ca_text = st.secrets.get("DB_CA_CERT")
    ssl_ca_path = None

    if ssl_ca_text:
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".pem",
            delete=False,
            encoding="utf-8"
        ) as f:
            f.write(ssl_ca_text)
            ssl_ca_path = f.name

    return pymysql.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=database,
        ssl_ca=ssl_ca_path,
        ssl_verify_cert=True,
        ssl_verify_identity=True,
        connect_timeout=10,
    )


def query(sql, params=None):
    """执行查询并返回结果。"""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()
    finally:
        conn.close()


def execute(sql, params=None):
    """执行新增、修改或删除语句。"""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
        conn.commit()
    finally:
        conn.close()
