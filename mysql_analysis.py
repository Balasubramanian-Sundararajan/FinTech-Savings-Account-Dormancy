import pandas as pd
from sqlalchemy import create_engine, URL
from getpass import getpass

url = URL.create(
    drivername="mysql+pymysql",
    username="fintech_user",
    password=getpass("Enter MySQL password: "),
    host="localhost",
    port=3307,
    database="fintech_db"
)

engine = create_engine(url)

try:
    query = "SELECT * FROM vw_churn_summary"

    with engine.connect() as connection:
        df_summary = pd.read_sql(query, connection)

    print(df_summary)

finally:
    engine.dispose()