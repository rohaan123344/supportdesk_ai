
import streamlit as st
import pandas as pd
from datetime import datetime

if not hasattr(st, "html"):
    raise RuntimeError(
        "This frontend uses st.html(). Please upgrade Streamlit with: "
        "python -m pip install --upgrade streamlit"
    )

from database import (
    initialize_database,
    get_connection,
    save_message,
    get_counts
)

from agent import run_agent
from tools import get_recent_activity


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="SupportDesk AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_database()


# =====================================================
# 2. SESSION STATE
# =====================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "customer_email" not in st.session_state:
    st.session_state.customer_email = ""

if "last_response" not in st.session_state:
    st.session_state.last_response = None


# =====================================================
# 3. CUSTOM CSS - PREMIUM DESIGN
# =====================================================

st.html("""
<style>

/* Main application */

.stApp {
    background: linear-gradient(
        135deg,
        #F8F7FF 0%,
        #F0F4FF 50%,
        #F5F3FF 100%
    );
    color: #1E293B;
}

/* Remove default header */

header[data-testid="stHeader"] {
    background: transparent;
}

/* Main content */

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #17153B 0%,
        #24205B 55%,
        #312E81 100%
    );
}

section[data-testid="stSidebar"] * {
    color: white !important;
}

/* Sidebar divider */

section[data-testid="stSidebar"] hr {
    border-color: #514B91;
}

/* Sidebar navigation */

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: rgba(255,255,255,0.06);
    padding: 12px;
    border-radius: 12px;
    margin-bottom: 7px;
    border: 1px solid rgba(255,255,255,0.08);
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: rgba(139,92,246,0.35);
}

/* Titles */

h1, h2, h3 {
    color: #252052 !important;
    font-weight: 800 !important;
}

/* Metric cards */

div[data-testid="stMetric"] {
    background: white;
    padding: 22px;
    border-radius: 18px;
    border: 1px solid #E5E7F5;
    box-shadow: 0 5px 20px rgba(70,60,150,0.07);
}

div[data-testid="stMetricLabel"] {
    color: #64748B;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    color: #4F46E5;
    font-weight: 800;
}

/* Buttons */

.stButton > button {
    background: linear-gradient(
        110deg,
        #7C3AED,
        #4F46E5,
        #2563EB
    );
    color: white;
    border: none;
    border-radius: 12px;
    padding: 11px 20px;
    font-weight: 700;
    transition: 0.25s;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 7px 20px rgba(79,70,229,0.25);
    color: white;
    border: none;
}

/* Input fields */

.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    border-radius: 11px;
}

/* Tabs */

.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    font-weight: 700;
}

.stTabs [aria-selected="true"] {
    color: #6D28D9 !important;
    border-bottom: 3px solid #8B5CF6 !important;
}

/* Dataframes */

div[data-testid="stDataFrame"] {
    border: 1px solid #E5E7F5;
    border-radius: 14px;
    overflow: hidden;
}

/* Chat messages */

div[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid #E7E5F4;
    border-radius: 16px;
    padding: 15px;
    margin-bottom: 12px;
    box-shadow: 0 3px 12px rgba(50,40,120,0.04);
}

/* Chat input */

div[data-testid="stChatInput"] {
    border-radius: 16px;
}

/* Custom cards */

.custom-card {
    background: white;
    border: 1px solid #E8E7F5;
    border-radius: 18px;
    padding: 22px;
    box-shadow: 0 5px 20px rgba(70,60,150,0.06);
    margin-bottom: 15px;
}

.hero {
    background: linear-gradient(
        115deg,
        #312E81,
        #6D28D9,
        #2563EB
    );
    border-radius: 22px;
    padding: 30px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 10px 30px rgba(79,70,229,0.20);
}

.hero h1 {
    color: white !important;
    font-size: 35px;
}

.hero p {
    color: #E0E7FF;
    font-size: 15px;
}

.small-label {
    color: #64748B;
    font-size: 13px;
    font-weight: 600;
}

.status-open {
    color: #DC2626;
    font-weight: 700;
}

.status-processing {
    color: #D97706;
    font-weight: 700;
}

.status-delivered {
    color: #059669;
    font-weight: 700;
}

div[data-testid="stExpander"] {
    background: white;
    border-radius: 12px;
    border: 1px solid #E5E7F5;
}

</style>
""")


# =====================================================
# 4. HELPER FUNCTIONS
# =====================================================

def load_data(query, params=None):

    connection = get_connection()

    try:

        df = pd.read_sql_query(
            query,
            connection,
            params=params or ()
        )

        return df

    finally:
        connection.close()


def show_header(title, subtitle):

    st.html(f"""
    <div style="margin-bottom:22px;">
        <h1 style="margin-bottom:5px;">{title}</h1>
        <p style="color:#64748B;font-size:15px;">
            {subtitle}
        </p>
    </div>
    """)


def metric_card(col, label, value, icon, color):

    with col:

        st.html(f"""
        <div class="custom-card"
             style="border-top:4px solid {color};">

            <div style="font-size:27px;">{icon}</div>

            <div style="
                color:#64748B;
                font-size:14px;
                font-weight:600;
                margin-top:10px;">
                {label}
            </div>

            <div style="
                color:{color};
                font-size:32px;
                font-weight:800;
                margin-top:5px;">
                {value}
            </div>

        </div>
        """)


# =====================================================
# 5. SIDEBAR
# =====================================================

with st.sidebar:

    st.html("""
    <div style="text-align:center;padding:15px 0 20px 0;">

        <div style="
            font-size:48px;
            background:rgba(255,255,255,0.12);
            border-radius:18px;
            padding:12px;
            display:inline-block;">
            🤖
        </div>

        <h2 style="color:white!important;margin-top:12px;">
            SupportDesk AI
        </h2>

        <p style="color:#C4B5FD!important;font-size:12px;">
            INTELLIGENT SUPPORT PLATFORM
        </p>

    </div>
    """)

    st.divider()

    st.html("### 🧭 Navigation")

    page = st.radio(
        "Select a page",
        [
            "🏠 Overview",
            "💬 AI Assistant",
            "📦 Orders",
            "🎫 Support Tickets",
            "📊 Analytics",
            "⚙️ Activity Logs"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### 👤 Customer Access")

    email = st.text_input(
        "Registered email",
        value=st.session_state.customer_email,
        placeholder="customer1@demo.com"
    )

    if email != st.session_state.customer_email:

        st.session_state.customer_email = email

    if email:

        st.markdown("""
        <div style="
            background:rgba(34,197,94,0.15);
            padding:10px;
            border-radius:10px;
            color:#86EFAC;">
            ● Customer email entered
        </div>
        """)

    else:

        st.caption("Enter your registered email to use customer support.")

    st.divider()

    if st.button("➕ Start New Chat", use_container_width=True):

        st.session_state.messages = []
        st.session_state.last_response = None
        st.rerun()

    st.html("""
    <div style="
        position:relative;
        margin-top:35px;
        background:rgba(255,255,255,0.08);
        border-radius:13px;
        padding:14px;
        text-align:center;">

        <div style="font-weight:700;">
            Powered by AI
        </div>

        <div style="font-size:12px;color:#C4B5FD;">
            Groq · RAG · SQLite
        </div>

    </div>
    """)


# =====================================================
# 6. LOAD DASHBOARD COUNTS
# =====================================================

counts = get_counts()

orders_df = load_data("""
    SELECT
        o.order_id,
        c.name AS customer,
        c.email,
        o.product_name,
        o.order_date,
        o.delivery_status

    FROM orders o

    JOIN customers c
    ON o.customer_id = c.customer_id

    ORDER BY o.order_id DESC
""")

tickets_df = load_data("""
    SELECT
        t.ticket_id,
        c.name AS customer,
        c.email,
        t.order_id,
        t.subject,
        t.description,
        t.status,
        t.priority

    FROM tickets t

    JOIN customers c
    ON t.customer_id = c.customer_id

    ORDER BY t.ticket_id DESC
""")

activity = get_recent_activity(50)

activity_df = pd.DataFrame(activity)


# =====================================================
# 7. OVERVIEW PAGE
# =====================================================

if page == "🏠 Overview":

    st.html("""
    <div class="hero">

        <div style="font-size:13px;font-weight:700;">
            ✨ YOUR AI CUSTOMER SUPPORT WORKSPACE
        </div>

        <h1>Welcome to SupportDesk AI</h1>

        <p>
            Manage customers, track orders and deliver
            intelligent customer support from one place.
        </p>

    </div>
    """)

    show_header(
        "Business Overview",
        "Here is what's happening in your support system."
    )

    col1, col2, col3 = st.columns(3)

    metric_card(
        col1,
        "Total Customers",
        counts["customers"],
        "👥",
        "#7C3AED"
    )

    metric_card(
        col2,
        "Total Orders",
        counts["orders"],
        "📦",
        "#2563EB"
    )

    metric_card(
        col3,
        "Support Tickets",
        counts["tickets"],
        "🎫",
        "#DB2777"
    )

    st.write("")

    left, right = st.columns([1.4, 1])

    with left:

        st.html(
            '<div class="custom-card">')

        st.subheader("📈 Order Status Overview")

        if not orders_df.empty:

            status_counts = (
                orders_df["delivery_status"]
                .value_counts()
            )

            st.bar_chart(
                status_counts,
                color="#7C3AED"
            )

        else:

            st.info("No orders available.")

        st.html("</div>")

    with right:

        st.html(
            '<div class="custom-card">')

        st.subheader("🎫 Ticket Status")

        if not tickets_df.empty:

            ticket_counts = (
                tickets_df["status"]
                .value_counts()
            )

            st.bar_chart(
                ticket_counts,
                color="#06B6D4"
            )

        else:

            st.info("No support tickets available.")

        st.html("</div>")

    st.subheader("🕒 Latest Orders")

    st.dataframe(
        orders_df.head(8),
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# 8. AI ASSISTANT PAGE
# =====================================================

elif page == "💬 AI Assistant":

    show_header(
        "AI Customer Assistant",
        "Chat with your intelligent customer support assistant."
    )

    st.html("""
    <div class="hero">

        <div style="font-size:40px;">🤖</div>

        <h1>How can I help you today?</h1>

        <p>
            Ask me about your orders, delivery,
            refunds or support tickets.
        </p>

    </div>
    """)

    if not email or "@" not in email:

        st.warning(
            "Please enter your registered email address in the sidebar."
        )

    else:

        st.success(f"Customer email: {email}")

        # Display chat history

        for message in st.session_state.messages:

            with st.chat_message(
                message["role"],
                avatar="👤" if message["role"] == "user" else "🤖"
            ):

                st.html(message["content"])

                if message.get("sources"):

                    with st.expander("📚 Knowledge Sources"):

                        for source in message["sources"]:

                            st.write("📄", source)

                if message.get("activity"):

                    with st.expander("🔧 AI Tool Activity"):

                        for item in message["activity"]:

                            st.write(
                                "**Tool:**",
                                item["tool"]
                            )

                            st.json(item["result"])

        # Customer message input

        prompt = st.chat_input(
            "Type your question here..."
        )

        if prompt:

            st.session_state.messages.append({
                "role": "user",
                "content": prompt
            })

            save_message(
                email,
                "user",
                prompt
            )

            with st.spinner("🤖 AI is thinking..."):

                result = run_agent(
                    prompt,
                    email
                )

            answer = result["answer"]

            assistant_message = {
                "role": "assistant",
                "content": answer,
                "sources": result["sources"],
                "activity": result["tool_activity"]
            }

            st.session_state.messages.append(
                assistant_message
            )

            save_message(
                email,
                "assistant",
                answer
            )

            st.rerun()


# =====================================================
# 9. ORDERS PAGE
# =====================================================

elif page == "📦 Orders":

    show_header(
        "Order Management",
        "View and track all customer orders."
    )

    col1, col2, col3 = st.columns(3)

    metric_card(
        col1,
        "Total Orders",
        len(orders_df),
        "📦",
        "#2563EB"
    )

    metric_card(
        col2,
        "Shipped Orders",
        len(
            orders_df[
                orders_df["delivery_status"] == "Shipped"
            ]
        ),
        "🚚",
        "#D97706"
    )

    metric_card(
        col3,
        "Delivered Orders",
        len(
            orders_df[
                orders_df["delivery_status"] == "Delivered"
            ]
        ),
        "✅",
        "#059669"
    )

    st.write("")

    search = st.text_input(
        "🔎 Search by customer email or product"
    )

    status_filter = st.selectbox(
        "Filter delivery status",
        [
            "All",
            "Processing",
            "Shipped",
            "Delivered"
        ]
    )

    filtered_orders = orders_df.copy()

    if search:

        filtered_orders = filtered_orders[
            filtered_orders["email"].str.contains(
                search,
                case=False,
                na=False
            )
            |
            filtered_orders["product_name"].str.contains(
                search,
                case=False,
                na=False
            )
        ]

    if status_filter != "All":

        filtered_orders = filtered_orders[
            filtered_orders["delivery_status"] == status_filter
        ]

    st.subheader("📋 Orders Database")

    st.dataframe(
        filtered_orders,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Showing {len(filtered_orders)} orders."
    )


# =====================================================
# 10. SUPPORT TICKETS PAGE
# =====================================================

elif page == "🎫 Support Tickets":

    show_header(
        "Customer Support Tickets",
        "Monitor customer complaints and support requests."
    )

    col1, col2, col3 = st.columns(3)

    metric_card(
        col1,
        "Total Tickets",
        len(tickets_df),
        "🎫",
        "#7C3AED"
    )

    metric_card(
        col2,
        "Open Tickets",
        len(
            tickets_df[
                tickets_df["status"] == "Open"
            ]
        ),
        "🔴",
        "#DC2626"
    )

    metric_card(
        col3,
        "Resolved Tickets",
        len(
            tickets_df[
                tickets_df["status"] == "Resolved"
            ]
        ),
        "✅",
        "#059669"
    )

    st.write("")

    status_filter = st.selectbox(
        "Filter by ticket status",
        [
            "All",
            "Open",
            "In Progress",
            "Resolved"
        ]
    )

    priority_filter = st.selectbox(
        "Filter by priority",
        [
            "All",
            "Low",
            "Normal",
            "High"
        ]
    )

    filtered_tickets = tickets_df.copy()

    if status_filter != "All":

        filtered_tickets = filtered_tickets[
            filtered_tickets["status"] == status_filter
        ]

    if priority_filter != "All":

        filtered_tickets = filtered_tickets[
            filtered_tickets["priority"] == priority_filter
        ]

    st.subheader("📋 Ticket Records")

    st.dataframe(
        filtered_tickets,
        use_container_width=True,
        hide_index=True
    )

    st.write("")

    st.subheader("🔍 Ticket Details")

    if not tickets_df.empty:

        selected_ticket = st.selectbox(
            "Select Ticket ID",
            tickets_df["ticket_id"].tolist()
        )

        ticket = tickets_df[
            tickets_df["ticket_id"] == selected_ticket
        ].iloc[0]

        st.markdown(f"""
        <div class="custom-card">

            <div style="color:#7C3AED;font-weight:700;">
                TICKET #{ticket['ticket_id']}
            </div>

            <h3>{ticket['subject']}</h3>

            <p style="color:#64748B;">
                Customer: {ticket['customer']}
            </p>

            <p>{ticket['description']}</p>

            <p>
                Status: <b>{ticket['status']}</b>
            </p>

            <p>
                Priority: <b>{ticket['priority']}</b>
            </p>

        </div>
        """)

    else:

        st.info("No tickets available.")


# =====================================================
# 11. ANALYTICS PAGE
# =====================================================

elif page == "📊 Analytics":

    show_header(
        "Business Analytics",
        "Understand your customer support performance."
    )

    col1, col2, col3 = st.columns(3)

    metric_card(
        col1,
        "Customers",
        counts["customers"],
        "👥",
        "#7C3AED"
    )

    metric_card(
        col2,
        "Orders",
        counts["orders"],
        "📦",
        "#2563EB"
    )

    metric_card(
        col3,
        "Tickets",
        counts["tickets"],
        "🎫",
        "#DB2777"
    )

    st.write("")

    left, right = st.columns(2)

    with left:

        st.html(
            '<div class="custom-card">')

        st.subheader("🚚 Delivery Performance")

        if not orders_df.empty:

            delivery_data = (
                orders_df["delivery_status"]
                .value_counts()
            )

            st.bar_chart(
                delivery_data,
                color="#2563EB"
            )

        else:

            st.info("No delivery information.")

        st.html("</div>")

    with right:

        st.html(
            '<div class="custom-card">')

        st.subheader("🎫 Support Performance")

        if not tickets_df.empty:

            ticket_data = (
                tickets_df["status"]
                .value_counts()
            )

            st.bar_chart(
                ticket_data,
                color="#A855F7"
            )

        else:

            st.info("No ticket information.")

        st.html("</div>")

    st.write("")

    st.subheader("⭐ Ticket Priority Distribution")

    if not tickets_df.empty:

        priority_data = (
            tickets_df["priority"]
            .value_counts()
        )

        st.bar_chart(
            priority_data,
            color="#EC4899"
        )

    st.subheader("📦 Most Popular Products")

    if not orders_df.empty:

        products = (
            orders_df["product_name"]
            .value_counts()
        )

        st.bar_chart(
            products,
            color="#06B6D4"
        )


# =====================================================
# 12. ACTIVITY LOGS PAGE
# =====================================================

elif page == "⚙️ Activity Logs":

    show_header(
        "System Activity Logs",
        "Monitor actions performed by your AI support system."
    )

    if not activity_df.empty:

        col1, col2 = st.columns(2)

        metric_card(
            col1,
            "Recorded Activities",
            len(activity_df),
            "📋",
            "#7C3AED"
        )

        metric_card(
            col2,
            "Successful Actions",
            len(
                activity_df[
                    activity_df["outcome"] == "Success"
                ]
            ),
            "✅",
            "#059669"
        )

        st.write("")

        st.subheader("📜 Activity History")

        st.dataframe(
            activity_df,
            use_container_width=True,
            hide_index=True
        )

        if "action" in activity_df.columns:

            st.subheader("📊 Activity Distribution")

            st.bar_chart(
                activity_df["action"].value_counts(),
                color="#7C3AED"
            )

    else:

        st.info(
            "No activity has been recorded yet. "
            "Activities will appear when customers use the system."
        )


# =====================================================
# 13. FOOTER
# =====================================================

st.html("""
<br><br>

<div style="
    text-align:center;
    padding:20px;
    border-top:1px solid #E5E7F5;
    color:#94A3B8;
">

    <div style="
        font-size:20px;
        font-weight:800;
        color:#6D28D9;">
        🤖 SupportDesk AI
    </div>

    <p>
        Intelligent Customer Support Platform
    </p>

    <p style="font-size:12px;">
        Powered by Python · Streamlit · Groq · RAG · SQLite
    </p>

    <p style="font-size:11px;">
        AI Capstone Project
    </p>

</div>
""")
