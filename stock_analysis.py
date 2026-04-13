import pandas as pd
import os
import yaml
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
import sqlite3

#yaml files to csv files
whole_df=pd.DataFrame()

for month_folder in os.listdir("C:\\Users\\banup\\Desktop\\Stock_analysis project2\\stock_data"):
    month_file=os.path.join("C:\\Users\\banup\\Desktop\\Stock_analysis project2\\stock_data",month_folder)
    for file in os.listdir(month_file):
        if file.endswith(".yaml"):
            with open(os.path.join(month_file,file),'r') as f:
                content=yaml.safe_load(f)
                df=pd.DataFrame(content)
                whole_df=pd.concat([whole_df,df],ignore_index=True)

whole_df=whole_df.dropna().drop_duplicates()
#print(whole_df.head(5))
symbols=whole_df['Ticker'].unique()
output_dir="C:\\Users\\banup\\Desktop\\Stock_analysis project2\\stock_csv"
os.makedirs(output_dir,exist_ok=True)
for tic in symbols:
    tic_df=whole_df[whole_df['Ticker']==tic]
    tic_df.to_csv(os.path.join(output_dir,f"{tic}.csv"),index=False)

csv_dir = r"C:\Users\banup\Desktop\Stock_analysis project2\stock_csv"

csv_files = [os.path.join(csv_dir, f) for f in os.listdir(csv_dir) if f.endswith('.csv')]

#Volatility analysis
def volatility_analysis(file):
    df_v=pd.read_csv(file)
    df_v["prev_close"] = df_v["close"].shift(1)
    df_v["daily_return"] = (df_v["close"] - df_v["prev_close"]) / df_v["prev_close"]
    vol=pd.DataFrame({
        "Ticker":[df_v["Ticker"].iloc[0]],
        "Volatility":[df_v["daily_return"].std()]
    })
    return vol

volatility=[volatility_analysis(f) for f in csv_files]
volatility_df=pd.concat(volatility,ignore_index=True)
top10_volatile = volatility_df.sort_values("Volatility", ascending=False).head(10)
top10_volatile.to_csv("C:\\Users\\banup\\Desktop\\Stock_analysis project2\\output_csv\\Volatility.csv",index=False)

#Volatility chart
stocks = top10_volatile['Ticker']
vols = top10_volatile['Volatility']

plt.figure(figsize=(10,6))
plt.barh(stocks, vols)

plt.xlabel("Stock")
plt.ylabel("Volatility")
plt.title("Top 10 Volatile Stocks")
plt.tight_layout()
plt.xticks(rotation=45)
#plt.show()


#Cumulative return over time
def cumulative_return(file):
    df_c=pd.read_csv(file)
    df_c["date"] = pd.to_datetime(df_c["date"])
    df_cfiltered = df_c[~(df_c['month']=="2023-10")].set_index("date")
    df_cfiltered["prev_close"] = df_cfiltered["close"].shift(1)
    return_df= (df_cfiltered["close"] - df_cfiltered["prev_close"]) / df_cfiltered["prev_close"]
    cumulative_returns=(return_df+1).cumprod()-1
    cumulative_returns.index = df_cfiltered.index
    cumulative_returns.name = df_cfiltered["Ticker"].iloc[0] 
    return cumulative_returns
    
cumulative=[cumulative_return(f) for f in csv_files]
cumulative_df=pd.concat(cumulative,axis=1)
final_returns = cumulative_df.iloc[-1]
top5_returns = final_returns.sort_values(ascending=False).head(5)
top5_df = top5_returns.reset_index()
top5_df.columns = ["Ticker", "Cumulative Return"]

#chart for cumulative return over year
cumulative_df.index = pd.to_datetime(cumulative_df.index, errors="coerce")

top5_tickers = top5_returns.index
top5_cumultive = cumulative_df[top5_tickers]


plt.figure(figsize=(10,6))

for ticker in top5_tickers:
    series = top5_cumultive[ticker]
    series.index = pd.to_datetime(series.index, errors="coerce")
    plt.plot(series.index, series.values, label=ticker)
plt.xlabel("Date")
plt.ylabel("Cumulative Return")
plt.title("Cumulative Return of stocks for a year")
plt.legend()
#plt.show()
cumulative_df=cumulative_df.reset_index().dropna()
cumulative_df.to_csv("C:\\Users\\banup\\Desktop\\Stock_analysis project2\\output_csv\\cumulative.csv",index=False)
top5_cumultive=top5_cumultive.reset_index().dropna()
top5_cumultive.to_csv("C:\\Users\\banup\\Desktop\\Stock_analysis project2\\output_csv\\top5_cumulative.csv",index=False)

#Sector wise performance
stocks_csv=[]
for f in csv_files:
    df_csv=pd.read_csv(f)
    stocks_csv.append(df_csv)
stocks_df=pd.concat(stocks_csv,ignore_index=True)
sector_df=pd.read_csv("C:\\Users\\banup\\Desktop\\Stock_analysis project2\\Sector_data - Sheet1.csv")
sector_df["Symbol"]=sector_df["Symbol"].apply(lambda x: x.split(":")[-1].strip())

final_returns=final_returns.reset_index() #final_return from cumulative return
final_returns.columns=["Ticker","Average_return"]
merged_df= pd.merge(final_returns,sector_df,left_on="Ticker",right_on="Symbol", how="left")
sector_performance=merged_df.groupby("sector")["Average_return"].mean().reset_index()
sector_performance.to_csv("C:\\Users\\banup\\Desktop\\Stock_analysis project2\\output_csv\\sector_performance.csv",index=False)


#Chart for sector wise performance
sector=sector_performance["sector"]
avg_return= sector_performance["Average_return"]
plt.figure(figsize=(10,6))
plt.bar(sector,avg_return)
plt.xlabel("Sectors")
plt.ylabel("Average Yearly Return")
plt.title("Sector wise Performance")
plt.tight_layout()
plt.xticks(rotation=45)
#plt.show()

#Stock price correlation
def price_stock(file):
    df_p=pd.read_csv(file)
    df_p["date"]=pd.to_datetime(df_p["date"]).dt.date
    df_p=df_p.set_index("date")
    price=df_p["close"]
    price.name=df_p["Ticker"].iloc[0]
    return price

stocks_price=[price_stock(f) for f in csv_files]
price_df=pd.concat(stocks_price,axis=1)
price_percent_df=price_df.pct_change().dropna()
price_corr=price_percent_df.corr()


#Chart for correlation of prices of stocks
plt.figure(figsize=(18,15))
sns.heatmap(price_corr,cmap="coolwarm")
plt.title("Stock Price Correlation Heatmap")
#plt.show()
price_corr_csv = price_corr.reset_index()
price_corr_csv.rename(columns={"index":"Ticker"},inplace=True)
price_corr_csv.to_csv("C:\\Users\\banup\\Desktop\\Stock_analysis project2\\output_csv\\price_corr.csv",index=False)
price_corr1 = price_corr.copy()
corr_pairs = price_corr1.unstack()
corr_pairs = corr_pairs.reset_index()
corr_pairs.columns = ['Stock1', 'Stock2', 'Correlation']
corr_pairs = corr_pairs[corr_pairs['Stock1'] != corr_pairs['Stock2']]
corr_pairs = corr_pairs[corr_pairs['Stock1'] < corr_pairs['Stock2']]
top10_corr = corr_pairs.sort_values(by='Correlation', ascending=False).head(10)
top10_corr.to_csv("C:\\Users\\banup\\Desktop\\Stock_analysis project2\\output_csv\\top10_corr.csv",index=False)


#Top 5 gainers and losers
exclude_month=["2023-10","2024-11"]
stocks_fdf=stocks_df[~(stocks_df['month'].isin(exclude_month))] #from sector wise performance
stocks_fdf["date"]=pd.to_datetime(stocks_fdf["date"])
stocks_fdf["month"]=stocks_fdf["date"].dt.to_period("M")
months_df=stocks_fdf.groupby(["Ticker","month"])["close"].agg(['first','last'])
months_df["Monthly_Return"]=((months_df["last"]-months_df["first"]) / months_df["first"]) * 100
months_fdf = months_df.reset_index()[["month","Ticker","Monthly_Return"]]
top_gainers =(months_fdf.sort_values(["month", "Monthly_Return"],ascending=[True, False])
            .groupby("month").head(5).reset_index())
top_losers =(months_fdf.sort_values(["month", "Monthly_Return"],ascending=[True,True])
             .groupby("month").head(5).reset_index())

top_gainers["Category"]="Gainer"
top_losers["Category"]="Loser"

combined_df=pd.concat([top_gainers,top_losers])
combined_df=combined_df.drop("index",axis=1)
months=combined_df["month"].unique()
months=sorted(months)
combined_df.to_csv("C:\\Users\\banup\\Desktop\\Stock_analysis project2\\output_csv\\monthly_gain_loss.csv",index=False)


#Chart for top gainers and top loosers every month
fig,axes=plt.subplots(6, 2, figsize=(16,8))
axes=axes.flatten()

for i,month in enumerate(months):
    ax=axes[i]
    month_data=combined_df[combined_df["month"] == month]
    sns.barplot(data=month_data,x="Ticker",y="Monthly_Return",hue="Category",ax=ax)
    ax.set_title(f"Top 5 Gainers & Losers - {month}")
    ax.set_ylabel("Monthly Return")
    ax.set_xlabel("Ticker")
#plt.show()

#dataframe for key metrics
#Top10 green stocks
top10_green=final_returns.sort_values("Average_return",ascending=False).head(10) #from sector wise performance
#Top10 loss stocks
top10_loss=final_returns.sort_values("Average_return",ascending=True).head(10) #from sector wise performance
#Market summary
green_count=round((final_returns["Average_return"] > 0).sum(),2)
red_count=round((final_returns["Average_return"] <= 0).sum(),2)
avg_price=round(stocks_df["close"].mean(),2) #from sector wise performance
avg_volume=round(stocks_df["volume"].mean(),2)

keymetrics_df = pd.DataFrame({
    "Metric": ["Green Stocks","Red Stocks","Average Price","Average Volume"],
    "Value": [green_count,red_count,avg_price,avg_volume]
})
#print(keymetrics_df)
keymetrics_df.to_csv("C:\\Users\\banup\\Desktop\\Stock_analysis project2\\output_csv\\keymetrics.csv",index=False)


'''
# STREAMLIT 
st.set_page_config(
        page_title="Data driven stock analysis",
        layout="wide",
        initial_sidebar_state="expanded"
)

page=st.sidebar.radio("Navigator",["Main Page","Dashboard"])

if page=="Main Page":
    st.title("Data-Driven Stock Analysis: Organizing, Cleaning and Visualizing Market Trends")
    st.divider()
    st.markdown("""
                
                It aims to provide a comprehensive visualization and analysis of the Nifty 50 
                stocks' performance over a year. 
                """)
elif page=="Dashboard":
    st.title("Stock Performance Dashboard")
    st.divider()
    st.markdown("Select from sidebar")
    option = st.sidebar.selectbox("Select Analysis",["Select","Summary","Volatile Stocks",
                                                     "Cumulative Returns","Sector Performance",
                                                     "Correlation","Monthly Analysis"])
    
    if option== "Summary":
        st.subheader("Key Metrics of Stocks")
        st.dataframe(keymetrics_df,hide_index=True)

    elif option=="Volatile Stocks":
        st.subheader("Top10 Volatile Stocks")
        st.dataframe(top10_volatile,hide_index=True)
        st.bar_chart(top10_volatile.set_index("Ticker")["Volatility"])

    elif option=="Cumulative Returns":
        st.subheader("Cumulative Return for Top 5 Performing Stocks")
        st.dataframe(top5_df,hide_index=True)
        st.line_chart(top5_cumultive)

    elif option=="Sector Performance":
        st.subheader("Sector-Wise Performance")
        st.dataframe(sector_performance,hide_index=True)
        st.bar_chart(sector_performance.set_index("sector")["Average_return"])

    elif option=="Correlation":
        st.subheader("Stock Price Correlation")
        fig, ax = plt.subplots(figsize=(18,15))
        sns.heatmap(price_corr, cmap="coolwarm", annot=True, fmt=".2f", ax=ax)
        ax.set_title("Stock Price Correlation Heatmap")
        st.pyplot(fig)

    elif option=="Monthly Analysis":
        st.subheader("Top 5 gainers and losers month-wise")
        selected_month = st.selectbox("Select a Month",["select"]+months) #from top5 gainers and losers
        month_data = combined_df[combined_df["month"] == selected_month]
        if selected_month != "select":
            st.dataframe(month_data,hide_index=True)
            fig, ax = plt.subplots(figsize=(10,6))
            sns.barplot(data=month_data, x="Ticker",y="Monthly_Return",hue="Category",ax=ax)
            ax.set_title(f"Top 5 Gainers & Losers - {selected_month}")
            ax.set_ylabel("Monthly Return (%)")
            ax.set_xlabel("Ticker")
            ax.legend()
            st.pyplot(fig)

# SQL Loading of dataframes
conn=sqlite3.connect("stocks_analysis.db")
cursor=conn.cursor()

#volatility dataframe to sql
cursor.execute("""
        CREATE TABLE IF NOT EXISTS Volatility(
               Ticker TEXT,
               Volatility DECIMAL(10,5)
    )
""")
volatility_df.to_sql("Volatility",conn,if_exists="replace",index=False)
conn.commit()
query="""
    SELECT Ticker, Volatility
    FROM Volatility
    ORDER BY Volatility ASC
    LIMIT 5"""
res=pd.read_sql_query(query,conn)
print(res)

#cumulative return sql
cumulative_df.columns =["Date"]+[col.replace("&", "_").replace("-", "_").replace(" ","_") for col in cumulative_df.columns[1:]]
columns_sql = ",\n".join([f'"{col}" DECIMAL(10,5)' for col in cumulative_df.columns[1:]])
cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS Cumulative_Returns(
                Date TEXT,
                {columns_sql}
    )
""")
cumulative_df.to_sql("Cumulative_Returns",conn,if_exists="replace",index=False)
conn.commit()
query="""
    SELECT *
    FROM Cumulative_Returns
    ORDER BY Date DESC
    LIMIT 1"""
res=pd.read_sql_query(query,conn)
print(res)

#Sector wise Performance sql
cursor.execute("""
        CREATE TABLE IF NOT EXISTS Sector_Performance(
               sector TEXT,
               Average_return DECIMAL(10,5)
    )
""")
sector_performance.to_sql("Sector_Performance",conn,if_exists="replace",index=False)
conn.commit()
query="""
    SELECT Sector, Average_return
    FROM Sector_Performance
    ORDER BY Average_return DESC
    LIMIT 5"""
res=pd.read_sql_query(query,conn)
print(res)

#Stock price correlation sql

columns_sql = ",\n".join([f'"{col}" DECIMAL(10,5)' for col in price_corr_csv.columns[1:]])

cursor.execute(f"""
    CREATE TABLE IF NOT EXISTS Stock_Price_Correlation(
        Ticker TEXT,
        {columns_sql}
    )
""")
price_corr_sql.to_sql("Stock_Price_Correlation",conn,if_exists="replace",index=False)
conn.commit()
query="""
    SELECT Ticker, TRENT AS Correlation
    FROM Stock_Price_Correlation
    WHERE Ticker <> 'TRENT'
    ORDER BY Correlation DESC
    LIMIT 5"""
res=pd.read_sql_query(query,conn)
print(res)

#Month wise top gainers and top losers
combined_df["month"] = combined_df["month"].astype(str)
cursor.execute("""
        CREATE TABLE IF NOT EXISTS Monthly_Gainer_Loser(
               month TEXT,
               Ticker TEXT,
               Monthly_Return DECIMAL(10,5),
               Category TEXT
    )
""")
combined_df.to_sql("Monthly_Gainer_Loser",conn,if_exists="replace",index=False)
conn.commit()
query="""
    SELECT month, Ticker, Monthly_return
    FROM Monthly_Gainer_Loser
    WHERE Category = 'Gainer' AND month = '2024-10'
    ORDER BY Monthly_return DESC
    LIMIT 5"""
res=pd.read_sql_query(query,conn)
print(res)

#Keymetrics to sql
cursor.execute("""
        CREATE TABLE IF NOT EXISTS Keymetrics(
               Metric TEXT,
               Value DECIMAL(10,2)
    )
""")
keymetrics_df.to_sql("Keymetrics",conn,if_exists="replace",index=False)
conn.commit()
query="""
    SELECT *
    FROM Keymetrics"""
res=pd.read_sql_query(query,conn)
print(res)

cursor.close()
conn.close()
'''