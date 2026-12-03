import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime, date
from pathlib import Path
import re
import html
import json
from contextlib import contextmanager

try:
    from streamlit_mic_recorder import speech_to_text
    VOICE_INPUT_AVAILABLE = True
except Exception:
    VOICE_INPUT_AVAILABLE = False

DB_PATH = Path(__file__).with_name("supplybridge.db")

st.set_page_config(page_title="SupplyBridge AI", page_icon="🌉", layout="wide", initial_sidebar_state="expanded")

# ---------- Language pack ----------
LANGUAGES = {
    "English": {
        "tagline": "A smarter bridge between what is available and what is needed.",
        "dashboard": "Dashboard", "add": "Add a listing", "matches": "Smart matches",
        "community": "Community board", "impact": "Impact tracker", "voice": "Voice assistant",
        "settings": "Settings", "welcome": "Welcome to SupplyBridge AI",
        "supply": "I have supply", "demand": "I need products", "product": "Product name",
        "category": "Category", "quantity": "Quantity", "unit": "Unit", "location": "Location",
        "kind": "Listing type", "freshness": "Best before / available until", "urgency": "Urgency",
        "notes": "Additional details", "submit": "Publish listing", "all": "All listings",
        "available": "Available", "requested": "Requested", "matched": "Potentially matched",
        "nearby": "Nearby matches", "no_matches": "No suitable matches yet. Try adding a listing.",
        "voice_help": "Try saying: I have 25 kg tomatoes in Avadi, available until 2026-12-05.",
        "start_voice": "Start speaking", "voice_text": "What I heard", "create_from_voice": "Create listing from these details",
        "language": "Display language", "save": "Save settings", "impact_title": "Community impact",
        "rescued": "Quantity marked as redistributed", "active": "Active listings",
        "requests": "Requests sent", "status": "Status", "contact": "Contact / next step",
        "approve": "Confirm match", "complete": "Mark completed", "cancel": "Close listing",
        "buyer": "Buyer / recipient", "seller": "Supplier", "type": "Type",
        "search": "Search product or location", "filter": "Filter by category",
        "empty": "Nothing here yet.", "how": "How it works", "step1": "1. List what you have or need.",
        "step2": "2. Review suggested matches.", "step3": "3. Contact each other and confirm safely.",
        "safety": "Safety note", "safety_text": "Check product quality, quantity, identity and delivery details directly before agreeing. A suggested match is not a confirmed transaction.",
        "login_note": "Demo mode: enter a display name. This starter does not provide secure accounts or identity verification.",
        "name": "Your display name", "role": "I am using SupplyBridge as",
        "both": "Both supplier and recipient", "export": "Download listings CSV",
        "price": "Indicative price (optional)", "free": "Free / donation",
        "distance": "Distance (km, optional)", "urgent": "Urgent", "normal": "Normal", "low": "Flexible",
        "status_open": "Open", "status_requested": "Request sent", "status_confirmed": "Confirmed", "status_done": "Completed", "status_closed": "Closed",
        "no_voice": "Voice input needs the optional streamlit-mic-recorder package and a supported browser. You can still type below.",
        "voice_command": "Tell me what you have or need", "process_voice": "Use spoken text",
        "voice_hint": "You can say a sentence such as: I need 10 kg of rice in Chennai.",
        "saved": "Saved successfully.", "request_sent": "Request recorded. Contact the listing owner to coordinate.",
        "owner": "Posted by", "created": "Posted", "details": "Details", "open_listings": "Open listings",
        "total_supply": "Supply listed", "total_demand": "Demand listed", "top_products": "Products in the community",
        "privacy": "Privacy: this local prototype stores data in a SQLite file on this computer."
    },
    "தமிழ்": {
        "tagline": "இருப்பதை தேவையானவர்களுடன் இணைக்கும் புத்திசாலி தளம்.",
        "dashboard": "முகப்பு", "add": "புதிய பதிவு", "matches": "பொருத்தங்கள்",
        "community": "சமூகப் பலகை", "impact": "தாக்கம்", "voice": "குரல் உதவியாளர்",
        "settings": "அமைப்புகள்", "welcome": "SupplyBridge AI-க்கு வரவேற்கிறோம்",
        "supply": "என்னிடம் உள்ளது", "demand": "எனக்குத் தேவை", "product": "பொருளின் பெயர்",
        "category": "வகை", "quantity": "அளவு", "unit": "அலகு", "location": "இடம்",
        "kind": "பதிவு வகை", "freshness": "கடைசி தேதி / கிடைக்கும் தேதி", "urgency": "அவசரம்",
        "notes": "கூடுதல் விவரம்", "submit": "பதிவிடு", "all": "அனைத்து பதிவுகள்",
        "available": "கிடைக்கும்", "requested": "தேவை", "matched": "பொருத்தம்",
        "nearby": "அருகிலுள்ள பொருத்தங்கள்", "no_matches": "இன்னும் பொருத்தங்கள் இல்லை. புதிய பதிவு சேர்க்கவும்.",
        "voice_help": "உதாரணம்: அவாடியில் 25 கிலோ தக்காளி உள்ளது.",
        "start_voice": "பேசத் தொடங்கு", "voice_text": "கேட்ட உரை", "create_from_voice": "இந்த விவரங்களுடன் பதிவு உருவாக்கு",
        "language": "மொழி", "save": "அமைப்புகளைச் சேமி", "impact_title": "சமூகத் தாக்கம்",
        "rescued": "மறுவிநியோகம் செய்த அளவு", "active": "செயலில் உள்ள பதிவுகள்",
        "requests": "அனுப்பிய கோரிக்கைகள்", "status": "நிலை", "contact": "தொடர்பு / அடுத்த படி",
        "approve": "பொருத்தத்தை உறுதிசெய்", "complete": "முடிந்தது எனக் குறி", "cancel": "பதிவை மூடு",
        "buyer": "வாங்குபவர் / பெறுபவர்", "seller": "வழங்குபவர்", "type": "வகை",
        "search": "பொருள் அல்லது இடத்தைத் தேடு", "filter": "வகையால் வடிகட்டு",
        "empty": "இங்கு இன்னும் எதுவும் இல்லை.", "how": "எப்படி செயல்படுகிறது",
        "step1": "1. உங்களிடம் உள்ளதை அல்லது தேவையானதை பதிவு செய்யுங்கள்.",
        "step2": "2. பரிந்துரைக்கப்படும் பொருத்தங்களைப் பாருங்கள்.",
        "step3": "3. பாதுகாப்பாக தொடர்புகொண்டு உறுதிசெய்யுங்கள்.",
        "safety": "பாதுகாப்பு குறிப்பு", "safety_text": "ஒப்புக்கொள்வதற்கு முன் பொருளின் தரம், அளவு, அடையாளம் மற்றும் விநியோக விவரங்களை நேரடியாகச் சரிபார்க்கவும்.",
        "login_note": "செயல்விளக்க முறை: உங்கள் பெயரை உள்ளிடுங்கள். இது பாதுகாப்பான கணக்கு அல்லது அடையாளச் சரிபார்ப்பு அல்ல.",
        "name": "உங்கள் பெயர்", "role": "நீங்கள் பயன்படுத்துவது",
        "both": "வழங்குபவரும் பெறுபவரும்", "export": "CSV பதிவிறக்கம்",
        "price": "விருப்ப விலை", "free": "இலவசம் / நன்கொடை",
        "distance": "தூரம் (கி.மீ., விருப்பம்)", "urgent": "அவசரம்", "normal": "சாதாரணம்", "low": "அவசரமில்லை",
        "status_open": "திறந்துள்ளது", "status_requested": "கோரிக்கை அனுப்பப்பட்டது", "status_confirmed": "உறுதி செய்யப்பட்டது", "status_done": "முடிந்தது", "status_closed": "மூடப்பட்டது",
        "no_voice": "குரல் உள்ளீட்டிற்கு கூடுதல் தொகுப்பும் ஆதரவு உலாவியும் தேவை. கீழே தட்டச்சு செய்யலாம்.",
        "voice_command": "உங்களிடம் உள்ளதை அல்லது தேவையானதைச் சொல்லுங்கள்", "process_voice": "பேசிய உரையைப் பயன்படுத்து",
        "voice_hint": "உதாரணம்: சென்னையில் 10 கிலோ அரிசி தேவை.",
        "saved": "சேமிக்கப்பட்டது.", "request_sent": "கோரிக்கை பதிவு செய்யப்பட்டது. உரிமையாளரைத் தொடர்புகொள்ளுங்கள்.",
        "owner": "பதிவிட்டவர்", "created": "பதிவிட்ட நேரம்", "details": "விவரங்கள்", "open_listings": "திறந்த பதிவுகள்",
        "total_supply": "மொத்த வழங்கல்", "total_demand": "மொத்த தேவை", "top_products": "சமூகத்தில் உள்ள பொருட்கள்",
        "privacy": "தனியுரிமை: இந்த உள்ளூர் செயலி தரவை இந்தக் கணினியில் SQLite கோப்பாகச் சேமிக்கிறது."
    },
    "हिन्दी": {
        "tagline": "जो उपलब्ध है, उसे जिसकी ज़रूरत है उससे जोड़ने का स्मार्ट प्लेटफ़ॉर्म।",
        "dashboard": "डैशबोर्ड", "add": "लिस्टिंग जोड़ें", "matches": "स्मार्ट मिलान",
        "community": "कम्युनिटी बोर्ड", "impact": "प्रभाव", "voice": "वॉइस सहायक",
        "settings": "सेटिंग्स", "welcome": "SupplyBridge AI में आपका स्वागत है",
        "supply": "मेरे पास उपलब्ध है", "demand": "मुझे चाहिए", "product": "उत्पाद का नाम",
        "category": "श्रेणी", "quantity": "मात्रा", "unit": "इकाई", "location": "स्थान",
        "kind": "लिस्टिंग का प्रकार", "freshness": "उपलब्धता / अंतिम तारीख", "urgency": "तात्कालिकता",
        "notes": "अतिरिक्त जानकारी", "submit": "लिस्टिंग प्रकाशित करें", "all": "सभी लिस्टिंग",
        "available": "उपलब्ध", "requested": "आवश्यकता", "matched": "संभावित मिलान",
        "nearby": "नज़दीकी मिलान", "no_matches": "अभी कोई उपयुक्त मिलान नहीं है।",
        "voice_help": "उदाहरण: अवाडी में 25 किलो टमाटर उपलब्ध हैं।",
        "start_voice": "बोलना शुरू करें", "voice_text": "सुनी गई बात", "create_from_voice": "इन विवरणों से लिस्टिंग बनाएँ",
        "language": "भाषा", "save": "सेटिंग्स सहेजें", "impact_title": "सामुदायिक प्रभाव",
        "rescued": "पुनर्वितरित मात्रा", "active": "सक्रिय लिस्टिंग",
        "requests": "भेजे गए अनुरोध", "status": "स्थिति", "contact": "संपर्क / अगला कदम",
        "approve": "मिलान की पुष्टि करें", "complete": "पूरा चिह्नित करें", "cancel": "लिस्टिंग बंद करें",
        "buyer": "खरीदार / प्राप्तकर्ता", "seller": "आपूर्तिकर्ता", "type": "प्रकार",
        "search": "उत्पाद या स्थान खोजें", "filter": "श्रेणी से फ़िल्टर करें",
        "empty": "अभी यहाँ कुछ नहीं है.", "how": "यह कैसे काम करता है",
        "step1": "1. जो आपके पास है या जिसकी ज़रूरत है, उसे सूचीबद्ध करें.",
        "step2": "2. सुझाए गए मिलान देखें.",
        "step3": "3. संपर्क करें और सुरक्षित रूप से पुष्टि करें.",
        "safety": "सुरक्षा नोट", "safety_text": "सहमत होने से पहले गुणवत्ता, मात्रा, पहचान और डिलीवरी की जानकारी जाँचें.",
        "login_note": "डेमो मोड: अपना नाम दर्ज करें। यह सुरक्षित लॉगिन या पहचान सत्यापन नहीं है.",
        "name": "आपका नाम", "role": "आप SupplyBridge का उपयोग किस रूप में कर रहे हैं",
        "both": "आपूर्तिकर्ता और प्राप्तकर्ता दोनों", "export": "CSV डाउनलोड करें",
        "price": "अनुमानित कीमत (वैकल्पिक)", "free": "मुफ़्त / दान",
        "distance": "दूरी (किमी, वैकल्पिक)", "urgent": "तत्काल", "normal": "सामान्य", "low": "लचीला",
        "status_open": "खुला", "status_requested": "अनुरोध भेजा", "status_confirmed": "पुष्टि हुई", "status_done": "पूरा", "status_closed": "बंद",
        "no_voice": "वॉइस इनपुट के लिए वैकल्पिक पैकेज और समर्थित ब्राउज़र चाहिए। आप नीचे टाइप कर सकते हैं.",
        "voice_command": "बताएँ कि आपके पास क्या है या क्या चाहिए", "process_voice": "बोले गए पाठ का उपयोग करें",
        "voice_hint": "उदाहरण: मुझे चेन्नई में 10 किलो चावल चाहिए.",
        "saved": "सफलतापूर्वक सहेजा गया.", "request_sent": "अनुरोध दर्ज हुआ। लिस्टिंग मालिक से संपर्क करें.",
        "owner": "पोस्ट किया", "created": "पोस्ट समय", "details": "विवरण", "open_listings": "खुली लिस्टिंग",
        "total_supply": "कुल आपूर्ति", "total_demand": "कुल माँग", "top_products": "कम्युनिटी के उत्पाद",
        "privacy": "गोपनीयता: यह लोकल ऐप डेटा को इसी कंप्यूटर पर SQLite फ़ाइल में रखता है."
    }
}

if "language" not in st.session_state:
    st.session_state.language = "English"
if "user_name" not in st.session_state:
    st.session_state.user_name = "Demo User"

L = LANGUAGES[st.session_state.language]
def t(key):
    return L.get(key, LANGUAGES["English"].get(key, key))

# ---------- Database ----------
@contextmanager
def db():
    """Open a short-lived SQLite connection and always close it."""
    con = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=15)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.execute("PRAGMA busy_timeout = 15000")
    try:
        with con:
            yield con
    finally:
        con.close()

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner TEXT NOT NULL, kind TEXT NOT NULL, product TEXT NOT NULL,
            category TEXT NOT NULL, quantity REAL NOT NULL, unit TEXT NOT NULL,
            location TEXT NOT NULL, best_before TEXT, urgency TEXT NOT NULL,
            price TEXT, distance_km REAL, notes TEXT, status TEXT NOT NULL DEFAULT 'Open',
            created_at TEXT NOT NULL
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS match_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_id INTEGER NOT NULL, requester TEXT NOT NULL,
            quantity REAL NOT NULL, message TEXT, status TEXT NOT NULL DEFAULT 'Request sent',
            created_at TEXT NOT NULL,
            FOREIGN KEY(listing_id) REFERENCES listings(id)
        )""")
init_db()

def read_listings():
    with db() as con:
        return pd.read_sql_query("SELECT * FROM listings ORDER BY id DESC", con)

def add_listing(owner, kind, product, category, quantity, unit, location, best_before, urgency, price, distance, notes):
    with db() as con:
        con.execute("""INSERT INTO listings
        (owner,kind,product,category,quantity,unit,location,best_before,urgency,price,distance_km,notes,status,created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (owner,kind,product.strip(),category,quantity,unit,location.strip(),str(best_before or ""),
         urgency,price,distance,notes,"Open",datetime.now().isoformat(timespec="minutes")))

def create_request(listing_id, requester, quantity, message):
    """Create one request per requester/listing while an earlier request is active."""
    with db() as con:
        listing = con.execute(
            "SELECT owner, quantity, status FROM listings WHERE id=?", (int(listing_id),)
        ).fetchone()
        if listing is None:
            raise ValueError("This listing no longer exists.")
        if listing["status"] != "Open":
            raise ValueError("This listing is no longer open.")
        if norm(listing["owner"]) == norm(requester):
            raise ValueError("You cannot send interest in your own listing.")
        qty = float(quantity)
        if qty <= 0 or qty > float(listing["quantity"]):
            raise ValueError("Requested quantity must be greater than zero and no more than the listed quantity.")
        existing = con.execute(
            """SELECT id FROM match_requests
               WHERE listing_id=? AND lower(requester)=lower(?)
               AND status IN ('Request sent','Confirmed')""",
            (int(listing_id), requester.strip())
        ).fetchone()
        if existing:
            raise ValueError("You already have an active request for this listing.")
        con.execute(
            """INSERT INTO match_requests
               (listing_id, requester, quantity, message, status, created_at)
               VALUES (?,?,?,?,?,?)""",
            (int(listing_id), requester.strip(), qty, message,
             "Request sent", datetime.now().isoformat(timespec="minutes"))
        )

def update_listing_status(listing_id, status):
    with db() as con:
        con.execute("UPDATE listings SET status=? WHERE id=?", (status, listing_id))

def update_request_status(request_id, status):
    with db() as con:
        con.execute("UPDATE match_requests SET status=? WHERE id=?", (status, int(request_id)))


def read_requests():
    with db() as con:
        return pd.read_sql_query(
            """SELECT r.id, r.listing_id, r.requester, r.quantity, r.message,
                      r.status AS request_status, r.created_at,
                      l.owner, l.kind, l.product, l.unit, l.location, l.status AS listing_status
               FROM match_requests r
               LEFT JOIN listings l ON l.id = r.listing_id
               ORDER BY r.id DESC""", con
        )


def set_listing_status(listing_id, status):
    allowed = {"Open", "Confirmed", "Completed", "Closed"}
    if status not in allowed:
        raise ValueError("Invalid listing status.")
    with db() as con:
        con.execute("UPDATE listings SET status=? WHERE id=?", (status, int(listing_id)))

def norm(s):
    return re.sub(r"\s+", " ", str(s or "").strip().lower())

def score_pair(supply, demand):
    # Explainable, transparent heuristic — not a trained AI model.
    score = 50
    reasons = []
    if norm(supply["location"]) == norm(demand["location"]):
        score += 25; reasons.append("Same location")
    elif supply.get("distance_km") is not None and pd.notna(supply.get("distance_km")):
        if float(supply["distance_km"]) <= 10:
            score += 18; reasons.append("Supplier is within 10 km (entered estimate)")
        elif float(supply["distance_km"]) <= 30:
            score += 10; reasons.append("Supplier is within 30 km (entered estimate)")
    if supply["urgency"] == "Urgent" or demand["urgency"] == "Urgent":
        score += 10; reasons.append("Urgency priority")
    if supply["category"] == demand["category"]:
        score += 5; reasons.append("Same category")
    if supply.get("best_before"):
        try:
            days = (date.fromisoformat(str(supply["best_before"])) - date.today()).days
            if 0 <= days <= 2:
                score += 10; reasons.append("Near best-before date")
            elif days < 0:
                score -= 30; reasons.append("Best-before date has passed — verify before use")
        except Exception:
            pass
    return max(0, min(score, 100)), reasons

def find_matches(df):
    """Return explainable matches for open supply/demand pairs."""
    if df.empty:
        return pd.DataFrame()
    supplies = df[(df["kind"] == "Supply") & (df["status"] == "Open")]
    demands = df[(df["kind"] == "Demand") & (df["status"] == "Open")]
    out = []
    for _, supply in supplies.iterrows():
        for _, demand in demands.iterrows():
            # Bracket access is intentional: Series.product and Series.kind can
            # resolve to pandas attributes instead of the corresponding columns.
            if norm(supply["product"]) == norm(demand["product"]) and norm(supply["unit"]) == norm(demand["unit"]):
                qty = min(float(supply["quantity"]), float(demand["quantity"]))
                if qty > 0:
                    score, reasons = score_pair(supply, demand)
                    out.append({
                        "Product": supply["product"], "Supplier": supply["owner"],
                        "Supply location": supply["location"], "Recipient": demand["owner"],
                        "Demand location": demand["location"], "Potential quantity": qty,
                        "Unit": supply["unit"], "Match score": score,
                        "Why suggested": ", ".join(reasons) or "Same product and unit",
                        "Supply ID": int(supply["id"]), "Demand ID": int(demand["id"])
                    })
    return (pd.DataFrame(out).sort_values(
        ["Match score", "Potential quantity"], ascending=False
    ).reset_index(drop=True) if out else pd.DataFrame())

# ---------- Styling ----------
st.markdown("""
<style>
:root { --sb-teal:#0e9f91; --sb-ink:#142b3b; }
.block-container {padding-top:1.4rem; padding-bottom:2rem; max-width:1400px;}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#102c3d 0%,#164d50 100%);}
[data-testid="stSidebar"] * {color:#f3fbfa !important;}
.hero {background:linear-gradient(115deg,#102c3d 0%,#0e817c 65%,#42b69a 100%); padding:1.5rem 1.7rem; border-radius:22px; color:white; margin-bottom:1.1rem; box-shadow:0 12px 30px rgba(12,66,70,.14);}
.hero h1 {color:white; margin:0 0 .25rem 0; font-size:2.2rem;}
.hero p {color:#e4fffa; margin:0; font-size:1rem;}
.small-muted {color:#627784; font-size:.88rem;}
div[data-testid="stMetric"] {background:#f3f9f8; border:1px solid #dcebe8; padding:14px 16px; border-radius:16px;}
.stButton>button, .stDownloadButton>button {border-radius:12px; font-weight:650; min-height:2.6rem;}
div[data-testid="stForm"] {background:#f8fbfa; border:1px solid #e2eeeb; padding:1rem; border-radius:16px;}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🌉 SupplyBridge AI")
    st.caption(t("tagline"))
    page = st.radio("NAVIGATION", [t("dashboard"), t("add"), t("matches"), t("community"), t("impact"), t("voice"), t("settings")], label_visibility="collapsed")
    st.divider()
    st.caption("COMMUNITY DEMO")
    st.write(f"👤 {st.session_state.user_name}")
    st.caption("Local prototype • SQLite")

# ---------- Header ----------
st.markdown(f"""<div class="hero"><h1>🌉 SupplyBridge AI</h1><p>{html.escape(t("tagline"))}</p></div>""", unsafe_allow_html=True)
df = read_listings()

# ---------- Dashboard ----------
if page == t("dashboard"):
    st.subheader(t("welcome"))
    st.write(t("how"))
    c1,c2,c3 = st.columns(3)
    c1.info(t("step1")); c2.info(t("step2")); c3.info(t("step3"))
    open_df = df[df.status == "Open"] if not df.empty else df
    supply_total = float(df[(df.kind=="Supply") & (df.status=="Open")].quantity.sum()) if not df.empty else 0
    demand_total = float(df[(df.kind=="Demand") & (df.status=="Open")].quantity.sum()) if not df.empty else 0
    requests_count = 0
    with db() as con:
        requests_count = con.execute("SELECT COUNT(*) FROM match_requests").fetchone()[0]
    m1,m2,m3,m4 = st.columns(4)
    m1.metric(t("open_listings"), len(open_df))
    m2.metric(t("total_supply"), f"{supply_total:g}")
    m3.metric(t("total_demand"), f"{demand_total:g}")
    m4.metric(t("requests"), requests_count)
    st.subheader(t("nearby"))
    matches = find_matches(df) if not df.empty else pd.DataFrame()
    if matches.empty:
        st.info(t("no_matches"))
    else:
        st.dataframe(matches[["Product","Supplier","Supply location","Recipient","Demand location","Potential quantity","Unit","Match score","Why suggested"]], use_container_width=True, hide_index=True)
    st.warning(f"**{t('safety')}:** {t('safety_text')}")

# ---------- Add listing ----------
elif page == t("add"):
    st.subheader(t("add"))
    with st.form("add_listing_form", clear_on_submit=True):
        name = st.text_input(t("name"), value=st.session_state.user_name)
        kind_label = st.radio(t("kind"), [t("supply"), t("demand")], horizontal=True)
        kind = "Supply" if kind_label == t("supply") else "Demand"
        a,b = st.columns(2)
        product = a.text_input(t("product"), placeholder="Tomato / rice / school books")
        category = b.selectbox(t("category"), ["Food & agriculture","Groceries","Clothing","Books & education","Electronics","Household","Medical supplies","Other"])
        c,d,e = st.columns(3)
        quantity = c.number_input(t("quantity"), min_value=0.1, value=10.0, step=1.0)
        unit = d.selectbox(t("unit"), ["kg","litre","piece","box","packet","bag","item"])
        location = e.text_input(t("location"), placeholder="Avadi, Chennai")
        f,g,h = st.columns(3)
        best_before = f.date_input(t("freshness"), value=None)
        urgency_label = g.selectbox(t("urgency"), [t("normal"),t("urgent"),t("low")])
        urgency = {"Normal":"Normal","Urgent":"Urgent","Flexible":"Flexible",t("normal"):"Normal",t("urgent"):"Urgent",t("low"):"Flexible"}[urgency_label]
        price = h.text_input(t("price"), placeholder="e.g. ₹20/kg or Free")
        distance = st.number_input(t("distance"), min_value=0.0, value=0.0, step=1.0)
        notes = st.text_area(t("notes"), placeholder="Condition, pickup time, preferred contact method...")
        submitted = st.form_submit_button(t("submit"), use_container_width=True)
        if submitted:
            if not name.strip() or not product.strip() or not location.strip():
                st.error("Please enter a name, product and location.")
            else:
                st.session_state.user_name = name.strip()
                add_listing(name.strip(), kind, product.strip(), category, quantity, unit, location.strip(),
                            best_before.isoformat() if best_before else "", urgency, price,
                            distance if distance > 0 else None, notes)
                st.success(t("saved"))
                st.rerun()

# ---------- Matches ----------
elif page == t("matches"):
    st.subheader(t("matches"))
    matches = find_matches(df) if not df.empty else pd.DataFrame()
    if matches.empty:
        st.info(t("no_matches"))
    else:
        st.caption("Suggestions are explainable rule-based matches, not confirmed transactions.")
        for _, row in matches.iterrows():
            with st.container(border=True):
                top1,top2 = st.columns([3,1])
                top1.markdown(f"### {row['Product']} · {row['Potential quantity']:g} {row['Unit']}")
                top2.metric("Match score", f"{row['Match score']}/100")
                st.write(f"**{row['Supplier']}** ({row['Supply location']}) → **{row['Recipient']}** ({row['Demand location']})")
                st.caption(f"Why: {row['Why suggested']}")
                if st.button("Request / coordinate", key=f"req_{row['Supply ID']}_{row['Demand ID']}"):
                    try:
                        create_request(
                            int(row["Supply ID"]), st.session_state.user_name,
                            float(row["Potential quantity"]),
                            f"Interested in {row['Product']} (suggested demand: {row['Recipient']})"
                        )
                        st.success(t("request_sent"))
                        st.rerun()
                    except ValueError as ex:
                        st.warning(str(ex))

    st.markdown("#### Requests and coordination")
    requests_df = read_requests()
    if requests_df.empty:
        st.info("No interest requests have been recorded yet.")
    else:
        received = requests_df[requests_df.owner.map(norm) == norm(st.session_state.user_name)]
        sent = requests_df[requests_df.requester.map(norm) == norm(st.session_state.user_name)]
        if not received.empty:
            st.markdown("**Requests received on your listings**")
            for _, req in received.iterrows():
                with st.container(border=True):
                    st.write(f"**{req['product']}** · {req['quantity']:g} {req['unit']} requested by **{req['requester']}**")
                    st.caption(f"Request #{int(req['id'])} · {req['request_status']} · {req['message'] or ''}")
                    if req["request_status"] == "Request sent":
                        ac, de = st.columns(2)
                        if ac.button("Confirm request", key=f"accept_{int(req['id'])}"):
                            update_request_status(int(req["id"]), "Confirmed")
                            set_listing_status(int(req["listing_id"]), "Confirmed")
                            st.success("Request confirmed. Coordinate quality, pickup and delivery directly.")
                            st.rerun()
                        if de.button("Decline request", key=f"decline_{int(req['id'])}"):
                            update_request_status(int(req["id"]), "Declined")
                            st.rerun()
                    elif req["request_status"] == "Confirmed" and req["listing_status"] != "Completed":
                        if st.button("Mark redistribution completed", key=f"done_{int(req['id'])}"):
                            update_request_status(int(req["id"]), "Completed")
                            set_listing_status(int(req["listing_id"]), "Completed")
                            st.success("Redistribution marked completed.")
                            st.rerun()
        if not sent.empty:
            st.markdown("**Requests you sent**")
            st.dataframe(
                sent[["product", "owner", "quantity", "unit", "location", "request_status", "created_at"]],
                use_container_width=True, hide_index=True
            )
        if received.empty and sent.empty:
            st.info("No requests are associated with your current display name.")

# ---------- Community board ----------
elif page == t("community"):
    st.subheader(t("community"))
    search = st.text_input(t("search"))
    cats = ["All"] + (sorted(df.category.dropna().unique().tolist()) if not df.empty else [])
    selected_cat = st.selectbox(t("filter"), cats)
    if not df.empty:
        view = df[df["status"] == "Open"].copy()
        if search:
            needle = norm(search)
            view = view[view.apply(
                lambda listing: needle in norm(listing["product"]) or needle in norm(listing["location"]),
                axis=1
            )]
        if selected_cat != "All":
            view = view[view["category"] == selected_cat]
        if view.empty:
            st.info(t("empty"))
        else:
            for _, listing in view.iterrows():
                listing_id = int(listing["id"])
                with st.container(border=True):
                    x, y = st.columns([4, 1])
                    marker = "🟢" if listing["kind"] == "Supply" else "🟠"
                    x.markdown(f"### {marker} {listing['product']}")
                    x.write(
                        f"**{listing['kind']}** · {float(listing['quantity']):g} "
                        f"{listing['unit']} · 📍 {listing['location']}"
                    )
                    x.caption(
                        f"{t('owner')}: {listing['owner']} · {listing['category']} · {listing['urgency']}"
                    )
                    if listing["price"]:
                        x.caption(f"Price: {listing['price']}")
                    if listing["notes"]:
                        x.write(listing["notes"])
                    if listing["best_before"]:
                        x.caption(f"{t('freshness')}: {listing['best_before']}")
                    if norm(listing["owner"]) != norm(st.session_state.user_name):
                        if y.button("Send interest", key=f"interest_{listing_id}"):
                            try:
                                create_request(
                                    listing_id, st.session_state.user_name,
                                    float(listing["quantity"]), "Interested in this listing"
                                )
                                st.success(t("request_sent"))
                                st.rerun()
                            except ValueError as ex:
                                st.warning(str(ex))
                    else:
                        y.caption("Your listing")
                        if y.button("Mark completed", key=f"complete_listing_{listing_id}"):
                            set_listing_status(listing_id, "Completed")
                            st.success("Listing marked completed.")
                            st.rerun()
                        if y.button("Close listing", key=f"close_listing_{listing_id}"):
                            set_listing_status(listing_id, "Closed")
                            st.rerun()
    else:
        st.info(t("empty"))
    if not df.empty:
        st.download_button(
            t("export"), df.to_csv(index=False).encode("utf-8"),
            "supplybridge_listings.csv", "text/csv"
        )

# ---------- Impact ----------
elif page == t("impact"):
    st.subheader(t("impact_title"))
    if df.empty:
        st.info(t("empty"))
    else:
        with db() as con:
            completed = con.execute("SELECT COUNT(*) FROM listings WHERE status='Completed'").fetchone()[0]
            reqs = con.execute("SELECT COUNT(*) FROM match_requests").fetchone()[0]
        a,b,c,d = st.columns(4)
        a.metric(t("active"), int((df.status=="Open").sum()))
        b.metric("Completed listings", completed)
        c.metric(t("requests"), reqs)
        completed_supply = df[(df.status=="Completed") & (df.kind=="Supply")]
        completed_qty = float(completed_supply.quantity.sum()) if not completed_supply.empty else 0.0
        d.metric("Completed supply quantity", f"{completed_qty:g}")
        st.markdown("#### Supply and demand by product")
        summary = df.groupby(["product","kind"], as_index=False)["quantity"].sum()
        pivot = summary.pivot(index="product", columns="kind", values="quantity").fillna(0)
        st.bar_chart(pivot)
        st.caption("Only quantities in listings marked Completed should be counted as redistributed in a future verified impact report. This demo does not claim estimated carbon or waste savings.")
        st.markdown("#### Recent activity")
        st.dataframe(df[["created_at","owner","kind","product","quantity","unit","location","status"]].head(20), use_container_width=True, hide_index=True)

# ---------- Voice assistant ----------
elif page == t("voice"):
    st.subheader(t("voice"))
    st.write(t("voice_hint"))
    lang_code = {"English":"en-IN","தமிழ்":"ta-IN","हिन्दी":"hi-IN"}[st.session_state.language]
    spoken = ""
    if VOICE_INPUT_AVAILABLE:
        try:
            spoken = speech_to_text(language=lang_code, start_prompt=t("start_voice"), stop_prompt="Stop", just_once=True, key="voice_input") or ""
        except Exception as ex:
            st.warning(f"Voice input could not start in this browser: {ex}")
    else:
        st.info(t("no_voice"))
    typed = st.text_area(t("voice_command"), value=spoken, height=100, placeholder=t("voice_help"))
    st.caption(t("voice_help"))
    if st.button(t("process_voice"), use_container_width=True):
        st.session_state["voice_text_result"] = typed
    if st.session_state.get("voice_text_result"):
        st.success(f"{t('voice_text')}: {st.session_state['voice_text_result']}")
        text_value = st.session_state["voice_text_result"]
        # A lightweight parser extracts a quantity if it is explicitly stated.
        qty_match = re.search(r"(\d+(?:\.\d+)?)\s*(kg|kilo|kilogram|litre|liter|piece|pieces|பை|கிலோ)?", text_value, re.I)
        qty_guess = float(qty_match.group(1)) if qty_match else 1.0
        st.caption(f"Detected quantity (best-effort): {qty_guess:g}. Please verify all details before publishing.")
        with st.form("voice_listing_form"):
            vname = st.text_input(t("name"), value=st.session_state.user_name)
            vkind = st.radio(t("kind"), [t("supply"),t("demand")], horizontal=True)
            vproduct = st.text_input(t("product"))
            vlocation = st.text_input(t("location"))
            vqty = st.number_input(t("quantity"), min_value=0.1, value=max(qty_guess,0.1))
            vunit = st.selectbox(t("unit"), ["kg","litre","piece","box","packet","bag","item"])
            vok = st.form_submit_button(t("create_from_voice"))
            if vok:
                if vproduct.strip() and vlocation.strip() and vname.strip():
                    add_listing(vname, "Supply" if vkind==t("supply") else "Demand", vproduct, "Other", vqty, vunit, vlocation, "", "Normal", "", None, f"Created from voice/text: {text_value}")
                    st.success(t("saved"))
                    st.rerun()
                else:
                    st.error("Please verify and complete product and location.")
    st.markdown("#### 🔊 Spoken guidance")
    voice_script = t("voice_help") + " " + t("step1") + " " + t("step2") + " " + t("step3")
    safe_script = json.dumps(voice_script, ensure_ascii=False)
    safe_lang = json.dumps(lang_code)
    st.components.v1.html(f"""
    <div style="font-family:Arial;padding:8px 0">
      <button id="speak" style="background:#087f78;color:white;border:0;border-radius:12px;padding:12px 18px;font-size:15px;font-weight:600;cursor:pointer">▶ Play voice guidance</button>
      <button id="stop" style="background:#e8f1ef;color:#183b42;border:0;border-radius:12px;padding:12px 18px;font-size:15px;cursor:pointer;margin-left:8px">■ Stop</button>
      <script>
        const msg = {safe_script};
        const lang = {safe_lang};
        document.getElementById('speak').onclick = () => {{
          if (!('speechSynthesis' in window)) {{ alert('Speech output is not supported in this browser.'); return; }}
          window.speechSynthesis.cancel();
          const u = new SpeechSynthesisUtterance(msg); u.lang = lang; u.rate = 0.92;
          window.speechSynthesis.speak(u);
        }};
        document.getElementById('stop').onclick = () => window.speechSynthesis.cancel();
      </script>
    </div>
    """, height=65)

# ---------- Settings ----------
elif page == t("settings"):
    st.subheader(t("settings"))
    current_lang = st.selectbox(t("language"), list(LANGUAGES.keys()), index=list(LANGUAGES.keys()).index(st.session_state.language))
    display_name = st.text_input(t("name"), value=st.session_state.user_name)
    st.info(t("login_note"))
    if st.button(t("save"), use_container_width=True):
        st.session_state.language = current_lang
        st.session_state.user_name = display_name.strip() or "Demo User"
        st.rerun()
    st.caption(t("privacy"))
    st.warning(t("safety_text"))

st.caption("SupplyBridge AI • Prototype build • Recommendations are suggestions, not verified offers or deliveries.")
