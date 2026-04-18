import streamlit as st
import json
import os
from datetime import datetime, date

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="To-Do List",
    page_icon="✅",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;500;600;700&family=Inter:wght@300;400;500&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.stApp { background: #f0ede8; }

section[data-testid="stSidebar"] {
    background: #1c1c1e;
}
section[data-testid="stSidebar"] * { color: #d4d0c8 !important; }
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 { color: #fff !important; }
section[data-testid="stSidebar"] .stRadio label { font-size: 14px; padding: 5px 0; }

div[data-testid="metric-container"] {
    background: #fff;
    border: 1px solid #ddd9d0;
    border-radius: 14px;
    padding: 14px 18px;
}

.stButton > button {
    font-family: 'Inter', sans-serif !important;
    border-radius: 9px !important;
    font-weight: 500 !important;
    transition: all 0.15s ease !important;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 14px rgba(0,0,0,0.12) !important;
}

/* Task card */
.task-card {
    background: #fff;
    border: 1px solid #ddd9d0;
    border-radius: 14px;
    padding: 16px 20px;
    margin-bottom: 10px;
    transition: box-shadow 0.2s;
    position: relative;
}
.task-card:hover { box-shadow: 0 4px 18px rgba(0,0,0,0.07); }
.task-card.done { opacity: 0.55; }
.task-title {
    font-family: 'Syne', sans-serif;
    font-size: 16px;
    font-weight: 600;
    color: #1c1c1e;
    margin-bottom: 4px;
}
.task-title.done-text { text-decoration: line-through; color: #888; }
.task-desc { font-size: 13px; color: #7a7670; margin-bottom: 8px; line-height: 1.5; }
.task-meta { font-size: 12px; color: #a09c96; }

/* Priority badges */
.badge {
    display: inline-block;
    font-size: 11px;
    font-weight: 600;
    border-radius: 20px;
    padding: 3px 10px;
    margin-right: 6px;
    font-family: 'Inter', sans-serif;
    letter-spacing: 0.03em;
}
.badge-high    { background: #fee2e2; color: #b91c1c; }
.badge-medium  { background: #fef3c7; color: #92400e; }
.badge-low     { background: #dcfce7; color: #166534; }
.badge-done    { background: #ede9fe; color: #5b21b6; }
.badge-pending { background: #e0f2fe; color: #075985; }
.badge-cat     { background: #f3f4f6; color: #374151; }

.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 26px;
    font-weight: 700;
    color: #1c1c1e;
    margin-bottom: 2px;
}
.section-sub { font-size: 14px; color: #9b9a95; margin-bottom: 20px; }
.divider { border: none; border-top: 1px solid #ddd9d0; margin: 18px 0; }
.flash-ok {
    background: #ecfdf5; border: 1px solid #6ee7b7;
    border-radius: 10px; padding: 11px 16px;
    color: #065f46; font-weight: 500; margin-bottom: 14px;
}
.flash-err {
    background: #fef2f2; border: 1px solid #fca5a5;
    border-radius: 10px; padding: 11px 16px;
    color: #991b1b; font-weight: 500; margin-bottom: 14px;
}
.empty-state { text-align: center; padding: 60px 20px; color: #a09c96; }
.empty-icon { font-size: 52px; margin-bottom: 12px; }
.progress-bar-bg {
    background: #e5e2dc; border-radius: 99px;
    height: 8px; margin: 8px 0 14px;
}
.progress-bar-fill {
    background: linear-gradient(90deg, #6366f1, #8b5cf6);
    height: 8px; border-radius: 99px;
    transition: width 0.4s ease;
}
</style>
""", unsafe_allow_html=True)

# ── Data ──────────────────────────────────────────────────────────────────────
DATA_FILE = "todos.json"

def load_tasks():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_tasks():
    with open(DATA_FILE, "w") as f:
        json.dump(st.session_state.tasks, f, indent=2, default=str)

if "tasks" not in st.session_state:
    st.session_state.tasks = load_tasks()

CATEGORIES   = ["General", "Work", "Personal", "Shopping", "Health", "Study", "Other"]
PRIORITIES   = ["High", "Medium", "Low"]
PRIORITY_MAP = {"High": "badge-high", "Medium": "badge-medium", "Low": "badge-low"}

def new_id():
    return str(datetime.now().timestamp()).replace(".", "")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ✅ To-Do List")
    st.markdown("---")
    tasks = st.session_state.tasks
    total    = len(tasks)
    done     = sum(1 for t in tasks if t["done"])
    pending  = total - done
    pct      = int((done / total) * 100) if total else 0
    st.markdown(f"**{done}/{total}** tasks completed")
    st.markdown(f"""
    <div class="progress-bar-bg">
      <div class="progress-bar-fill" style="width:{pct}%"></div>
    </div>
    """, unsafe_allow_html=True)
    st.caption(f"{pct}% done · {pending} pending")
    st.markdown("---")
    page = st.radio("Navigate", [
        "📋 All Tasks",
        "➕ Add Task",
        "✏️ Update Task",
        "🔍 Search & Filter",
        "🗑️ Delete Task",
        "📊 Dashboard",
    ])
    st.markdown("---")
    st.caption("Task 6 — To-Do List App")

page = page.split(" ", 1)[1]

# Flash
if st.session_state.get("flash"):
    st.markdown(f'<div class="flash-ok">{st.session_state.flash}</div>', unsafe_allow_html=True)
    st.session_state.flash = None

# Confirm delete
if st.session_state.get("confirm_delete_id"):
    tid = st.session_state.confirm_delete_id
    task = next((t for t in st.session_state.tasks if t["id"] == tid), None)
    if task:
        st.warning(f"⚠️ Delete **\"{task['title']}\"**? This cannot be undone.")
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Yes, delete", type="primary", use_container_width=True):
                st.session_state.tasks = [t for t in st.session_state.tasks if t["id"] != tid]
                save_tasks()
                st.session_state.confirm_delete_id = None
                st.session_state.flash = "🗑️ Task deleted."
                st.rerun()
        with c2:
            if st.button("Cancel", use_container_width=True):
                st.session_state.confirm_delete_id = None
                st.rerun()
    st.stop()

# ── Helper: render task card ──────────────────────────────────────────────────
def render_task(task, show_actions=True):
    done_cls  = "done" if task["done"] else ""
    title_cls = "done-text" if task["done"] else ""
    prio_cls  = PRIORITY_MAP.get(task["priority"], "badge-low")
    status_badge = '<span class="badge badge-done">✔ Done</span>' if task["done"] else '<span class="badge badge-pending">⏳ Pending</span>'
    desc_html = f'<div class="task-desc">{task["description"]}</div>' if task.get("description") else ""
    due_html  = f' · 📅 Due: <b>{task["due_date"]}</b>' if task.get("due_date") else ""
    cat_html  = f'<span class="badge badge-cat">{task.get("category","General")}</span>' if task.get("category") else ""

    col_card, col_btn = st.columns([5, 1])
    with col_card:
        st.markdown(f"""
        <div class="task-card {done_cls}">
            <div class="task-title {title_cls}">{task['title']}</div>
            {desc_html}
            <div>
                <span class="badge {prio_cls}">{task['priority']}</span>
                {cat_html}
                {status_badge}
            </div>
            <div class="task-meta" style="margin-top:8px;">Added {task.get('added','')} {due_html}</div>
        </div>
        """, unsafe_allow_html=True)
    if show_actions:
        with col_btn:
            st.write("")
            st.write("")
            label = "☑️" if not task["done"] else "↩️"
            tip   = "Mark done" if not task["done"] else "Mark pending"
            if st.button(label, key=f"tog_{task['id']}", help=tip):
                task["done"] = not task["done"]
                save_tasks()
                st.rerun()
            if st.button("✏️", key=f"edit_{task['id']}", help="Edit"):
                st.session_state.edit_id = task["id"]
                st.session_state.page_override = "Update Task"
                st.rerun()
            if st.button("🗑️", key=f"del_{task['id']}", help="Delete"):
                st.session_state.confirm_delete_id = task["id"]
                st.rerun()

# page override from edit button
if st.session_state.get("page_override"):
    page = st.session_state.page_override
    st.session_state.page_override = None

# ═══════════════════════════════════════════════════════════
# PAGE: ALL TASKS
# ═══════════════════════════════════════════════════════════
if page == "All Tasks":
    st.markdown('<div class="section-title">All Tasks</div>', unsafe_allow_html=True)

    tasks = st.session_state.tasks
    if not tasks:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">📭</div>
            <div>No tasks yet — add your first one!</div>
        </div>""", unsafe_allow_html=True)
    else:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total",   total)
        m2.metric("Done",    done)
        m3.metric("Pending", pending)
        high = sum(1 for t in tasks if t["priority"] == "High" and not t["done"])
        m4.metric("High Priority", high)

        st.markdown("<hr class='divider'>", unsafe_allow_html=True)
        fcol1, fcol2 = st.columns(2)
        with fcol1:
            filter_status = st.selectbox("Status", ["All", "Pending", "Done"], label_visibility="collapsed")
        with fcol2:
            filter_prio = st.selectbox("Priority", ["All Priorities", "High", "Medium", "Low"], label_visibility="collapsed")

        filtered = tasks
        if filter_status == "Pending":  filtered = [t for t in filtered if not t["done"]]
        if filter_status == "Done":     filtered = [t for t in filtered if t["done"]]
        if filter_prio != "All Priorities": filtered = [t for t in filtered if t["priority"] == filter_prio]

        # Sort: pending first, then by priority
        prio_order = {"High": 0, "Medium": 1, "Low": 2}
        filtered = sorted(filtered, key=lambda t: (t["done"], prio_order.get(t["priority"], 3)))

        st.markdown(f"Showing **{len(filtered)}** task(s)")
        for task in filtered:
            render_task(task)

# ═══════════════════════════════════════════════════════════
# PAGE: ADD TASK
# ═══════════════════════════════════════════════════════════
elif page == "Add Task":
    st.markdown('<div class="section-title">Add New Task</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Fill in the details to create a task.</div>', unsafe_allow_html=True)

    with st.form("add_form", clear_on_submit=True):
        title = st.text_input("Task Title *", placeholder="e.g. Complete Python assignment")
        desc  = st.text_area("Description", placeholder="Optional — any extra details...", height=90)

        c1, c2, c3 = st.columns(3)
        with c1: priority = st.selectbox("Priority", PRIORITIES)
        with c2: category = st.selectbox("Category", CATEGORIES)
        with c3: due_date = st.date_input("Due Date (optional)", value=None)

        submitted = st.form_submit_button("➕ Add Task", use_container_width=True, type="primary")
        if submitted:
            if not title.strip():
                st.markdown('<div class="flash-err">❌ Task title is required.</div>', unsafe_allow_html=True)
            else:
                st.session_state.tasks.append({
                    "id":          new_id(),
                    "title":       title.strip(),
                    "description": desc.strip(),
                    "priority":    priority,
                    "category":    category,
                    "due_date":    str(due_date) if due_date else "",
                    "done":        False,
                    "added":       datetime.now().strftime("%d %b %Y"),
                })
                save_tasks()
                st.session_state.flash = f"✅ Task '{title.strip()}' added!"
                st.rerun()

# ═══════════════════════════════════════════════════════════
# PAGE: UPDATE TASK
# ═══════════════════════════════════════════════════════════
elif page == "Update Task":
    st.markdown('<div class="section-title">Update Task</div>', unsafe_allow_html=True)
    tasks = st.session_state.tasks
    if not tasks:
        st.info("No tasks to update. Add some first!")
    else:
        edit_id = st.session_state.get("edit_id")
        ids     = [t["id"] for t in tasks]
        default = ids.index(edit_id) if edit_id and edit_id in ids else 0

        selected_id = st.selectbox(
            "Select task",
            options=ids,
            format_func=lambda x: next(t["title"] for t in tasks if t["id"] == x),
            index=default,
        )
        st.session_state.edit_id = None
        task = next(t for t in tasks if t["id"] == selected_id)

        st.markdown("<hr class='divider'>", unsafe_allow_html=True)
        with st.form("update_form"):
            title = st.text_input("Task Title *", value=task["title"])
            desc  = st.text_area("Description", value=task.get("description",""), height=90)

            c1, c2, c3 = st.columns(3)
            with c1:
                prio_idx = PRIORITIES.index(task["priority"]) if task["priority"] in PRIORITIES else 1
                priority = st.selectbox("Priority", PRIORITIES, index=prio_idx)
            with c2:
                cat_idx  = CATEGORIES.index(task.get("category","General")) if task.get("category","General") in CATEGORIES else 0
                category = st.selectbox("Category", CATEGORIES, index=cat_idx)
            with c3:
                try:
                    existing_due = date.fromisoformat(task["due_date"]) if task.get("due_date") else None
                except:
                    existing_due = None
                due_date = st.date_input("Due Date", value=existing_due)

            done = st.checkbox("Mark as completed", value=task["done"])
            submitted = st.form_submit_button("💾 Save Changes", use_container_width=True, type="primary")
            if submitted:
                if not title.strip():
                    st.markdown('<div class="flash-err">❌ Title cannot be empty.</div>', unsafe_allow_html=True)
                else:
                    task.update({
                        "title":       title.strip(),
                        "description": desc.strip(),
                        "priority":    priority,
                        "category":    category,
                        "due_date":    str(due_date) if due_date else "",
                        "done":        done,
                    })
                    save_tasks()
                    st.session_state.flash = f"✅ '{title.strip()}' updated!"
                    st.rerun()

# ═══════════════════════════════════════════════════════════
# PAGE: SEARCH & FILTER
# ═══════════════════════════════════════════════════════════
elif page == "Search & Filter":
    st.markdown('<div class="section-title">Search & Filter</div>', unsafe_allow_html=True)
    tasks = st.session_state.tasks

    c1, c2, c3 = st.columns(3)
    with c1: query    = st.text_input("🔍 Search", placeholder="Task title or description...")
    with c2: f_cat    = st.selectbox("Category",  ["All"] + CATEGORIES)
    with c3: f_prio   = st.selectbox("Priority",  ["All"] + PRIORITIES)

    results = tasks
    if query.strip():
        q = query.strip().lower()
        results = [t for t in results if q in t["title"].lower() or q in t.get("description","").lower()]
    if f_cat  != "All": results = [t for t in results if t.get("category") == f_cat]
    if f_prio != "All": results = [t for t in results if t["priority"]     == f_prio]

    st.markdown(f"**{len(results)}** result(s)")
    st.markdown("<hr class='divider'>", unsafe_allow_html=True)
    if results:
        for task in results:
            render_task(task)
    else:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">🔎</div>
            <div>No tasks matched your search.</div>
        </div>""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════
# PAGE: DELETE TASK
# ═══════════════════════════════════════════════════════════
elif page == "Delete Task":
    st.markdown('<div class="section-title">Delete Task</div>', unsafe_allow_html=True)
    tasks = st.session_state.tasks
    if not tasks:
        st.info("No tasks to delete.")
    else:
        ids = [t["id"] for t in tasks]
        selected_id = st.selectbox(
            "Select task to delete",
            options=ids,
            format_func=lambda x: next(t["title"] for t in tasks if t["id"] == x),
        )
        task = next(t for t in tasks if t["id"] == selected_id)
        st.markdown("<hr class='divider'>", unsafe_allow_html=True)
        render_task(task, show_actions=False)
        st.error(f"⚠️ Deleting **\"{task['title']}\"** is permanent.")
        if st.button("🗑️ Delete This Task", type="primary", use_container_width=True):
            st.session_state.confirm_delete_id = selected_id
            st.rerun()

        st.markdown("<hr class='divider'>", unsafe_allow_html=True)
        st.markdown("#### 🧹 Bulk Actions")
        if st.button("Delete all completed tasks", use_container_width=True):
            before = len(st.session_state.tasks)
            st.session_state.tasks = [t for t in st.session_state.tasks if not t["done"]]
            removed = before - len(st.session_state.tasks)
            save_tasks()
            st.session_state.flash = f"🗑️ Removed {removed} completed task(s)."
            st.rerun()

# ═══════════════════════════════════════════════════════════
# PAGE: DASHBOARD
# ═══════════════════════════════════════════════════════════
elif page == "Dashboard":
    st.markdown('<div class="section-title">Dashboard</div>', unsafe_allow_html=True)
    tasks = st.session_state.tasks
    if not tasks:
        st.info("No tasks yet. Add some to see your dashboard!")
    else:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Tasks", total)
        m2.metric("Completed",   done)
        m3.metric("Pending",     pending)
        m4.metric("% Complete",  f"{pct}%")

        st.markdown("<hr class='divider'>", unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### By Priority")
            for p in PRIORITIES:
                count = sum(1 for t in tasks if t["priority"] == p)
                bar_w = int((count / total) * 100) if total else 0
                color = {"High":"#ef4444","Medium":"#f59e0b","Low":"#22c55e"}[p]
                st.markdown(f"""
                <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px">
                    <span style="width:64px;font-size:13px;color:#555">{p}</span>
                    <div style="flex:1;background:#e5e2dc;border-radius:99px;height:10px">
                        <div style="width:{bar_w}%;background:{color};height:10px;border-radius:99px"></div>
                    </div>
                    <span style="font-size:13px;font-weight:600;color:#1c1c1e;width:24px">{count}</span>
                </div>
                """, unsafe_allow_html=True)

        with c2:
            st.markdown("#### By Category")
            for cat in CATEGORIES:
                count = sum(1 for t in tasks if t.get("category") == cat)
                if count == 0: continue
                bar_w = int((count / total) * 100) if total else 0
                st.markdown(f"""
                <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px">
                    <span style="width:72px;font-size:12px;color:#555;overflow:hidden;white-space:nowrap">{cat}</span>
                    <div style="flex:1;background:#e5e2dc;border-radius:99px;height:10px">
                        <div style="width:{bar_w}%;background:#6366f1;height:10px;border-radius:99px"></div>
                    </div>
                    <span style="font-size:13px;font-weight:600;color:#1c1c1e;width:24px">{count}</span>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<hr class='divider'>", unsafe_allow_html=True)
        st.markdown("#### ⚡ High Priority Pending")
        urgent = [t for t in tasks if t["priority"] == "High" and not t["done"]]
        if urgent:
            for t in urgent: render_task(t)
        else:
            st.success("🎉 No urgent pending tasks!")