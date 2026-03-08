import pandas as pd
import streamlit as st
import altair as alt
import time
from streamlit_option_menu import option_menu

# Atur konfigurasi halaman
st.set_page_config(page_title="Dashboard", page_icon=":bar_chart:", layout="wide")

# Judul dashboard
st.title(":bar_chart: Stores Sales Forecasting")
st.markdown('<style>div.block-container{padding-top:1rem;}</style>', unsafe_allow_html=True)

# CSS Style
with open('stylecok.css') as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Fungsi untuk membaca file Excel atau CSV
@st.cache_data
def load_data(file=None, url=None, encoding='utf-8'):
    try:
        if url:
            if url.endswith('.xlsx') or url.endswith('.xls'):
                data = pd.read_excel(url)
            elif url.endswith('.csv') or url.endswith('.txt'):
                data = pd.read_csv(url, encoding=encoding)
        elif file:
            if file.name.endswith('.xlsx') or file.name.endswith('.xls'):
                data = pd.read_excel(file)
            elif file.name.endswith('.csv') or file.name.endswith('.txt'):
                data = pd.read_csv(file, encoding=encoding)
        return data
    except UnicodeDecodeError:
        st.error(f"Error reading file {file or url}. Please check the file encoding.")
        return pd.DataFrame()  # Return an empty DataFrame in case of error

# URL default jika tidak ada file yang diunggah
default_url = "https://raw.githubusercontent.com/syafiq-ubay/visualisasi-streamlit/main/stores_sales_forecasting.xlsx"

# uploaded_files = st.file_uploader(":file_folder: Unggah file", accept_multiple_files=True, type=["csv", "txt", "xlsx", "xls"])
df = load_data(url=default_url)

if df.empty:
    st.error("Tidak ada data yang berhasil dimuat.")
else:
    # Membaca kolom "Order Date"
    if 'Order Date' in df.columns:
        df["Order Date"] = pd.to_datetime(df["Order Date"], errors='coerce')

        # Mendapatkan tanggal minimum dan maksimum
        startDate = df["Order Date"].min()
        endDate = df["Order Date"].max()

        # Sidebar filters
        st.sidebar.header("Pilih filter Anda : ")

        # Filter Ship Mode
        ship_modes = df['Ship Mode'].unique()
        selected_ship_modes = st.sidebar.multiselect("🚢 Ship Mode", ship_modes, default=[])

        # Filter Segment
        segments = df['Segment'].unique()
        selected_segments = st.sidebar.multiselect("👥 Segment", segments, default=[])

        # Filter Sub-Category
        sub_categories = df['Sub-Category'].unique()
        selected_sub_categories = st.sidebar.multiselect("📦 Sub-Category", sub_categories, default=[])

        # Filter Region
        regions = df['Region'].unique()
        selected_regions = st.sidebar.multiselect("🌐 Region", regions, default=[])

        # Filter State
        states = df['State'].unique()
        selected_states = st.sidebar.multiselect("🌏 State", states, default=[])

        # Filter City
        cities = df['City'].unique()
        selected_cities = st.sidebar.multiselect("🏡 City", cities, default=[])

        # Filter data based on selected filters
        filtered_df = df[
            (df['Ship Mode'].isin(selected_ship_modes if selected_ship_modes else ship_modes)) &
            (df['Segment'].isin(selected_segments if selected_segments else segments)) &
            (df['Sub-Category'].isin(selected_sub_categories if selected_sub_categories else sub_categories)) &
            (df['Region'].isin(selected_regions if selected_regions else regions)) &
            (df['State'].isin(selected_states if selected_states else states)) &
            (df['City'].isin(selected_cities if selected_cities else cities))
        ]

        df_selection = filtered_df

        # Compute top analytics
        total_Profit = float(df_selection['Profit'].sum())
        sales_sum = float(df_selection['Sales'].sum())
        quantity_sum = float(df_selection['Quantity'].sum())
        unique_cities = df_selection['City'].nunique()

        # Display metrics
        cols = st.columns(4, gap='large')
        with cols[0]:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">Profit 📌</div>
                    <div class="metric-content"> ${total_Profit:,.0f}</div>
                </div>
            """, unsafe_allow_html=True)
        with cols[1]:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">Sales📌</div>
                    <div class="metric-content"> ${sales_sum:,.0f}</div>
                </div>
            """, unsafe_allow_html=True)
        with cols[2]:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">Quantity📌</div>
                    <div class="metric-content"> {quantity_sum:,.0f}</div>
                </div>
            """, unsafe_allow_html=True)
        with cols[3]:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">Unique City📌</div>
                    <div class="metric-content"> {unique_cities:,}</div>
                </div>
            """, unsafe_allow_html=True)

        st.markdown("---")

        # Navbar
        selected = option_menu(
            menu_title=None,
            options=["Home", "Chart"],
            menu_icon="cast",
            default_index=0,
            orientation="horizontal",
        )

        # Display data with date filter in an expander
        with st.expander("🔍 Data Preview"):
            col1, col2 = st.columns((2))
            with col1:
                start_date = st.date_input("Order Start", startDate)
            with col2:
                end_date = st.date_input("Order End", endDate)

            # Filter data by selected date range
            if start_date and end_date:
                df_filtered = df[(df["Order Date"] >= pd.to_datetime(start_date)) & (df["Order Date"] <= pd.to_datetime(end_date))]
                st.dataframe(df_filtered)
            else:
                st.dataframe(df)

        if 'Order Date' in filtered_df.columns and 'Quantity' in filtered_df.columns:
            if not filtered_df.empty:  # Check if the filtered DataFrame is not empty
                filtered_df['Year'] = filtered_df['Order Date'].dt.year
                histogram_data = filtered_df[['Year', 'Quantity', 'Region']]

                # Display content based on selected menu option
                if selected == "Home":
                    st.markdown("### Jumlah Quantity setiap tahun berdasarkan region")
                    histogram_chart = alt.Chart(histogram_data).mark_bar().encode(
                        alt.X("Year:O", title="Year"),
                        alt.Y("count()", title="Quantity"),
                        alt.Color("Region:N", title="Region", scale=alt.Scale(scheme='category20b')),
                        tooltip=[alt.Tooltip("Year:O"), alt.Tooltip("count()", title="Quantity"), alt.Tooltip("Region:N")]
                    ).properties(
                        width=600,
                        height=400
                    )
                    st.altair_chart(histogram_chart, use_container_width=True)

                    st.markdown("### Jumlah Quantity setiap tahun berdasarkan region")
                    line_chart = alt.Chart(histogram_data).mark_line(point=True).encode(
                        alt.X("Year:O", title="Year"),
                        alt.Y("sum(Quantity):Q", title="Quantity"),
                        alt.Color("Region:N", title="Region", scale=alt.Scale(scheme='category20c')),
                        tooltip=[alt.Tooltip("Year:O"), alt.Tooltip("sum(Quantity):Q", title="Quantity"), alt.Tooltip("Region:N")]
                    ).properties(
                        width=1200,
                        height=400
                    )
                    st.altair_chart(line_chart, use_container_width=True)

                    st.markdown("### 5 kota dengan profit tertinggi")  # Mengubah judul menjadi "Bar Chart"
                    top_city_profit = filtered_df.groupby('City')['Profit'].sum().reset_index()
                    top_city_profit = top_city_profit.sort_values('Profit', ascending=False).head(5)
                    bar_chart = alt.Chart(top_city_profit).mark_bar().encode(
                        alt.X("City:N", title="City"),
                        alt.Y("sum(Profit):Q", title="Profit"),
                        alt.Color("City:N", title="City", scale=alt.Scale(scheme='category20c')),
                        tooltip=[alt.Tooltip("City:N", title="City"), alt.Tooltip("sum(Profit):Q", title="Profit")]
                    ).properties(
                        width=600,
                        height=400
                    )
                    st.altair_chart(bar_chart, use_container_width=True)

                    st.markdown("### Profit tiap region per tahun")
                    area_chart = alt.Chart(histogram_data).mark_area(line={'color': 'darkblue'}, color=alt.Gradient(
                            gradient='linear',
                            stops=[alt.GradientStop(color='white', offset=0), alt.GradientStop(color='darkblue', offset=1)],
                            x1=1,
                            x2=1,
                            y1=1,
                            y2=0
                        )).encode(
                            alt.X("Year:O", title="Year"),
                            alt.Y("count()", title="Profit"),
                            alt.Color("Region:N", title="Region", scale=alt.Scale(scheme='category20c')),
                            tooltip=[alt.Tooltip("Year:O"), alt.Tooltip("count()", title="Profit"), alt.Tooltip("Region:N")]
                        ).properties(
                            width=600,
                            height=400
                        )
                    st.altair_chart(area_chart, use_container_width=True)
                    
                if selected == "Chart":

                    # Progress bar
                    target = 50000
                    current = df_selection['Profit'].sum()
                    percent = round((current / target * 100))
                    my_bar = st.progress(0)

                    if percent > 100:
                        st.subheader("Target 100% completed")
                    else:
                        st.write("You have ", percent, "% of ", (format(target, ',d')), " USD")
                    for percent_complete in range(percent):
                        time.sleep(0.1)
                        my_bar.progress(percent_complete + 1, text="Target percentage")

                    col1, col2 = st.columns(2)

                    with col1:
                        st.markdown("### 5 penjualan produk teratas berdasarkan state")
                        sales_data = filtered_df.groupby(['State', 'Product Name'])['Sales'].sum().reset_index()
                        sales_data = sales_data.sort_values(by='Sales', ascending=False).head(5)
                        bar_chart = alt.Chart(sales_data).mark_bar().encode(
                            alt.X("Product Name:N", title="Product Name"),
                            alt.Y("sum(Sales):Q", title="Sales"),
                            alt.Color("State:N", title="State", scale=alt.Scale(scheme='category20c')),
                            tooltip=[alt.Tooltip("Product Name:N"), alt.Tooltip("sum(Sales):Q", title="Sales"), alt.Tooltip("State:N")]
                        ).properties(
                            width=600,
                            height=400
                        )
                        st.altair_chart(bar_chart, use_container_width=True)

                    with col2:
                        st.markdown("### 5 penjualan produk terbawah berdasarkan state")
                        sales_data = filtered_df.groupby(['State', 'Product Name'])['Sales'].sum().reset_index()
                        sales_data = sales_data.sort_values(by='Sales', ascending=True).head(5)
                        bar_chart = alt.Chart(sales_data).mark_bar().encode(
                            alt.X("Product Name:N", title="Product Name"),
                            alt.Y("sum(Sales):Q", title="Sales"),
                            alt.Color("State:N", title="State", scale=alt.Scale(scheme='category20c')),
                            tooltip=[alt.Tooltip("Product Name:N"), alt.Tooltip("sum(Sales):Q", title="Sales"), alt.Tooltip("State:N")]
                        ).properties(
                            width=600,
                            height=400
                        )
                        st.altair_chart(bar_chart, use_container_width=True)

                    col1, col2 = st.columns(2)

                    with col1:
                            st.markdown("### Quantity tiap region per tahun")
                            histogram_chart = alt.Chart(histogram_data).mark_bar().encode(
                                alt.X("Year:O", title="Year"),
                                alt.Y("count()", title="Quantity"),
                                alt.Color("Region:N", title="Region", scale=alt.Scale(scheme='category20b')),
                                tooltip=[alt.Tooltip("Year:O"), alt.Tooltip("count()", title="Quantity"), alt.Tooltip("Region:N")]
                            ).properties(
                                width=600,
                                height=400
                            )
                            st.altair_chart(histogram_chart, use_container_width=True)

                    with col2:
                            st.markdown("### Sales tiap region per tahun")
                            sales_chart = alt.Chart(histogram_data).mark_bar().encode(
                                alt.X("Year:O", title="Year"),
                                alt.Y("sum(Quantity):Q", title="Sales"),
                                alt.Color("Region:N", title="Region", scale=alt.Scale(scheme='category20c')),
                                tooltip=[alt.Tooltip("Year:O"), alt.Tooltip("sum(Quantity):Q", title="Sales"), alt.Tooltip("Region:N")]
                            ).properties(
                                width=600,
                                height=400
                            )
                            st.altair_chart(sales_chart, use_container_width=True)

                    col1, col2 = st.columns(2)

                    with col1:
                        st.markdown("### Jumlah penjualan tiap region ")
                    
                        # Grouping data by 'Region' and summing the sales
                        sales_by_region = filtered_df.groupby('Region')['Sales'].sum().reset_index()

                        # Menghitung persentase dari total sales
                        sales_by_region['PercentOfTotal'] = (sales_by_region['Sales'] / sales_by_region['Sales'].sum()) * 100

                        # Creating the pie chart for sales
                        pie_chart_sales = alt.Chart(sales_by_region).mark_arc(innerRadius=50).encode(
                            theta=alt.Theta(field="Sales", type="quantitative"),
                            color=alt.Color(field="Region", type="nominal"),
                            tooltip=[alt.Tooltip("Region:N", title="Region"), 
                                    alt.Tooltip("Sales:Q", title="Sales"), 
                                    alt.Tooltip("PercentOfTotal:Q", title="Percentage", format=".2f")],
                        ).properties(
                            width=400,
                            height=400
                        )

                        # Menambahkan label teks untuk persentase
                        text = pie_chart_sales.mark_text(radius=120, size=12).encode(
                            text=alt.Text('PercentOfTotal:Q', format='.1f')
                        )
                    

                        # Displaying the pie chart for sales
                        st.altair_chart(pie_chart_sales, use_container_width=True)

                    with col2:
                        st.markdown("### Jumlah profit tiap region")
                        
                        # Grouping data by 'Region' and summing the sales
                        profit_by_region = filtered_df.groupby('Region')['Profit'].sum().reset_index()

                        # Menghitung persentase dari total sales
                        profit_by_region['PercentOfTotal'] = (profit_by_region['Profit'] / profit_by_region['Profit'].sum()) * 100

                        # Creating the pie chart for sales
                        pie_chart_profit = alt.Chart(profit_by_region).mark_arc(innerRadius=50).encode(
                            theta=alt.Theta(field="Profit", type="quantitative"),
                            color=alt.Color(field="Region", type="nominal"),
                            tooltip=[alt.Tooltip("Region:N", title="Region"), 
                                    alt.Tooltip("Profit:Q", title="Profit"), 
                                    alt.Tooltip("PercentOfTotal:Q", title="Percentage", format=".2f")],
                        ).properties(
                            width=400,
                            height=400
                        )

                        # Menambahkan label teks untuk persentase
                        text = pie_chart_sales.mark_text(radius=120, size=12).encode(
                            text=alt.Text('PercentOfTotal:Q', format='.1f')
                        )
                    

                        # Displaying the pie chart for sales
                        st.altair_chart(pie_chart_profit, use_container_width=True)
                        

                    col1, col2 = st.columns(2)

                    with col1:
                        # Top 5 Cities with Highest Sales
                        top_city_sales = filtered_df.groupby('City')['Sales'].sum().reset_index()
                        top_city_sales = top_city_sales.sort_values('Sales', ascending=False).head(5)

                        # Bar Chart
                        bar_chart_top = alt.Chart(top_city_sales).mark_bar().encode(
                            alt.X('City:N', title='City'),
                            alt.Y('Sales:Q', title='Total Sales'),
                            tooltip=[alt.Tooltip('City:N', title="City"), alt.Tooltip("Sales:Q", title="Total Sales")]
                        ).properties(
                            title="5 Kota dengan penjualan terbanyak",
                            width=600,
                            height=400
                        )

                        st.altair_chart(bar_chart_top, use_container_width=True)

                    with col2:
                        # Bar Chart Horizontal
                        top_city_profit = filtered_df.groupby('City')['Profit'].sum().reset_index()
                        top_city_profit = top_city_profit.sort_values('Profit', ascending=False).head(5)
                        bar_chart_horizontal = alt.Chart(top_city_profit).mark_bar(orient='horizontal').encode(
                            alt.Y('City:N', title='City'),
                            alt.X('Profit:Q', title='Total Profit'),
                            tooltip=[alt.Tooltip('City:N', title="City"), alt.Tooltip("Profit:Q", title="Total Profit")]
                        ).properties(
                            title="5 state dengan keuntungan tertinggi",
                            width=600,
                            height=400
                        )

                        st.altair_chart(bar_chart_horizontal, use_container_width=True)

                    col1, col2 = st.columns(2)

                    with col1:
                        st.markdown("### Total Penjualan Produk Berdasarkan Sub-Kategori")
                        
                        # Group data by Sub-Category and calculate total sales
                        total_sales_by_subcategory = filtered_df.groupby(['Sub-Category', 'Year'])['Sales'].sum().reset_index()

                        # Create line chart for total sales by sub-category
                        line_chart_total_sales_subcategory = alt.Chart(total_sales_by_subcategory).mark_line(point=True).encode(
                            alt.X('Year:O', title='Year'),
                            alt.Y('Sales:Q', title='Total Sales'),
                            alt.Color('Sub-Category:N', title='Sub-Category', scale=alt.Scale(scheme='category10')),
                            tooltip=['Sub-Category:N', 'Year:O', alt.Tooltip('Sales:Q', title='Total Sales')]
                        ).properties(
                            width=600,
                            height=400
                        )

                        st.altair_chart(line_chart_total_sales_subcategory, use_container_width=True)

                    with col2:
                        st.markdown("### Total Penjualan Produk Berdasarkan Mode Pengiriman")
                        
                        # Group data by Ship Mode and calculate total sales
                        total_sales_by_ship_mode = filtered_df.groupby(['Ship Mode', 'Year'])['Sales'].sum().reset_index()

                        # Create line chart for total sales by ship mode
                        line_chart_total_sales_ship_mode = alt.Chart(total_sales_by_ship_mode).mark_line(point=True).encode(
                            alt.X('Year:O', title='Year'),
                            alt.Y('Sales:Q', title='Total Sales'),
                            alt.Color('Ship Mode:N', title='Ship Mode', scale=alt.Scale(scheme='category20c')),
                            tooltip=['Ship Mode:N', 'Year:O', alt.Tooltip('Sales:Q', title='Total Sales')]
                        ).properties(
                            width=600,
                            height=400
                        )

                        st.altair_chart(line_chart_total_sales_ship_mode, use_container_width=True)
