import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns





##################################################


import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

#  Set page config for a wide, professional layout
st.set_page_config(page_title="Video Game Sales Dashboard", layout="wide")


plt.style.use("dark_background")


@st.cache_data
def load_and_clean_data():
    
    df = pd.read_csv("games project.csv") 
    
    # Drop unnecessary columns if they exist
    cols_to_drop = [col for col in ['img', 'last_update'] if col in df.columns]
    df = df.drop(columns=cols_to_drop)
        
    # Handle missing values cleanly
    df["critic_score"] = df["critic_score"].fillna(df["critic_score"].mean())
    
    sales_cols = ["na_sales", "jp_sales", "pal_sales", "other_sales"]
    df[sales_cols] = df[sales_cols].fillna(df[sales_cols].median())
    
    df["developer"] = df["developer"].fillna("Unknown")
    df["release_date"] = df["release_date"].fillna(df["release_date"].mode()[0])
    df = df.drop_duplicates()
    
    # Standardize Year column (handling string dates if necessary)
    if "year" not in df.columns:
        df["year"] = pd.to_datetime(df["release_date"], errors='coerce').dt.year
        df["year"] = df["year"].fillna(2000).astype(int) # Fallback year
    else:
        df["year"] = df["year"].fillna(2000).astype(int)
    
    # Calculate Global Sales if not present
    if "global_sales" not in df.columns:
        df["global_sales"] = df[sales_cols].sum(axis=1)
        
    return df

# Load the dataset
df = load_and_clean_data()

# 3. Sidebar Filters
st.sidebar.header("🎯 Navigation & Filters")

# Real-time search bar
search_query = st.sidebar.text_input("🔍 Search Game by Title", "")

# Clean filter lists with an 'All' default option
genres = ["All"] + sorted(list(df['genre'].dropna().unique()))
genre_filter = st.sidebar.selectbox("Select Genre", genres)

developers = ["All"] + sorted(list(df['developer'].dropna().unique()))
developer_filter = st.sidebar.selectbox("Select Developer", developers)

# Date filter slider
min_year, max_year = int(df['year'].min()), int(df['year'].max())
year_range = st.sidebar.slider("📅 Year Range", min_year, max_year, (min_year, max_year))

# Custom Palette Selector (Lets users skin the charts!)
st.sidebar.markdown("---")
st.sidebar.subheader("🎨 Chart Themes")
selected_palette = st.sidebar.selectbox(
    "Choose Color Theme", 
    ["viridis", "magma", "mako", "rocket", "crest", "flare", "cubehelix"]
)

# Apply Seaborn settings with the chosen theme
sns.set_theme(style="darkgrid", palette="muted")

# Apply filters dynamically to the dataframe
filtered_df = df.copy()

if search_query:
    filtered_df = filtered_df[filtered_df['title'].str.contains(search_query, case=False, na=False)]
if genre_filter != "All":
    filtered_df = filtered_df[filtered_df['genre'] == genre_filter]
if developer_filter != "All":
    filtered_df = filtered_df[filtered_df['developer'] == developer_filter]

filtered_df = filtered_df[(filtered_df['year'] >= year_range[0]) & (filtered_df['year'] <= year_range[1])]


# 4. Title & High-Level KPIs
st.title("🎮 Video Game Sales Dashboard")
st.markdown("---")

# Row of metrics to give an immediate executive summary
kpi1, kpi2, kpi3, kpi4 = st.columns(4)
with kpi1:
    st.metric("Total Titles", f"{len(filtered_df):,}")
with kpi2:
    total_sales = filtered_df["global_sales"].sum()
    st.metric("Global Sales (M)", f"${total_sales:,.1f}M")
with kpi3:
    avg_score = filtered_df["critic_score"].mean()
    st.metric("Avg Critic Score", f"{avg_score:.1f}/10")
with kpi4:
    total_devs = filtered_df["developer"].nunique()
    st.metric("Active Developers", f"{total_devs:,}")

st.markdown("---")

st.subheader("🌐 Regional Sales Breakdown & Market Share")

if not filtered_df.empty:
    total_g = filtered_df["global_sales"].sum()
    
    # Calculate regional totals
    na_total = filtered_df["na_sales"].sum()
    pal_total = filtered_df["pal_sales"].sum()
    jp_total = filtered_df["jp_sales"].sum()
    
    # Calculate percentages
    na_pct = (na_total / total_g * 100) if total_g > 0 else 0
    pal_pct = (pal_total / total_g * 100) if total_g > 0 else 0
    jp_pct = (jp_total / total_g * 100) if total_g > 0 else 0
    
    # Render regional metrics with percentage shares as "deltas"
    reg_col1, reg_col2, reg_col3 = st.columns(3)
    
    with reg_col1:
        st.metric(
            label="🇺🇸 North America Sales", 
            value=f"${na_total:,.1f}M", 
            delta=f"{na_pct:.1f}% of Global"
        )
    with reg_col2:
        st.metric(
            label="🇪🇺 Europe (PAL) Sales", 
            value=f"${pal_total:,.1f}M", 
            delta=f"{pal_pct:.1f}% of Global"
        )
    with reg_col3:
        st.metric(
            label="🇯🇵 Japan Sales", 
            value=f"${jp_total:,.1f}M", 
            delta=f"{jp_pct:.1f}% of Global"
        )
else:
    st.info("No regional data available.")    



# 5. Top Highlight Section: Sales Trend Over Time
st.subheader("📈 Global Sales Trend Over Time")
if not filtered_df.empty:
    yearly_sales = filtered_df.groupby("year")["global_sales"].sum().reset_index()
    fig_line, ax_line = plt.subplots(figsize=(15, 4))
    
    # Smooth line plot with markers
    sns.lineplot(data=yearly_sales, x="year", y="global_sales", marker="o", color="#00ffcc", linewidth=2.5, ax=ax_line)
    ax_line.fill_between(yearly_sales["year"], yearly_sales["global_sales"], alpha=0.15, color="#00ffcc")
    
    ax_line.set_xlabel("Year")
    ax_line.set_ylabel("Sales (Millions)")
    plt.tight_layout()
    st.pyplot(fig_line)
else:
    st.warning("No data available for the selected filters.")

st.markdown("---")


# 6. Row 1: Two-Column Layout (Genre vs Top 14 Games)
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Total Sales by Genre")
    if not filtered_df.empty:
        genre_sales = filtered_df.groupby("genre")["global_sales"].sum().sort_values(ascending=False).reset_index()
        fig1, ax1 = plt.subplots(figsize=(6, 4))
        sns.barplot(data=genre_sales, x="global_sales", y="genre", ax=ax1, palette=selected_palette)
        ax1.set_xlabel("Global Sales (Millions)")
        ax1.set_ylabel("Genre")
        plt.tight_layout()
        st.pyplot(fig1)
    else:
        st.info("No data to show.")
    
    with st.expander("View Genre Insights"):
        st.write("**Summary:** Action and Sports consistently dominate global sales curves.")

with col2:
    st.subheader("🏆 Top 10 Games by Global Sales")
    if not filtered_df.empty:
        top_14 = filtered_df.nlargest(14, "global_sales")
        fig2, ax2 = plt.subplots(figsize=(6, 4))
        sns.barplot(data=top_14, x="global_sales", y="title", ax=ax2, palette=selected_palette)
        ax2.set_xlabel("Global Sales (Millions)")
        ax2.set_ylabel("")
        plt.tight_layout()
        st.pyplot(fig2)
    else:
        st.info("No data to show.")
    
    with st.expander("View Top Games Insights"):
        st.write("**Summary:** Blockbuster titles drive the majority of industry peak revenue.")


st.markdown("---")


# 7. Row 2: Correlation Matrix & Market Share Donut Chart
col3, col4 = st.columns([1.2, 0.8])

with col3:
    st.subheader("🔗 Correlation Matrix")
    if not filtered_df.empty:
        sales_cols = ["na_sales", "jp_sales", "pal_sales", "other_sales", "critic_score"]
        # Ensure only columns that exist are plotted
        valid_cols = [c for c in sales_cols if c in filtered_df.columns]
        corr_data = filtered_df[valid_cols].corr()
        
        fig3, ax3 = plt.subplots(figsize=(6, 4.2))
        sns.heatmap(corr_data, annot=True, cmap=selected_palette, fmt=".2f", ax=ax3, cbar=False)
        plt.tight_layout()
        st.pyplot(fig3)
    else:
        st.info("No data.")





    
    st.subheader("🏆 Leaderboard: Top Games & Regional Market Share")

# Get Top 10 games
leaderboard_df = filtered_df.nlargest(10, "global_sales")[
    ["title", "publisher", "na_sales", "pal_sales", "jp_sales", "global_sales"]
]

# Render with premium Streamlit Column Configurations
st.data_editor(
    leaderboard_df,
    hide_index=True,
    use_container_width=True,
    disabled=True, # Keeps it read-only
    column_config={
        "title": st.column_config.TextColumn("Game Title", width="medium"),
        "publisher": st.column_config.TextColumn("Publisher"),
        "platform": st.column_config.TextColumn("Console", width="small"),
        # Formats the raw sales numbers with dollar signs and "M"
        "na_sales": st.column_config.NumberColumn("🇺🇸 NA Sales", format="$%.2fM"),
        "pal_sales": st.column_config.NumberColumn("🇪🇺 EU Sales", format="$%.2fM"),
        "jp_sales": st.column_config.NumberColumn("🇯🇵 JP Sales", format="$%.2fM"),
        # This turns the global sales numbers into a visual PROGRESS BAR!
        "global_sales": st.column_config.ProgressColumn(
            "🌎 Global Total",
            format="$%.2fM",
            min_value=0,
            max_value=float(df["global_sales"].max())
        )
    }
)
st.subheader("🎯 Does Quality Drive Success? (Critic Score vs. Global Sales)")

if not filtered_df.empty:
    fig_scatter, ax_scatter = plt.subplots(figsize=(10, 4.5))
    
    # Draw scatter plot with a regression trendline
    sns.regplot(
        data=filtered_df, 
        x="critic_score", 
        y="global_sales", 
        ax=ax_scatter,
        scatter_kws={"alpha": 0.5, "color": "#1e90ff"},
        line_kws={"color": "#ff007f", "linewidth": 2}
    )
    
    ax_scatter.set_title("Relationship Between Critic Score and Sales Performance", fontsize=12, pad=10)
    ax_scatter.set_xlabel("Critic Score (Out of 10)")
    ax_scatter.set_ylabel("Global Sales (Millions)")
    
    plt.tight_layout()
    st.pyplot(fig_scatter)
else:
    st.info("No data available to plot correlation.")


# 8. Interactive Data Inspector & Downloader
with st.expander("🔍 Interactive Cleaned Data Inspector & Downloader"):
    st.write(f"Displaying **{len(filtered_df):,}** entries matching your current filters:")
    
    # Styled, clean dataframe viewer
    st.dataframe(filtered_df, use_container_width=True)
    
    # One-click CSV Download option
    csv = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Current Filtered Dataset (CSV)",
        data=csv,
        file_name="games project.csv",
        mime="text/csv",)

st.markdown("---")
st.subheader("🎮 Famous Console & Platform Sales Explorer")

# Check if 'console' exists in your dataset
if "console" in filtered_df.columns:
    
    # 1. Map famous consoles to their official hardware images
    console_images = {
        "PS4": "https://share.google/XBRb6geUzFiH7ntyr",
        "PS3": "https://share.google/6U4dkUKO1B7EFuEJk", 
        "PS2": "https://share.google/Py4ZcuzkKsAk54YZB", # Classic re
        "X360": "https://share.google/3t8Bsx8lk75hZ5j9v", # Xbox controller
        "XOne": "https://share.google/5JRz2FgpaD4dpS5dI", # Xbox One console
        "Wii": "https://share.google/1P8jy52CnW01FOcwV", # Wii controller
        "NS": "https://share.google/b6JnJxOLGUYpLCmNI"   # Nintendo Switch
    }

    # 2. Define the list of famous consoles we want to allow users to select
    famous_consoles = ["PS4", "PS3", "PS2", "X360", "XOne", "Wii", "NS"]
    
    # Filter list to only show what actually exists in your current dataset
    available_famous = [c for c in famous_consoles if c in filtered_df["console"].unique()]

    if available_famous:
        # Create a layout: Dropdown on top, then columns for Console Image, Chart, and Best Seller
        col_hardware, col_analysis = st.columns([1.2, 2.8])
        
        with col_hardware:
            selected_console = st.selectbox(
                "Select a Famous Console:", 
                available_famous, 
                key="famous_console_select"
            )
            
            # Display the high-quality image of the chosen console
            console_img_url = console_images.get(
                selected_console, 
                "https://via.placeholder.com/400x300?text=Video+Game+Console"
            )
            st.image(console_img_url, caption=f"Featured Hardware: {selected_console}", use_container_width=True)
            
        with col_analysis:
            # Filter data for this console
            console_data = filtered_df[filtered_df["console"] == selected_console]
            total_sales_on_console = console_data["global_sales"].sum()
            
            st.markdown(f"### {selected_console} Market Metrics")
            st.write(f"Total software sales tracked on this system: **${total_sales_on_console:,.2f}M**")
            
            # Sub-columns to split Best-Selling Game and breakdown list
            col_best_game, col_breakdown = st.columns([1.2, 1.8])
            
            # Get #1 best selling game on this console
            best_game_df = console_data.nlargest(1, "global_sales")
            
            with col_best_game:
                if not best_game_df.empty:
                    best_game = best_game_df.iloc[0]
                    st.markdown("🏆 **Best-Selling Game:**")
                    
                    # Display game cover
                    game_img = best_game.get("img")
                    if pd.isna(game_img) or str(game_img).strip() == "":
                        game_img = "https://via.placeholder.com/150x200?text=No+Box+Art"
                    st.image(game_img, use_container_width=True)
                    st.caption(f"**{best_game.get('title')}** (${best_game.get('global_sales', 0.0):,.1f}M)")
                else:
                    st.caption("No sales data.")
                    
            with col_breakdown:
                st.markdown("📈 **Top 5 Software Hits:**")
                top_5_console = console_data.nlargest(5, "global_sales")
                for rank, (_, row) in enumerate(top_5_console.iterrows(), 1):
                    st.write(f"**#{rank} {row.get('title')}**")
                    st.caption(f"Publisher: {row.get('publisher', 'Unknown')} | Sales: ${row.get('global_sales', 0.0):,.1f}M")
                    
    else:
        st.warning("None of the famous consoles (PS4, PS3, PS2, Xbox, Wii, Switch) match your active filters.")
else:
    st.error("⚠️ The 'console' column was not detected in your dataset. Please check your data inspector.")
