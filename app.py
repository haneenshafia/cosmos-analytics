import re
from io import BytesIO
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="COSMOS ANALYTICS", page_icon="🌌", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
html,body,[data-testid="stAppViewContainer"]{background:radial-gradient(ellipse at 10% 4%,rgba(61,91,185,.24),transparent 32%),radial-gradient(ellipse at 90% 10%,rgba(143,76,205,.18),transparent 30%),linear-gradient(145deg,#060916,#0A1025 55%,#080D1D);color:#F3F5FF;font-family:Inter,sans-serif}
[data-testid="stHeader"]{background:rgba(5,9,22,.72)}[data-testid="stSidebar"]{background:linear-gradient(180deg,#0B1228,#0A1022);border-right:1px solid rgba(151,177,255,.17)}
.block-container{padding-top:2rem;max-width:1450px}h1,h2,h3{font-family:'Space Grotesk';color:#F3F5FF}
.hero{padding:28px 32px;border-radius:24px;margin-bottom:24px;background:linear-gradient(115deg,rgba(24,42,83,.95),rgba(24,25,59,.85));border:1px solid rgba(117,164,255,.28)}
.eyebrow{color:#62E7F2;font-size:.75rem;letter-spacing:.2em;font-weight:800}.hero-title{font-family:'Space Grotesk';font-size:clamp(2rem,4vw,3.2rem);font-weight:800;margin:.5rem 0}.hero-sub{color:#B8C5E5}
.metric{background:linear-gradient(145deg,#142142,#0D1730);border:1px solid rgba(122,163,255,.23);border-radius:18px;padding:18px;min-height:120px}
.metric-label{font-size:.72rem;color:#9EAFD3;letter-spacing:.1em;font-weight:700}.metric-value{font-family:'Space Grotesk';font-size:1.8rem;font-weight:800;margin-top:8px;overflow-wrap:anywhere}.metric-note{font-size:.77rem;color:#8194BC;margin-top:4px}
.section{font-family:'Space Grotesk';font-size:1.2rem;font-weight:700;margin:1.2rem 0 .7rem}
div[data-testid="stMetric"]{background:linear-gradient(145deg,#142142,#0D1730);border:1px solid rgba(122,163,255,.23);padding:16px;border-radius:16px}
div[data-testid="stMetricLabel"]{color:#A8B7D8}div[data-testid="stMetricValue"]{color:#F5F7FF}
.stButton>button,.stDownloadButton>button{border-radius:12px;border:1px solid rgba(98,231,242,.35);background:linear-gradient(100deg,#244C85,#4D4A91);color:white;font-weight:700}
hr{border-color:rgba(151,177,255,.17)}footer{visibility:hidden}
</style>
""", unsafe_allow_html=True)

PLOT = dict(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
 font=dict(color="#DCE5FF",family="Inter"),margin=dict(l=20,r=20,t=50,b=20),
 xaxis=dict(gridcolor="rgba(151,177,255,.12)"),yaxis=dict(gridcolor="rgba(151,177,255,.12)"))

def hero(tag,title,subtitle):
    st.markdown(f'<div class="hero"><div class="eyebrow">{tag}</div><div class="hero-title">{title}</div><div class="hero-sub">{subtitle}</div></div>',unsafe_allow_html=True)
def card(label,value,note):
    st.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',unsafe_allow_html=True)
def chart_style(fig,height=360):
    fig.update_layout(**PLOT,height=height)
    return fig
def read_file(f):
    b=f.getvalue()
    if f.name.lower().endswith(".csv"):
        err=None
        for enc in ["utf-8","utf-8-sig","latin-1"]:
            try: return pd.read_csv(BytesIO(b),encoding=enc,sep=None,engine="python")
            except Exception as e: err=e
        raise err
    return pd.read_excel(BytesIO(b))

st.sidebar.markdown("## 🌌 COSMOS ANALYTICS")
st.sidebar.caption("EXPLORE ANY DATASET")
uploaded=st.sidebar.file_uploader("Upload a clean dataset",type=["csv","xlsx","xls"])
if uploaded is None:
    hero("UNIVERSAL DATA EXPLORER","Your data. A whole new universe.","Upload any CSV or Excel dataset and explore its structure, statistics, distributions, relationships and geographic coordinates.")
    a,b=st.columns(2)
    with a: card("SUPPORTED FORMATS","CSV · XLSX · XLS","Upload a file from your computer.")
    with b: card("AUTOMATIC DISCOVERY","∞","Rows, columns, missing values, data types and statistics.")
    st.info("Use the uploader in the left sidebar to begin. The dashboard adapts to the columns in your file.")
    st.stop()

try:
    df=read_file(uploaded)
except Exception as e:
    st.error(f"Could not read this file: {e}")
    st.stop()
if df.empty:
    st.error("The uploaded dataset is empty.")
    st.stop()

df.columns=[str(c).strip() if str(c).strip() else f"Column_{i}" for i,c in enumerate(df.columns)]
# Infer numeric columns stored as text when at least 90% of non-empty values convert.
for c in df.select_dtypes(include=["object"]).columns:
    converted=pd.to_numeric(df[c],errors="coerce")
    n=df[c].notna().sum()
    if n and converted.notna().sum()/n>=.9: df[c]=converted

num=df.select_dtypes(include=np.number).columns.tolist()
cat=[c for c in df.columns if c not in num]
missing=int(df.isna().sum().sum())
dupes=int(df.duplicated().sum())
page=st.sidebar.radio("NAVIGATION",["Overview","Data Profile","Visual Studio","Data Explorer","Geographic Map"])
st.sidebar.caption(f"{uploaded.name} · {len(df):,} rows · {len(df.columns)} columns")

if page=="Overview":
    hero("LIVE DATASET OVERVIEW","A universe built from your data.",f"Currently exploring {uploaded.name}. The dashboard has adapted to the columns in this dataset.")
    cols=st.columns(4)
    for col,(lab,val,note) in zip(cols,[("TOTAL ROWS",f"{len(df):,}","Records"),("TOTAL COLUMNS",f"{len(df.columns):,}","Variables"),("MISSING VALUES",f"{missing:,}","Empty cells"),("DUPLICATE ROWS",f"{dupes:,}","Repeated records")]):
        with col: card(lab,val,note)
    st.markdown('<div class="section">Dataset composition</div>',unsafe_allow_html=True)
    l,r=st.columns(2)
    with l:
        t=pd.DataFrame({"Type":["Numeric","Non-numeric"],"Count":[len(num),len(cat)]})
        fig=px.pie(t,names="Type",values="Count",hole=.65,color_discrete_sequence=["#62E7F2","#B38CFF"],title="Column types")
        st.plotly_chart(chart_style(fig),use_container_width=True)
    with r:
        m=df.isna().sum().sort_values(ascending=False).head(15).reset_index()
        m.columns=["Column","Missing"]
        fig=px.bar(m,x="Missing",y="Column",orientation="h",title="Missing values by column",color="Missing",color_continuous_scale=["#293D78","#62E7F2"])
        fig.update_layout(yaxis=dict(autorange="reversed"))
        st.plotly_chart(chart_style(fig),use_container_width=True)
    st.markdown('<div class="section">Dataset preview</div>',unsafe_allow_html=True)
    st.dataframe(df.head(15),use_container_width=True,hide_index=True)

elif page=="Data Profile":
    hero("AUTOMATED DATA PROFILING","Understand what is inside.","Inspect inferred data types, completeness, uniqueness and descriptive statistics.")
    profile=pd.DataFrame({"Column":df.columns,"Data type":[str(df[c].dtype) for c in df.columns],"Non-null":[int(df[c].notna().sum()) for c in df.columns],"Missing":[int(df[c].isna().sum()) for c in df.columns],"Unique":[int(df[c].nunique()) for c in df.columns],"Missing %":[round(df[c].isna().mean()*100,2) for c in df.columns]})
    st.dataframe(profile,use_container_width=True,hide_index=True)
    if num:
        st.markdown('<div class="section">Numeric summary</div>',unsafe_allow_html=True)
        st.dataframe(df[num].describe().T.round(3),use_container_width=True)
    if cat:
        st.markdown('<div class="section">Categorical summary</div>',unsafe_allow_html=True)
        rows=[]
        for c in cat:
            mode=df[c].mode(dropna=True)
            rows.append({"Column":c,"Most common":mode.iloc[0] if len(mode) else "—","Unique values":df[c].nunique()})
        st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)

elif page=="Visual Studio":
    hero("BUILD A VISUALIZATION","Turn columns into discoveries.","Choose the columns and chart types. The visual builder adapts to your uploaded dataset.")
    kind=st.selectbox("Chart type",["Bar chart","Line chart","Histogram","Box plot","Scatter plot","Pie chart"])
    if kind in ["Histogram","Box plot"]:
        if not num: st.warning("This chart needs a numeric column."); st.stop()
        x=st.selectbox("Numeric column",num)
        if kind=="Histogram":
            bins=st.slider("Number of bins",5,100,30)
            fig=px.histogram(df,x=x,nbins=bins,title=f"Distribution of {x}",color_discrete_sequence=["#62E7F2"])
        else: fig=px.box(df,y=x,title=f"Spread and outliers: {x}",color_discrete_sequence=["#B38CFF"])
    elif kind=="Scatter plot":
        if len(num)<2: st.warning("Scatter plot needs at least two numeric columns."); st.stop()
        x=st.selectbox("X-axis",num); ys=[c for c in num if c!=x]; y=st.selectbox("Y-axis",ys)
        color=st.selectbox("Optional color grouping",["None"]+cat)
        fig=px.scatter(df,x=x,y=y,color=None if color=="None" else color,title=f"{y} vs {x}",opacity=.8)
    elif kind=="Pie chart":
        if not cat: st.warning("Pie chart needs a non-numeric column."); st.stop()
        c=st.selectbox("Category",cat); n=st.slider("Top categories",3,20,8)
        counts=df[c].fillna("Missing").astype(str).value_counts().head(n).rename_axis(c).reset_index(name="Count")
        fig=px.pie(counts,names=c,values="Count",hole=.45,title=f"Distribution of {c}",color_discrete_sequence=["#62E7F2","#B38CFF","#729BFF","#F3B86A","#79D6A4"])
    else:
        if not cat: st.warning("Bar and line charts need a categorical column to group by."); st.stop()
        group=st.selectbox("Group by",cat)
        if kind=="Bar chart":
            measure=st.selectbox("Measure",["Number of records"]+num)
            if measure=="Number of records": d=df.groupby(group,dropna=False).size().reset_index(name="Value")
            else:
                op=st.selectbox("Aggregation",["Mean","Sum","Median"])
                func={"Mean":"mean","Sum":"sum","Median":"median"}[op]
                d=df.groupby(group,dropna=False)[measure].agg(func).reset_index(name="Value")
            d[group]=d[group].astype(str); d=d.sort_values("Value",ascending=False).head(30)
            fig=px.bar(d,x=group,y="Value",title=f"{measure} by {group}",color="Value",color_continuous_scale=["#293D78","#62E7F2"])
        else:
            if not num: st.warning("Line chart needs a numeric value column."); st.stop()
            y=st.selectbox("Numeric value",num)
            d=df.groupby(group,dropna=False)[y].mean().reset_index().head(100); d[group]=d[group].astype(str)
            fig=px.line(d,x=group,y=y,markers=True,title=f"Average {y} by {group}",color_discrete_sequence=["#B38CFF"])
    st.plotly_chart(chart_style(fig,470),use_container_width=True)

elif page=="Data Explorer":
    hero("FILTER & INSPECT","Get closer to each record.","Search rows, filter categories and export the subset you need.")
    search_col=st.selectbox("Search within column",["None"]+df.columns.tolist())
    term=st.text_input("Search text",placeholder="Enter a word or value...")
    filtered=df.copy()
    if search_col!="None" and term.strip():
        filtered=filtered[filtered[search_col].astype(str).str.contains(term.strip(),case=False,na=False)]
    if cat:
        fcol=st.selectbox("Optional category filter",["None"]+cat)
        if fcol!="None":
            options=sorted(filtered[fcol].dropna().astype(str).unique().tolist())
            chosen=st.multiselect("Keep values",options,default=options)
            filtered=filtered[filtered[fcol].astype(str).isin(chosen)]
    st.write(f"**{len(filtered):,}** matching records")
    st.dataframe(filtered,use_container_width=True,height=440,hide_index=True)
    st.download_button("⬇ Download filtered CSV",filtered.to_csv(index=False).encode("utf-8-sig"),"cosmos_filtered_dataset.csv","text/csv")

elif page=="Geographic Map":
    hero("GEOSPATIAL EXPLORER","Find your data on the map.","If the dataset has latitude and longitude, select those columns to map its records.")
    if len(num)<2: st.warning("A map requires numeric latitude and longitude columns."); st.stop()
    def geo_guess(c):
        k=re.sub("[^a-z]","",str(c).lower())
        return k in ["lat","latitude","reclat"] or "latitude" in k
    def lon_guess(c):
        k=re.sub("[^a-z]","",str(c).lower())
        return k in ["lon","lng","longitude","reclong"] or "longitude" in k
    lat_guess=next((c for c in num if geo_guess(c)),num[0])
    lon_guess=next((c for c in num if lon_guess(c)),next((c for c in num if c!=lat_guess),num[1]))
    a,b=st.columns(2)
    with a: lat=st.selectbox("Latitude column",num,index=num.index(lat_guess))
    with b: lon=st.selectbox("Longitude column",num,index=num.index(lon_guess))
    g=df.copy(); g["_lat"]=pd.to_numeric(g[lat],errors="coerce"); g["_lon"]=pd.to_numeric(g[lon],errors="coerce")
    g=g.dropna(subset=["_lat","_lon"]); g=g[g["_lat"].between(-90,90)&g["_lon"].between(-180,180)]
    if g.empty: st.warning("No valid coordinate pairs. Check the selected columns.")
    else:
        limit=st.slider("Maximum points",100,min(20000,max(100,len(g))),min(5000,len(g)),step=100)
        if len(g)>limit: g=g.sample(limit,random_state=42)
        st.caption(f"Showing {len(g):,} valid coordinate records.")
        st.map(g.rename(columns={"_lat":"latitude","_lon":"longitude"})[["latitude","longitude"]],latitude="latitude",longitude="longitude")
        st.dataframe(g.drop(columns=["_lat","_lon"]).head(20),use_container_width=True,hide_index=True)

st.markdown("<hr><div style='text-align:center;color:#7385AD;font-size:.76rem;letter-spacing:.1em'>Developer By: Haneen Shafia & Samah Najib</div>",unsafe_allow_html=True)
