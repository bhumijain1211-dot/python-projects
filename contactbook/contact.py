import streamlit as st
import json
import os
import re
from datetime import datetime

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Contact Book",
    page_icon="📒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

/* Background */
.stApp {
    background: #f5f4f0;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #1a1a2e;
    border-right: none;
}
section[data-testid="stSidebar"] * {
    color: #e8e6df !important;
}
section[data-testid="stSidebar"] .stRadio label {
    color: #e8e6df !important;
    font-size: 15px;
    padding: 6px 0;
}
section[data-testid="stSidebar"] h1, 
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #ffffff !important;
}

/* Metric cards */
div[data-testid="metric-container"] {
    background: #ffffff;
    border: 1px solid #e2e0d8;
    border-radius: 12px;
    padding: 16px 20px;
}

/* Inputs */
input, textarea, select {
    font-family: 'DM Sans', sans-serif !important;
    border-radius: 8px !important;
}

/* Buttons */
.stButton > button {
    font-family: 'DM Sans', sans-serif !important;
    border-radius: 8px !important;
    font-weight: 500 !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0,0,0,0.15) !important;
}

/* Contact card */
.contact-card {
    background: #ffffff;
    border: 1px solid #e2e0d8;
    border-radius: 14px;
    padding: 18px 20px;
    margin-bottom: 12px;
    transition: box-shadow 0.2s;
}
.contact-card:hover {
    box-shadow: 0 4px 20px rgba(0,0,0,0.08);
}
.contact-avatar {
    width: 46px; height: 46px;
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    font-weight: 600;
    color: #fff;
    margin-right: 14px;
    vertical-align: middle;
}
.contact-name {
    font-size: 17px;
    font-weight: 600;
    color: #1a1a2e;
    display: inline-block;
    vertical-align: middle;
}
.contact-phone {
    font-family: 'DM Mono', monospace;
    font-size: 13px;
    color: #6b6a66;
    margin-top: 4px;
}
.contact-detail {
    font-size: 13px;
    color: #6b6a66;
    margin-top: 2px;
}
.badge {
    display: inline-block;
    background: #eef2ff;
    color: #4f46e5;
    font-size: 11px;
    font-weight: 500;
    border-radius: 20px;
    padding: 2px 10px;
    margin-top: 6px;
    font-family: 'DM Mono', monospace;
}
.section-title {
    font-size: 22px;
    font-weight: 600;
    color: #1a1a2e;
    margin-bottom: 4px;
}
.section-sub {
    font-size: 14px;
    color: #9b9a95;
    margin-bottom: 20px;
}
.success-banner {
    background: #ecfdf5;
    border: 1px solid #6ee7b7;
    border-radius: 10px;
    padding: 12px 16px;
    color: #065f46;
    font-weight: 500;
    margin-bottom: 16px;
}
.error-banner {
    background: #fef2f2;
    border: 1px solid #fca5a5;
    border-radius: 10px;
    padding: 12px 16px;
    color: #991b1b;
    font-weight: 500;
    margin-bottom: 16px;
}
.empty-state {
    text-align: center;
    padding: 60px 20px;
    color: #9b9a95;
}
.empty-icon { font-size: 48px; margin-bottom: 12px; }
.divider { border: none; border-top: 1px solid #e2e0d8; margin: 20px 0; }
</style>
""", unsafe_allow_html=True)

# ── Data persistence ──────────────────────────────────────────────────────────
DATA_FILE = "contacts.json"

def load_contacts():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

def save_contacts(contacts):
    with open(DATA_FILE, "w") as f:
        json.dump(contacts, f, indent=2)

if "contacts" not in st.session_state:
    st.session_state.contacts = load_contacts()

# ── Helpers ───────────────────────────────────────────────────────────────────
AVATAR_COLORS = [
    "#4f46e5","#0891b2","#059669","#d97706",
    "#dc2626","#7c3aed","#db2777","#0284c7",
]

def avatar_color(name):
    return AVATAR_COLORS[sum(ord(c) for c in name) % len(AVATAR_COLORS)]

def initials(name):
    parts = name.strip().split()
    return (parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")).upper()

def validate_phone(phone):
    return bool(re.match(r"^[\d\s\+\-\(\)]{7,15}$", phone))

def validate_email(email):
    if not email:
        return True
    return bool(re.match(r"^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$", email))

def render_contact_card(cid, contact, show_actions=True):
    col_info, col_btn = st.columns([5, 1])
    with col_info:
        color = avatar_color(contact["name"])
        ini = initials(contact["name"])
        email_str = f'<div class="contact-detail">✉️ {contact["email"]}</div>' if contact.get("email") else ""
        addr_str  = f'<div class="contact-detail">📍 {contact["address"]}</div>' if contact.get("address") else ""
        added_str = f'<span class="badge">Added {contact.get("added","")}</span>' if contact.get("added") else ""
        st.markdown(f"""
        <div class="contact-card">
            <span class="contact-avatar" style="background:{color}">{ini}</span>
            <span class="contact-name">{contact["name"]}</span>
            <div class="contact-phone">📞 {contact["phone"]}</div>
            {email_str}{addr_str}{added_str}
        </div>
        """, unsafe_allow_html=True)
    if show_actions:
        with col_btn:
            st.write("")
            st.write("")
            if st.button("✏️", key=f"edit_{cid}", help="Edit contact"):
                st.session_state.edit_id = cid
                st.session_state.page = "Update Contact"
                st.rerun()
            if st.button("🗑️", key=f"del_{cid}", help="Delete contact"):
                st.session_state.confirm_delete = cid
                st.rerun()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📒 Contact Book")
    st.markdown("---")
    total = len(st.session_state.contacts)
    st.markdown(f"**{total}** contact{'s' if total != 1 else ''} saved")
    st.markdown("---")
    page = st.radio(
        "Navigate",
        ["📋 View All Contacts", "➕ Add Contact", "🔍 Search Contact", "✏️ Update Contact", "🗑️ Delete Contact"],
        index=0,
    )
    st.session_state.page = page.split(" ", 1)[1]
    st.markdown("---")
    st.caption("Task 5 — Contact Book App")

page = st.session_state.get("page", "View All Contacts")

# ── Confirm delete modal ──────────────────────────────────────────────────────
if "confirm_delete" in st.session_state and st.session_state.confirm_delete:
    cid = st.session_state.confirm_delete
    name = st.session_state.contacts.get(cid, {}).get("name", "this contact")
    st.warning(f"⚠️ Are you sure you want to delete **{name}**?")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Yes, delete", type="primary", use_container_width=True):
            del st.session_state.contacts[cid]
            save_contacts(st.session_state.contacts)
            st.session_state.confirm_delete = None
            st.session_state.flash = f"🗑️ '{name}' deleted successfully."
            st.rerun()
    with c2:
        if st.button("Cancel", use_container_width=True):
            st.session_state.confirm_delete = None
            st.rerun()
    st.stop()

# Flash message
if "flash" in st.session_state and st.session_state.flash:
    st.markdown(f'<div class="success-banner">{st.session_state.flash}</div>', unsafe_allow_html=True)
    st.session_state.flash = None

# ── Pages ─────────────────────────────────────────────────────────────────────

# ── 1. VIEW ALL ───────────────────────────────────────────────────────────────
if page == "View All Contacts":
    st.markdown('<div class="section-title">All Contacts</div>', unsafe_allow_html=True)
    contacts = st.session_state.contacts

    if not contacts:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">📭</div>
            <div>No contacts yet. Add your first contact!</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Contacts", len(contacts))
        with_email = sum(1 for c in contacts.values() if c.get("email"))
        m2.metric("With Email", with_email)
        with_addr = sum(1 for c in contacts.values() if c.get("address"))
        m3.metric("With Address", with_addr)
        st.markdown("<hr class='divider'>", unsafe_allow_html=True)

        sort_opt = st.selectbox("Sort by", ["Name A–Z", "Name Z–A", "Recently Added"], label_visibility="collapsed")
        items = list(contacts.items())
        if sort_opt == "Name A–Z":
            items.sort(key=lambda x: x[1]["name"].lower())
        elif sort_opt == "Name Z–A":
            items.sort(key=lambda x: x[1]["name"].lower(), reverse=True)
        else:
            items.sort(key=lambda x: x[1].get("added",""), reverse=True)

        for cid, contact in items:
            render_contact_card(cid, contact)

# ── 2. ADD CONTACT ────────────────────────────────────────────────────────────
elif page == "Add Contact":
    st.markdown('<div class="section-title">Add New Contact</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Fill in the details below to save a new contact.</div>', unsafe_allow_html=True)

    with st.form("add_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            name  = st.text_input("Full Name *", placeholder="e.g. Riya Sharma")
            phone = st.text_input("Phone Number *", placeholder="e.g. +91 98765 43210")
        with c2:
            email   = st.text_input("Email Address", placeholder="e.g. riya@email.com")
            address = st.text_input("Address", placeholder="e.g. Mumbai, Maharashtra")

        submitted = st.form_submit_button("💾 Save Contact", use_container_width=True, type="primary")

        if submitted:
            errors = []
            if not name.strip():
                errors.append("Name is required.")
            if not phone.strip():
                errors.append("Phone number is required.")
            elif not validate_phone(phone):
                errors.append("Phone number looks invalid.")
            if email and not validate_email(email):
                errors.append("Email address looks invalid.")

            # Check duplicate phone
            for c in st.session_state.contacts.values():
                if c["phone"] == phone.strip():
                    errors.append(f"Phone number already exists for '{c['name']}'.")
                    break

            if errors:
                for e in errors:
                    st.markdown(f'<div class="error-banner">❌ {e}</div>', unsafe_allow_html=True)
            else:
                cid = str(datetime.now().timestamp())
                st.session_state.contacts[cid] = {
                    "name": name.strip(),
                    "phone": phone.strip(),
                    "email": email.strip(),
                    "address": address.strip(),
                    "added": datetime.now().strftime("%d %b %Y"),
                }
                save_contacts(st.session_state.contacts)
                st.session_state.flash = f"✅ '{name.strip()}' added successfully!"
                st.rerun()

# ── 3. SEARCH ─────────────────────────────────────────────────────────────────
elif page == "Search Contact":
    st.markdown('<div class="section-title">Search Contacts</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Search by name, phone, email, or address.</div>', unsafe_allow_html=True)

    query = st.text_input("🔍 Search", placeholder="Type a name or phone number...")

    if query.strip():
        q = query.strip().lower()
        results = {
            cid: c for cid, c in st.session_state.contacts.items()
            if q in c["name"].lower()
            or q in c["phone"]
            or q in c.get("email","").lower()
            or q in c.get("address","").lower()
        }
        st.markdown(f"**{len(results)}** result(s) found")
        st.markdown("<hr class='divider'>", unsafe_allow_html=True)
        if results:
            for cid, contact in results.items():
                render_contact_card(cid, contact)
        else:
            st.markdown("""
            <div class="empty-state">
                <div class="empty-icon">🔎</div>
                <div>No contacts matched your search.</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("Start typing to search your contacts.")

# ── 4. UPDATE ─────────────────────────────────────────────────────────────────
elif page == "Update Contact":
    st.markdown('<div class="section-title">Update Contact</div>', unsafe_allow_html=True)
    contacts = st.session_state.contacts

    if not contacts:
        st.info("No contacts to update. Add some first!")
    else:
        names = {cid: c["name"] for cid, c in contacts.items()}
        edit_id = st.session_state.get("edit_id")
        default_idx = list(names.keys()).index(edit_id) if edit_id and edit_id in names else 0

        selected_id = st.selectbox(
            "Select contact to edit",
            options=list(names.keys()),
            format_func=lambda x: names[x],
            index=default_idx,
        )
        st.session_state.edit_id = None

        contact = contacts[selected_id]
        st.markdown("<hr class='divider'>", unsafe_allow_html=True)

        with st.form("update_form"):
            c1, c2 = st.columns(2)
            with c1:
                name  = st.text_input("Full Name *", value=contact["name"])
                phone = st.text_input("Phone Number *", value=contact["phone"])
            with c2:
                email   = st.text_input("Email Address", value=contact.get("email",""))
                address = st.text_input("Address", value=contact.get("address",""))

            submitted = st.form_submit_button("💾 Update Contact", use_container_width=True, type="primary")

            if submitted:
                errors = []
                if not name.strip():  errors.append("Name is required.")
                if not phone.strip(): errors.append("Phone number is required.")
                elif not validate_phone(phone): errors.append("Phone number looks invalid.")
                if email and not validate_email(email): errors.append("Email looks invalid.")

                for cid, c in contacts.items():
                    if cid != selected_id and c["phone"] == phone.strip():
                        errors.append(f"Phone already exists for '{c['name']}'.")
                        break

                if errors:
                    for e in errors:
                        st.markdown(f'<div class="error-banner">❌ {e}</div>', unsafe_allow_html=True)
                else:
                    st.session_state.contacts[selected_id].update({
                        "name": name.strip(),
                        "phone": phone.strip(),
                        "email": email.strip(),
                        "address": address.strip(),
                    })
                    save_contacts(st.session_state.contacts)
                    st.session_state.flash = f"✅ '{name.strip()}' updated successfully!"
                    st.rerun()

# ── 5. DELETE ─────────────────────────────────────────────────────────────────
elif page == "Delete Contact":
    st.markdown('<div class="section-title">Delete Contact</div>', unsafe_allow_html=True)
    contacts = st.session_state.contacts

    if not contacts:
        st.info("No contacts to delete.")
    else:
        names = {cid: c["name"] for cid, c in contacts.items()}
        selected_id = st.selectbox(
            "Select contact to delete",
            options=list(names.keys()),
            format_func=lambda x: names[x],
        )
        contact = contacts[selected_id]
        st.markdown("<hr class='divider'>", unsafe_allow_html=True)
        render_contact_card(selected_id, contact, show_actions=False)

        st.error(f"⚠️ Deleting **{contact['name']}** is permanent and cannot be undone.")
        if st.button("🗑️ Delete This Contact", type="primary", use_container_width=True):
            st.session_state.confirm_delete = selected_id
            st.rerun()