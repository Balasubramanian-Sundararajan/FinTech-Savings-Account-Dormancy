import streamlit as st
import pandas as pd

from sqlalchemy import create_engine, URL, text


@st.cache_resource
def get_engine():

    config = st.secrets["mysql"]

    url = URL.create(
        drivername="mysql+pymysql",
        username=config["user"],
        password=config["password"],
        host=config["host"],
        port=config["port"],
        database=config["database"]
    )

    return create_engine(
        url,
        pool_pre_ping=True
    )


@st.cache_data(ttl=300)
def fetch_data(query):

    engine = get_engine()

    with engine.connect() as connection:

        return pd.read_sql(
            text(query),
            connection
        )