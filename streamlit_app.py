import streamlit as st
import pandas as pd
from datetime import datetime
import os

# ----------------------------
# SETUP
# ----------------------------
st.set_page_config(page_title="Yard Scheduler", page_icon="🌱", layout="wide")

st.title("🌱 Lawn Care Scheduler")
st.caption("Track mowing, edging, payments, and schedules")
st.divider()

# ----------------------------
# LOAD DATA (SAFE VERSION)
# ----------------------------
if "yards" not in st.session_state:
    if os.path.exists("yards.csv"):
        df = pd.read_csv("yards.csv")

        # Fill missing columns from older versions (FIXES YOUR ERROR)
        if "Price" not in df.columns:
            df["Price"] = 0
        if "Paid" not in df.columns:
            df["Paid"] = False

        st.session_state.yards = df.to_dict("records")
    else:
        st.session_state.yards = []

# ----------------------------
# ADD NEW YARD
# ----------------------------
st.sidebar.header("➕ Add New Yard")

name = st.sidebar.text_input("Yard Name")
last_mowed = st.sidebar.date_input("Last Mowed Date", datetime.today())
frequency = st.sidebar.number_input("Mow Every (days)", value=7)

price = st.sidebar.number_input("Charge per Cut ($)", value=50)

weed_whack = st.sidebar.checkbox("Needs Weed Whacking")
edge = st.sidebar.checkbox("Needs Edging")

if st.sidebar.button("Add Yard"):
    st.session_state.yards.append({
        "Name": name,
        "Last Mowed": str(last_mowed),
        "Frequency": frequency,
        "Price": price,
        "Paid": False,
        "Weed Whack": weed_whack,
        "Edge": edge
    })

    pd.DataFrame(st.session_state.yards).to_csv("yards.csv", index=False)
    st.success("Yard Added!")

st.divider()

# ----------------------------
# CALCULATE STATUS
# ----------------------------
def get_status(last_mowed, frequency):
    last = datetime.strptime(last_mowed, "%Y-%m-%d").date()
    days_since = (datetime.today().date() - last).days

    if days_since >= frequency:
        return "🔴 URGENT"
    elif days_since >= frequency - 2:
        return "🟡 DUE SOON"
    else:
        return "🟢 GOOD"

# ----------------------------
# DISPLAY TABLE
# ----------------------------
st.subheader("📋 Yard Schedule")

if st.session_state.yards:

    data = []

    for i, yard in enumerate(st.session_state.yards):

        status = get_status(yard["Last Mowed"], yard["Frequency"])

        data.append({
            "Index": i,
            "Yard": yard["Name"],
            "Last Mowed": yard["Last Mowed"],
            "Frequency": yard["Frequency"],
            "Price": f"${yard.get('Price', 0)}",
            "Status": status,
            "Paid": "✅ Paid" if yard.get("Paid", False) else "❌ Unpaid",
            "Weed Whack": "Yes" if yard.get("Weed Whack", False) else "No",
            "Edge": "Yes" if yard.get("Edge", False) else "No"
        })

    df = pd.DataFrame(data)

    st.dataframe(df, use_container_width=True)

    st.divider()

    # ----------------------------
    # ACTIONS
    # ----------------------------
    st.subheader("🛠️ Update Yard")

    yard_index = st.number_input(
        "Select Yard Index",
        min_value=0,
        max_value=len(st.session_state.yards) - 1,
        step=1
    )

    c1, c2, c3 = st.columns(3)

    # ✔ COMPLETE JOB (RESET TIMER)
    if c1.button("✔ Mark Completed"):
        st.session_state.yards[yard_index]["Last Mowed"] = str(datetime.today().date())
        st.success("Timer reset!")

    # 💳 PAID
    if c2.button("💳 Mark Paid"):
        st.session_state.yards[yard_index]["Paid"] = True
        st.success("Marked as paid!")

    # ❌ UNPAID
    if c3.button("❌ Mark Unpaid"):
        st.session_state.yards[yard_index]["Paid"] = False
        st.warning("Marked as unpaid!")

    # SAVE CHANGES
    pd.DataFrame(st.session_state.yards).to_csv("yards.csv", index=False)

else:
    st.info("No yards added yet")

st.divider()

# ----------------------------
# STATS
# ----------------------------
if st.session_state.yards:
    total = len(st.session_state.yards)
    revenue = sum(y.get("Price", 0) for y in st.session_state.yards if y.get("Paid", False))

    c1, c2 = st.columns(2)
    c1.metric("Total Yards", total)
    c2.metric("Revenue Collected", f"${revenue}")

# ----------------------------
# RESET
# ----------------------------
if st.button("🗑️ Reset All Yards"):
    st.session_state.yards = []
    if os.path.exists("yards.csv"):
        os.remove("yards.csv")
    st.warning("All data cleared")