import streamlit as st
import pandas as pd
import numpy as np
import random
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="EcoRecommender", page_icon="🌿", layout="wide")


st.markdown("""
<style>
    .eco-card {
        background-color: #f1f8e9;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #4caf50;
        margin-bottom: 10px;
    }
    .stButton > button {
        background-color: #2e7d32;
        color: white;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def generate_data():
    np.random.seed(42)
    random.seed(42)
    CATEGORIES = ["Solar Energy","Organic Food","Eco Clothing",
                  "Recycled Products","Electric Vehicles","Green Home"]
    ECO_SCORES = {
        "Solar Energy":0.95,"Organic Food":0.88,"Eco Clothing":0.80,
        "Recycled Products":0.85,"Electric Vehicles":0.90,"Green Home":0.78
    }
    EMOJIS = {
        "Solar Energy":"☀️","Organic Food":"🥗","Eco Clothing":"👕",
        "Recycled Products":"♻️","Electric Vehicles":"⚡","Green Home":"🏡"
    }
    products = []
    for i in range(200):
        cat = CATEGORIES[i % len(CATEGORIES)]
        products.append({
            "product_id": f"P{i+1:03d}",
            "product_name": f"{cat} Product {i+1}",
            "category": cat,
            "price": round(random.uniform(10,500),2),
            "sustainability_score": round(min(1.0, ECO_SCORES[cat]+random.uniform(-0.08,0.08)),2),
            "eco_certified": random.choice([True,False]),
            "carbon_footprint": round(random.uniform(0.1,5.0),2),
            "avg_rating": round(random.uniform(3.0,5.0),1),
            "emoji": EMOJIS[cat]
        })
    users = []
    for i in range(500):
        users.append({
            "user_id": f"U{i+1:03d}",
            "age": random.randint(18,65),
            "eco_consciousness": round(random.uniform(0.3,1.0),2),
            "preferred_category": CATEGORIES[i % len(CATEGORIES)],
            "income_level": random.choice(["Low","Medium","High"])
        })
    interactions = []
    for _ in range(5000):
        user = random.choice(users)
        product = random.choice(products)
        eco_boost = user["eco_consciousness"] * product["sustainability_score"]
        rating = min(5.0, round(random.uniform(1,5)*0.4 + eco_boost*3.5, 1))
        interactions.append({
            "user_id": user["user_id"],
            "product_id": product["product_id"],
            "rating": rating,
            "interaction_type": random.choice(["view","click","purchase","wishlist"])
        })
    return (pd.DataFrame(products),
            pd.DataFrame(users),
            pd.DataFrame(interactions).drop_duplicates(subset=["user_id","product_id"]))

products_df, users_df, interactions_df = generate_data()

def get_recommendations(user_id, top_n=8, min_eco=0.5):
    user_info = users_df[users_df["user_id"]==user_id].iloc[0]
    eco_factor = user_info["eco_consciousness"]
    seen = set(interactions_df[interactions_df["user_id"]==user_id]["product_id"])
    unseen = products_df[~products_df["product_id"].isin(seen)].copy()
    unseen["score"] = (unseen["avg_rating"]*0.3 +
                       unseen["sustainability_score"]*eco_factor*4.5 +
                       np.random.uniform(0,0.3,len(unseen)))
    return unseen[unseen["sustainability_score"]>=min_eco].nlargest(top_n,"score")

# SIDEBAR
with st.sidebar:
    st.markdown("## 🌿 EcoRecommender")
    st.markdown("---")
    page = st.selectbox("📌 Navigate",[
        "🏠 Home","🔍 Recommendations",
        "📊 Dashboard","🛍️ Browse Products","👤 User Profile"
    ])
    top_n = st.slider("Recommendations", 3, 15, 8)
    min_eco = st.slider("Min Eco Score", 0.0, 1.0, 0.5)
    st.markdown("---")
    st.caption("Built with ❤️ for the Planet")

# HOME
if page == "🏠 Home":
    st.markdown("# 🌿 EcoRecommender")
    st.markdown("#### Sustainable Product Recommendations Based on User Behavior")
    st.markdown("---")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("🛍️ Products", len(products_df))
    c2.metric("👥 Users", len(users_df))
    c3.metric("🤝 Interactions", len(interactions_df))
    c4.metric("🌱 Avg Eco Score", round(products_df["sustainability_score"].mean(),2))
    st.markdown("---")
    st.markdown("### 🏆 Top Sustainable Products")
    top6 = products_df.nlargest(6,"sustainability_score")
    cols = st.columns(3)
    for i,(_,row) in enumerate(top6.iterrows()):
        with cols[i%3]:
            cert = "✅ Certified" if row["eco_certified"] else "🔄 Standard"
            st.markdown(f"""
            <div class="eco-card">
            <b>{row["emoji"]} {row["product_name"]}</b><br>
            📂 {row["category"]}<br>
            🌱 Eco Score: <b>{row["sustainability_score"]}</b><br>
            ⭐ {row["avg_rating"]} | 💰 ₹{row["price"]}<br>
            {cert}
            </div>""", unsafe_allow_html=True)

# RECOMMENDATIONS
elif page == "🔍 Recommendations":
    st.markdown("## 🔍 Personalized Recommendations")
    selected_user = st.selectbox("Select User ID", users_df["user_id"].tolist())
    user_info = users_df[users_df["user_id"]==selected_user].iloc[0]
    col1,col2 = st.columns([1,2])
    with col1:
        st.markdown(f"""
        <div class="eco-card">
        <b>👤 User Profile</b><br>
        🆔 {user_info["user_id"]}<br>
        🎂 Age: {user_info["age"]}<br>
        🌿 Eco Score: <b>{user_info["eco_consciousness"]}</b><br>
        ❤️ {user_info["preferred_category"]}<br>
        💰 {user_info["income_level"]}
        </div>""", unsafe_allow_html=True)
        st.progress(float(user_info["eco_consciousness"]))
    with col2:
        if st.button("🌱 Get Recommendations"):
            with st.spinner("Finding eco-friendly matches..."):
                recs = get_recommendations(selected_user, top_n, min_eco)
            st.success(f"✅ {len(recs)} recommendations found!")
            for _,row in recs.iterrows():
                cert = "✅" if row["eco_certified"] else ""
                eco_bar = "🟩" * int(row["sustainability_score"]*10)
                st.markdown(f"""
                <div class="eco-card">
                <b>{row["emoji"]} {row["product_name"]}</b> {cert}<br>
                📂 {row["category"]} | ⭐ {row["avg_rating"]} | 💰 ₹{row["price"]}<br>
                🌱 {eco_bar} <b>{row["sustainability_score"]}</b><br>
                💨 CO₂: {row["carbon_footprint"]} kg
                </div>""", unsafe_allow_html=True)

# DASHBOARD
elif page == "📊 Dashboard":
    st.markdown("## 📊 Analytics Dashboard")
    col1,col2 = st.columns(2)
    with col1:
        st.markdown("#### 🌿 Sustainability by Category")
        fig,ax = plt.subplots(figsize=(6,4))
        cat_scores = products_df.groupby("category")["sustainability_score"].mean().sort_values()
        colors = ["#81c784" if v>0.85 else "#aed581" for v in cat_scores.values]
        ax.barh(cat_scores.index, cat_scores.values, color=colors)
        ax.axvline(0.85, color="green", linestyle="--", label="Target")
        ax.legend()
        plt.tight_layout()
        st.pyplot(fig)
    with col2:
        st.markdown("#### 📦 Products by Category")
        fig,ax = plt.subplots(figsize=(6,4))
        counts = products_df["category"].value_counts()
        ax.pie(counts.values, labels=counts.index, autopct="%1.1f%%",
               colors=sns.color_palette("Greens", len(counts)))
        plt.tight_layout()
        st.pyplot(fig)
    col3,col4 = st.columns(2)
    with col3:
        st.markdown("#### ⭐ Ratings Distribution")
        fig,ax = plt.subplots(figsize=(6,4))
        ax.hist(interactions_df["rating"], bins=15, color="#66bb6a", edgecolor="white")
        ax.set_xlabel("Rating")
        plt.tight_layout()
        st.pyplot(fig)
    with col4:
        st.markdown("#### 🤝 Interaction Types")
        fig,ax = plt.subplots(figsize=(6,4))
        ic = interactions_df["interaction_type"].value_counts()
        ax.bar(ic.index, ic.values, color=["#a5d6a7","#66bb6a","#43a047","#2e7d32"])
        plt.tight_layout()
        st.pyplot(fig)

# BROWSE
elif page == "🛍️ Browse Products":
    st.markdown("## 🛍️ Browse Sustainable Products")
    c1,c2,c3 = st.columns(3)
    with c1:
        cat = st.selectbox("Category",["All"]+sorted(products_df["category"].unique().tolist()))
    with c2:
        cert = st.selectbox("Eco Certified",["All","Yes","No"])
    with c3:
        sort = st.selectbox("Sort By",["Sustainability Score","Rating","Price"])
    filtered = products_df.copy()
    if cat != "All": filtered = filtered[filtered["category"]==cat]
    if cert == "Yes": filtered = filtered[filtered["eco_certified"]==True]
    elif cert == "No": filtered = filtered[filtered["eco_certified"]==False]
    sort_map = {"Sustainability Score":"sustainability_score","Rating":"avg_rating","Price":"price"}
    filtered = filtered.sort_values(sort_map[sort], ascending=False)
    st.markdown(f"**Showing {len(filtered)} products**")
    st.dataframe(filtered[[
        "emoji","product_name","category","sustainability_score",
        "avg_rating","price","eco_certified","carbon_footprint"
    ]].rename(columns={
        "emoji":"🌿","product_name":"Product","category":"Category",
        "sustainability_score":"Eco Score","avg_rating":"Rating",
        "price":"Price","eco_certified":"Certified","carbon_footprint":"CO₂"
    }), use_container_width=True, height=400)

# USER PROFILE
elif page == "👤 User Profile":
    st.markdown("## 👤 User Profile & History")
    selected_user = st.selectbox("Select User", users_df["user_id"].tolist())
    user_info = users_df[users_df["user_id"]==selected_user].iloc[0]
    col1,col2 = st.columns([1,2])
    with col1:
        st.markdown(f"""
        <div class="eco-card">
        <h3>👤 {user_info["user_id"]}</h3>
        🎂 Age: {user_info["age"]}<br>
        🌿 Eco Score: <b>{user_info["eco_consciousness"]}</b><br>
        ❤️ {user_info["preferred_category"]}<br>
        💰 {user_info["income_level"]}
        </div>""", unsafe_allow_html=True)
        st.progress(float(user_info["eco_consciousness"]))
    with col2:
        history = interactions_df[interactions_df["user_id"]==selected_user].merge(
            products_df[["product_id","product_name","category","sustainability_score","emoji"]],
            on="product_id"
        )
        st.markdown(f"#### 🛒 History ({len(history)} records)")
        if len(history) > 0:
            st.dataframe(history[[
                "emoji","product_name","category","rating","interaction_type"
            ]].rename(columns={
                "emoji":"🌿","product_name":"Product","category":"Category",
                "rating":"Rating","interaction_type":"Action"
            }).head(15), use_container_width=True)
        else:
            st.info("No interactions found.")
# -----------------------------
# 🚨 GREENWASHING DETECTOR
# -----------------------------
def detect_greenwashing(product):
    risk_score = 0

    if product["eco_certified"] == False:
        risk_score += 1
    if product["sustainability_score"] < 0.5:
        risk_score += 1
    if product["carbon_footprint"] > 3:
        risk_score += 1

    if risk_score >= 2:
        return "High Risk"
    elif risk_score == 1:
        return "Medium Risk"
    else:
        return "Low Risk"

# -----------------------------
# 🤖 CHATBOT
# -----------------------------
def chatbot_response(user_input):
    user_input = user_input.lower()

    if "eco" in user_input:
        return "Choose products with high sustainability score 🌱"
    elif "cheap" in user_input:
        return "Use price filters to find budget eco products 💰"
    elif "greenwashing" in user_input:
        return "Greenwashing means fake eco claims. I detect it using multiple factors ⚠️"
    elif "best" in user_input:
        return "Best product = high eco score + low carbon footprint 🌍"
    else:
        return "Ask me anything about eco products 😊"

# -----------------------------
# 🔍 RECOMMENDER
# -----------------------------
def get_recommendations(user_id):
    return products_df.sample(6)

# -----------------------------
# SIDEBAR
# -----------------------------
page = st.sidebar.selectbox("Navigate", [
    "Home","Recommendations","AR Try-On","Chatbot"
])

# -----------------------------
# HOME
# -----------------------------
if page == "Home":
    st.title("🌿 Eco Recommender")
    st.write("Smart sustainable recommendations")

# -----------------------------
# RECOMMENDATIONS
# -----------------------------
elif page == "Recommendations":
    st.title("🔍 Recommendations")

    user = st.selectbox("Select User", users_df["user_id"])

    if st.button("Get Recommendations"):
        recs = get_recommendations(user)

        for _, row in recs.iterrows():
            st.markdown("---")
            st.write(f"### {row['emoji']} {row['product_name']}")
            st.write(f"💰 ₹{row['price']}")
            st.write(f"🌱 Eco Score: {row['sustainability_score']}")

            # Greenwashing output
            risk = detect_greenwashing(row)

            if risk == "High Risk":
                st.error("⚠️ High Greenwashing Risk")
            elif risk == "Medium Risk":
                st.warning("⚠️ Medium Risk")
            else:
                st.success("✅ Genuine Product")

# -----------------------------
# 🧿 AR TRY-ON (SIMULATED)
# -----------------------------
elif page == "AR Try-On":
    st.title("🧿 AR Product Preview")

    uploaded_file = st.file_uploader("Upload your image")

    if uploaded_file:
        st.image(uploaded_file, caption="Your Image")

        st.write("✨ Simulated AR Preview:")
        st.success("Product placed virtually (Demo Feature)")

        st.info("In real system, AR libraries like OpenCV / WebAR are used")

# -----------------------------
# 🤖 CHATBOT PAGE
# -----------------------------
elif page == "Chatbot":
    st.title("🤖 Eco Assistant")

    if "chat" not in st.session_state:
        st.session_state.chat = []

    user_input = st.text_input("Ask something")

    if user_input:
        response = chatbot_response(user_input)
        st.session_state.chat.append(("You", user_input))
        st.session_state.chat.append(("Bot", response))

    for sender, msg in st.session_state.chat:
        if sender == "You":
            st.write(f"🧑 {msg}")
        else:
            st.write(f"🤖 {msg}")
