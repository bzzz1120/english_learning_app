import socket
import pymysql
import streamlit as st

def get_connection():
    host = st.secrets["DB_HOST"]
    port = int(st.secrets.get("DB_PORT", 4000))
    user = st.secrets["DB_USER"]
    password = st.secrets["DB_PASSWORD"]
    database = st.secrets["DB_NAME"]

    try:
        ip = socket.gethostbyname(host)
        st.write(f"DNS 解析成功：{host} -> {ip}")
    except Exception as e:
        st.error(f"DNS 解析失败：{e}")
        raise

    ssl_ca = st.secrets.get("DB_CA_CERT")

    return pymysql.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=database,
        ssl_ca=ssl_ca,
        ssl_verify_cert=True,
        ssl_verify_identity=True,
        connect_timeout=10,
    )
