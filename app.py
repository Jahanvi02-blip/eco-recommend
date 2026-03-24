import streamlit as st
import pandas as pd
import numpy as np
import random
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="EcoRecommender", page_icon="🌿", layout="wide")

# -----------------------------
# 🎨 UI STYLE
# -----------------------------
st.markdown("""
<style>
.eco-card {
    background-color: #f1f8e9;
    padding: 15px;
    border-radius: 10px;
    border-left: 5px solid #4caf50;
    margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# 📊 DATA
# -----------------------------
@st.cache_data
def generate_data():
    np.random.seed(42)
    random.seed(42)

    CATEGORIES = ["Solar Energy","Organic Food","Eco Clothing",
                  "Recycled Products","Electric Vehicles","Green Home"]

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
            "sustainability_score": round(random.uniform(0.4,1.0),2),
            "eco_certified": random.choice([True,False]),
            "carbon_footprint": round(random.uniform(0.1,5.0),2),
            "avg_rating": round(random.uniform(3.0,5.0),1),
            "emoji": EMOJIS[cat]
        })

    users = []
    for i in range(100):
        users.append({
            "user_id": f"U{i+1:03d}",
            "eco_consciousness": round(random.uniform(0.3,1.0),2),
        })

    interactions = []
    for _ in range(1000):
        interactions.append({
            "user_id": random.choice(users)["user_id"],
            "product_id": random.choice(products)["product_id"],
            "rating": round(random.uniform(1,5),1)
        })

    return pd.DataFrame(products), pd.DataFrame(users), pd.DataFrame(interactions)

products_df, users_df, interactions_df = generate_data()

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
