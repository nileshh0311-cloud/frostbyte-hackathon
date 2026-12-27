import sqlite3
from pathlib import Path
from datetime import datetime
import pandas as pd
import plotly.express as px
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "hackathon.db"
CRITERIA = ["innovation", "technical", "presentation", "impact"]

st.set_page_config(
    page_title="FROSTBYTE | Hackathon Command Centre",
    page_icon="❄️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- THEME ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');
:root { --ice:#8bdcff; --cyan:#36c8f4; --navy:#071426; --panel:#10243b; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp {
 background:
 radial-gradient(ellipse at 12% 0%, rgba(39,151,214,.20), transparent 36%),
 radial-gradient(ellipse at 90% 8%, rgba(102,205,255,.12), transparent 30%),
 linear-gradient(145deg,#06111f 0%,#0a1b30 48%,#071426 100%);
 color:#edf7ff;
}
[data-testid="stHeader"] {background:rgba(4,14,27,.55);}
[data-testid="stSidebar"] {
 background:linear-gradient(180deg,#0b2036 0%,#081626 100%);
 border-right:1px solid rgba(139,220,255,.16);
}
.block-container {padding-top:2rem; padding-bottom:3rem; max-width:1500px;}
h1,h2,h3 {font-family:'Space Grotesk',sans-serif !important; letter-spacing:-.04em;}
.hero {
 padding:28px 32px; border-radius:24px; margin-bottom:22px;
 background:linear-gradient(115deg,rgba(25,77,111,.76),rgba(12,34,57,.78));
 border:1px solid rgba(139,220,255,.24);
 box-shadow:0 18px 60px rgba(0,0,0,.20), inset 0 1px rgba(255,255,255,.08);
 position:relative; overflow:hidden;
}
.hero:after {content:"❄"; position:absolute; right:34px; top:-35px; font-size:150px; color:rgba(139,220,255,.09);}
.eyebrow {color:#8bdcff; text-transform:uppercase; letter-spacing:.19em; font-size:11px; font-weight:700;}
.hero-title {font-family:'Space Grotesk'; font-size:38px; line-height:1.1; font-weight:700; margin:8px 0;}
.hero-sub {color:#b9d3e7; font-size:14px; max-width:680px;}
.metric {
 background:linear-gradient(145deg,rgba(20,51,78,.90),rgba(10,29,49,.94));
 border:1px solid rgba(139,220,255,.17); border-radius:18px;
 padding:18px 20px; min-height:112px;
 box-shadow:0 12px 35px rgba(0,0,0,.12);
}
.metric-label {font-size:11px; color:#9bbbd3; text-transform:uppercase; letter-spacing:.12em;}
.metric-value {font-family:'Space Grotesk'; font-size:30px; font-weight:700; color:#f2faff; margin-top:7px;}
.metric-note {font-size:11px; color:#70d7ff; margin-top:2px;}
.panel {
 background:rgba(13,34,56,.76); border:1px solid rgba(139,220,255,.15);
 border-radius:18px; padding:20px 22px; margin:10px 0 18px;
}
div[data-testid="stForm"] {background:rgba(13,34,56,.70); border:1px solid rgba(139,220,255,.16); padding:20px; border-radius:18px;}
.stButton>button, .stDownloadButton>button, button[kind="primary"] {
 border-radius:12px; border:1px solid rgba(139,220,255,.35);
 background:linear-gradient(110deg,#167eaa,#2469a2); color:white;
 font-weight:700; transition:all .2s ease;
}
.stButton>button:hover, .stDownloadButton>button:hover {border-color:#a5eaff; transform:translateY(-1px); box-shadow:0 8px 22px rgba(33,168,220,.20);}
input, textarea, [data-baseweb="select"]>div {background-color:#102943 !important; color:#edf7ff !important;}
label, .stCaption {color:#b9d3e7 !important;}
[data-testid="stDataFrame"] {border:1px solid rgba(139,220,255,.15); border-radius:14px; overflow:hidden;}
hr {border-color:rgba(139,220,255,.15);}
.small-muted {color:#91afc7; font-size:12px;}
div[data-testid="stAlert"] {border-radius:12px;}
footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

# ---------- DATABASE ----------
def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_conn() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS teams (
            team_id INTEGER PRIMARY KEY AUTOINCREMENT,
            team_name TEXT NOT NULL UNIQUE,
            project_title TEXT NOT NULL,
            member_names TEXT NOT NULL,
            contact TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS judges (
            judge_id INTEGER PRIMARY KEY AUTOINCREMENT,
            judge_name TEXT NOT NULL,
            organisation TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS scores (
            score_id INTEGER PRIMARY KEY AUTOINCREMENT,
            team_id INTEGER NOT NULL,
            judge_id INTEGER NOT NULL,
            innovation REAL NOT NULL CHECK(innovation BETWEEN 0 AND 10),
            technical REAL NOT NULL CHECK(technical BETWEEN 0 AND 10),
            presentation REAL NOT NULL CHECK(presentation BETWEEN 0 AND 10),
            impact REAL NOT NULL CHECK(impact BETWEEN 0 AND 10),
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(team_id, judge_id),
            FOREIGN KEY(team_id) REFERENCES teams(team_id) ON DELETE CASCADE,
            FOREIGN KEY(judge_id) REFERENCES judges(judge_id) ON DELETE CASCADE
        );
        """)
        conn.commit()

def query_df(sql, params=()):
    with get_conn() as conn:
        return pd.read_sql_query(sql, conn, params=params)

def execute(sql, params=()):
    with get_conn() as conn:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid

def leaderboard():
    return query_df("""
        SELECT t.team_id, t.team_name, t.project_title,
               COUNT(s.score_id) AS judges_scored,
               ROUND(AVG((s.innovation+s.technical+s.presentation+s.impact)/4.0),2) AS average_score,
               ROUND(AVG(s.innovation),2) AS innovation,
               ROUND(AVG(s.technical),2) AS technical,
               ROUND(AVG(s.presentation),2) AS presentation,
               ROUND(AVG(s.impact),2) AS impact,
               ROUND(SUM(s.innovation+s.technical+s.presentation+s.impact),2) AS total_points
        FROM teams t LEFT JOIN scores s ON t.team_id=s.team_id
        GROUP BY t.team_id
        ORDER BY average_score DESC, total_points DESC, t.team_name ASC
    """)

init_db()

# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown("<div style='font-family:Space Grotesk;font-size:25px;font-weight:700;color:#eaf8ff'>❄ FROSTBYTE</div><div class='small-muted'>HACKATHON COMMAND CENTRE</div>", unsafe_allow_html=True)
    st.markdown("---")
    page = st.radio("NAVIGATION", ["Command Centre", "Teams", "Judges", "Score Evaluation", "Leaderboard", "Analytics", "Data & Reports"], label_visibility="visible")
    st.markdown("---")
    st.markdown("<div class='eyebrow'>SYSTEM STATUS</div>", unsafe_allow_html=True)
    st.success("Database connected")
    st.caption(f"Local database · {DB_PATH.name}")
    st.markdown("---")
    st.caption("FROSTBYTE · Built for fairer judging")

teams = query_df("SELECT * FROM teams ORDER BY team_name")
judges = query_df("SELECT * FROM judges ORDER BY judge_name")
scores = query_df("""
    SELECT s.*, t.team_name, j.judge_name
    FROM scores s JOIN teams t ON s.team_id=t.team_id
    JOIN judges j ON s.judge_id=j.judge_id
""")
board = leaderboard()

def hero(kicker, title, subtitle):
    st.markdown(f"""<div class="hero"><div class="eyebrow">{kicker}</div>
    <div class="hero-title">{title}</div><div class="hero-sub">{subtitle}</div></div>""", unsafe_allow_html=True)

def metric_card(label, value, note="LIVE DATABASE"):
    st.markdown(f"""<div class="metric"><div class="metric-label">{label}</div>
    <div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>""", unsafe_allow_html=True)

def empty_state(message):
    st.info(message)

# ---------- PAGES ----------
if page == "Command Centre":
    hero("WINTER EDITION · ORGANISER VIEW", "The hackathon, under control.", "One place to register teams, coordinate judges, evaluate projects and reveal the leaderboard.")
    c1,c2,c3,c4 = st.columns(4)
    with c1: metric_card("Registered teams", len(teams), "TEAMS IN THE ARENA")
    with c2: metric_card("Active judges", len(judges), "READY TO EVALUATE")
    with c3: metric_card("Evaluations", len(scores), "SCORES SUBMITTED")
    with c4: metric_card("Average score", f"{scores[CRITERIA].to_numpy().mean():.1f}/10" if len(scores) else "—", "ACROSS ALL CRITERIA")
    left,right = st.columns([1.35,1])
    with left:
        st.markdown("### 🏆 Current leaderboard")
        if len(board):
            view = board[["team_name","project_title","judges_scored","average_score"]].head(5).copy()
            view.columns = ["Team","Project","Judges","Average / 10"]
            st.dataframe(view, use_container_width=True, hide_index=True)
        else: empty_state("Your leaderboard will appear here once teams receive scores.")
    with right:
        st.markdown("### ❄ Quick actions")
        if st.button("＋ Register a team", use_container_width=True): st.session_state["quick_page"]="Teams"
        if st.button("＋ Add a judge", use_container_width=True): st.session_state["quick_page"]="Judges"
        if st.button("✦ Evaluate a project", use_container_width=True): st.session_state["quick_page"]="Score Evaluation"
        if st.session_state.get("quick_page"):
            st.info(f"Choose **{st.session_state['quick_page']}** from the navigation menu.")
    st.markdown("### Evaluation coverage")
    if len(teams):
        coverage = query_df("""SELECT t.team_name, COUNT(s.score_id) AS evaluations
                               FROM teams t LEFT JOIN scores s ON t.team_id=s.team_id
                               GROUP BY t.team_id ORDER BY evaluations DESC""")
        fig = px.bar(coverage, x="team_name", y="evaluations", color="evaluations",
                     color_continuous_scale=["#24618c","#65d5ff"], template="plotly_dark")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=300,
                          coloraxis_showscale=False,xaxis_title="",yaxis_title="Judges scored")
        st.plotly_chart(fig,use_container_width=True)
    else: empty_state("Register your first team to start tracking evaluation coverage.")

elif page == "Teams":
    hero("REGISTRATION DESK", "Teams enter the arena.", "Create a clean record for every team. Team names must be unique.")
    tab1,tab2 = st.tabs(["＋ Register team","Team directory"])
    with tab1:
        with st.form("team_form", clear_on_submit=True):
            a,b = st.columns(2)
            team_name = a.text_input("Team name *", placeholder="e.g. Arctic Innovators")
            project = b.text_input("Project title *", placeholder="e.g. Glacier AI")
            members = st.text_area("Member names *", placeholder="Separate names with commas")
            contact = st.text_input("Team contact *", placeholder="Email or phone number")
            submitted = st.form_submit_button("Register team", type="primary", use_container_width=True)
            if submitted:
                if not all(x.strip() for x in [team_name,project,members,contact]):
                    st.error("Please complete all required fields.")
                else:
                    try:
                        execute("INSERT INTO teams(team_name,project_title,member_names,contact) VALUES(?,?,?,?)",
                                (team_name.strip(),project.strip(),members.strip(),contact.strip()))
                        st.success(f"Team '{team_name}' registered successfully.")
                        st.rerun()
                    except sqlite3.IntegrityError:
                        st.error("That team name is already registered. Use a unique team name.")
    with tab2:
        if len(teams):
            st.dataframe(teams.drop(columns=["created_at"],errors="ignore"),use_container_width=True,hide_index=True)
            with st.expander("Remove a team"):
                st.warning("Deleting a team also deletes its evaluation records.")
                chosen = st.selectbox("Select team",teams.team_id,format_func=lambda x: teams.loc[teams.team_id==x,"team_name"].iloc[0])
                if st.button("Delete selected team",type="secondary"):
                    execute("DELETE FROM teams WHERE team_id=?",(int(chosen),)); st.rerun()
        else: empty_state("No teams registered yet.")

elif page == "Judges":
    hero("JUDGING PANEL", "Meet the evaluation team.", "Register judges before assigning scores to projects.")
    tab1,tab2 = st.tabs(["＋ Add judge","Judge directory"])
    with tab1:
        with st.form("judge_form",clear_on_submit=True):
            name = st.text_input("Judge name *",placeholder="e.g. Dr. Alex Morgan")
            org = st.text_input("Organisation *",placeholder="e.g. Innovation Labs")
            submitted = st.form_submit_button("Add judge",type="primary",use_container_width=True)
            if submitted:
                if not name.strip() or not org.strip(): st.error("Both fields are required.")
                else:
                    execute("INSERT INTO judges(judge_name,organisation) VALUES(?,?)",(name.strip(),org.strip()))
                    st.success("Judge added successfully."); st.rerun()
    with tab2:
        if len(judges):
            st.dataframe(judges.drop(columns=["created_at"],errors="ignore"),use_container_width=True,hide_index=True)
            with st.expander("Remove a judge"):
                st.warning("Deleting a judge also deletes their submitted scores.")
                chosen = st.selectbox("Select judge",judges.judge_id,format_func=lambda x: judges.loc[judges.judge_id==x,"judge_name"].iloc[0])
                if st.button("Delete selected judge"):
                    execute("DELETE FROM judges WHERE judge_id=?",(int(chosen),)); st.rerun()
        else: empty_state("No judges added yet.")

elif page == "Score Evaluation":
    hero("PROJECT ASSESSMENT", "Every idea gets a fair score.", "Each judge can evaluate a team once. All four criteria are scored from 0 to 10.")
    if not len(teams) or not len(judges):
        st.warning("Register at least one team and one judge before recording evaluations.")
    else:
        with st.form("score_form"):
            a,b = st.columns(2)
            team_id = a.selectbox("Team",teams.team_id,format_func=lambda x: teams.loc[teams.team_id==x,"team_name"].iloc[0])
            judge_id = b.selectbox("Judge",judges.judge_id,format_func=lambda x: judges.loc[judges.judge_id==x,"judge_name"].iloc[0])
            st.markdown("#### Score each criterion")
            c1,c2,c3,c4 = st.columns(4)
            innovation = c1.number_input("Innovation",0.0,10.0,7.0,0.5)
            technical = c2.number_input("Technical",0.0,10.0,7.0,0.5)
            presentation = c3.number_input("Presentation",0.0,10.0,7.0,0.5)
            impact = c4.number_input("Impact",0.0,10.0,7.0,0.5)
            st.caption("The overall score is the average of the four criteria (maximum 10).")
            submitted = st.form_submit_button("Submit evaluation",type="primary",use_container_width=True)
            if submitted:
                try:
                    execute("""INSERT INTO scores(team_id,judge_id,innovation,technical,presentation,impact)
                               VALUES(?,?,?,?,?,?)""",(int(team_id),int(judge_id),innovation,technical,presentation,impact))
                    st.success("Evaluation saved. The leaderboard has been recalculated.")
                    st.rerun()
                except sqlite3.IntegrityError as e:
                    if "UNIQUE" in str(e): st.error("This judge has already scored this team. Duplicate evaluations are blocked.")
                    else: st.error(f"Could not save evaluation: {e}")
        st.markdown("### Submitted evaluations")
        if len(scores):
            st.dataframe(scores[["team_name","judge_name"]+CRITERIA],use_container_width=True,hide_index=True)
        else: empty_state("No evaluations submitted yet.")

elif page == "Leaderboard":
    hero("LIVE RESULTS", "The leaderboard.", "Teams are ranked by average score across submitted judges. Ties are resolved by total points, then team name.")
    if len(board):
        display = board[["team_name","project_title","judges_scored","average_score","total_points"]].copy()
        display.insert(0,"Rank",[str(i) if n else "—" for i,n in enumerate(board.judges_scored,1)])
        display.columns=["Rank","Team","Project","Judges","Average / 10","Total points"]
        st.dataframe(display,use_container_width=True,hide_index=True)
        top = board.iloc[0]
        if top.judges_scored > 0:
            st.markdown(f"""<div class="panel"><div class="eyebrow">CURRENT FRONT-RUNNER</div>
            <div style="font-family:Space Grotesk;font-size:28px;font-weight:700;margin-top:6px">🏆 {top.team_name}</div>
            <div class="small-muted">{top.project_title} · {top.average_score}/10 average</div></div>""",unsafe_allow_html=True)
        else:
            empty_state("A front-runner appears after the first evaluation.")
    else: empty_state("Rankings appear after the first evaluation is submitted.")

elif page == "Analytics":
    hero("PERFORMANCE INTELLIGENCE", "Beyond the final score.", "Compare criterion-level strengths and understand how each team is performing.")
    if len(scores):
        averages = scores[CRITERIA].mean().reset_index()
        averages.columns=["Criterion","Average score"]
        c1,c2=st.columns(2)
        with c1:
            fig=px.bar(averages,x="Criterion",y="Average score",text_auto=".2f",
                       color="Average score",color_continuous_scale=["#24618c","#72ddff"],template="plotly_dark")
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=360,
                              coloraxis_showscale=False,yaxis_range=[0,10],title="Average by criterion")
            st.plotly_chart(fig,use_container_width=True)
        with c2:
            long=scores.melt(id_vars=["team_name"],value_vars=CRITERIA,var_name="Criterion",value_name="Score")
            fig=px.box(long,x="Criterion",y="Score",color="Criterion",template="plotly_dark",points="all")
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=360,
                              showlegend=False,title="Score distribution")
            st.plotly_chart(fig,use_container_width=True)
        if len(board):
            selected=st.selectbox("Compare a team",board.team_name.tolist())
            team_scores=scores[scores.team_name==selected][CRITERIA].mean().reset_index()
            team_scores.columns=["Criterion","Score"]
            fig=px.line_polar(team_scores,r="Score",theta="Criterion",line_close=True,
                              range_r=[0,10],template="plotly_dark")
            fig.update_traces(fill="toself",line_color="#65d5ff")
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",height=420,title=f"{selected} · skill profile")
            st.plotly_chart(fig,use_container_width=True)
    else: empty_state("Analytics will unlock after judges submit scores.")

elif page == "Data & Reports":
    hero("EXPORT & SYSTEM", "Your data, ready to move.", "Download evaluation results and inspect the local SQLite database.")
    st.markdown("### Download reports")
    if len(board):
        st.download_button("↓ Download leaderboard CSV",board.to_csv(index=False).encode("utf-8"),
                           "frostbyte_leaderboard.csv","text/csv",use_container_width=True)
    else: st.caption("Leaderboard export becomes available after teams are registered.")
    if len(scores):
        st.download_button("↓ Download evaluation details CSV",scores.to_csv(index=False).encode("utf-8"),
                           "frostbyte_evaluations.csv","text/csv",use_container_width=True)
    st.markdown("### Database overview")
    c1,c2,c3=st.columns(3)
    with c1: metric_card("Teams",len(teams))
    with c2: metric_card("Judges",len(judges))
    with c3: metric_card("Scores",len(scores))
    st.code(f"Database: {DB_PATH}\nTables: teams, judges, scores",language="text")
    st.markdown("### Demo data")
    st.caption("Optional: populate the app with clearly labelled sample records to demonstrate the dashboard.")
    if st.button("Load sample data",type="secondary"):
        try:
            with get_conn() as conn:
                conn.execute("INSERT OR IGNORE INTO teams(team_name,project_title,member_names,contact) VALUES(?,?,?,?)",
                             ("Arctic Innovators","Glacier AI","Aarav, Meera, Kabir","arctic@example.com"))
                conn.execute("INSERT OR IGNORE INTO teams(team_name,project_title,member_names,contact) VALUES(?,?,?,?)",
                             ("Polar Coders","FrostGuard","Diya, Rohan, Sana","polar@example.com"))
                if not conn.execute("SELECT 1 FROM judges WHERE judge_name=?",("Dr. Sample Judge",)).fetchone():
                    conn.execute("INSERT INTO judges(judge_name,organisation) VALUES(?,?)",("Dr. Sample Judge","Demo University"))
                conn.commit()
                t=conn.execute("SELECT team_id FROM teams WHERE team_name='Arctic Innovators'").fetchone()[0]
                t2=conn.execute("SELECT team_id FROM teams WHERE team_name='Polar Coders'").fetchone()[0]
                j=conn.execute("SELECT judge_id FROM judges WHERE judge_name='Dr. Sample Judge' ORDER BY judge_id DESC LIMIT 1").fetchone()[0]
                conn.execute("INSERT OR IGNORE INTO scores(team_id,judge_id,innovation,technical,presentation,impact) VALUES(?,?,?,?,?,?)",(t,j,9,8.5,8,9))
                conn.execute("INSERT OR IGNORE INTO scores(team_id,judge_id,innovation,technical,presentation,impact) VALUES(?,?,?,?,?,?)",(t2,j,8,9,7.5,8.5))
                conn.commit()
            st.success("Sample data loaded."); st.rerun()
        except sqlite3.Error as e: st.error(str(e))

st.markdown("<hr><div class='small-muted' style='text-align:center'>FROSTBYTE · HACKATHON MANAGEMENT & INTELLIGENCE PLATFORM · WINTER EDITION</div>",unsafe_allow_html=True)
