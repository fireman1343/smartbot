"""
=============================================================
🤖 DATA HARVESTER v3.0 — Keng qamrovli bilim yig'uvchi
=============================================================
python 08_data_harvester.py
"""

import os, json, time, random, hashlib
from datetime import datetime
import wikipediaapi
from duckduckgo_search import DDGS
from sentence_transformers import SentenceTransformer

print("⚙️  Data Harvester v3.0 ishga tushmoqda...")
print("🧠 Model yuklanmoqda...")
embed_model = SentenceTransformer("all-MiniLM-L6-v2")
MEMORY_FILE = "bot_memory.json"

wiki = wikipediaapi.Wikipedia(user_agent="SmartBot/3.0 (uzbek ai)", language="uz")
wiki_en = wikipediaapi.Wikipedia(user_agent="SmartBot/3.0 (uzbek ai)", language="en")

# ══════════════════════════════════════════════════════════
# 500+ MAVZU — Hamma sohalar
# ══════════════════════════════════════════════════════════
TOPICS_TO_LEARN = [

    # ── O'ZBEKISTON ────────────────────────────────────────
    "O'zbekiston tarixi", "O'zbekiston geografiyasi", "O'zbekiston iqtisodiyoti",
    "O'zbekiston siyosati", "O'zbekiston ta'lim tizimi", "O'zbekiston madaniyati",
    "O'zbekiston qo'shinlari", "O'zbekiston konstitutsiyasi", "O'zbekiston valyutasi",
    "Toshkent shahri", "Samarqand shahri", "Buxoro shahri", "Xiva shahri",
    "Namangan", "Andijon", "Farg'ona", "Nukus", "Termiz", "Qarshi",
    "Amir Temur", "Alisher Navoiy", "Mirzo Ulug'bek", "Ibn Sino",
    "Abu Rayhon Beruniy", "Jaloliddin Manguberdi", "Zahiriddin Muhammad Bobur",
    "Imom al-Buxoriy", "Imom Termiziy", "Mahmud Qoshg'ariy",
    "Yusuf Xos Hojib", "Ahmad Yassaviy", "Bahouddin Naqshband",
    "Abdulla Qodiriy", "Cho'lpon", "Fitrat", "Hamza Hakimzoda",
    "Ipak yo'li", "Registon maydoni", "Itchan Qala", "Po'lat minora",
    "Buxoro amirligi", "Xiva xonligi", "Qo'qon xonligi",
    "Turkiston muxtoriyati", "Jadidchilik harakati",
    "O'zbek tili", "O'zbek yozuvi tarixi", "O'zbek xalq og'zaki ijodi",
    "Alpomish", "Go'ro'g'li", "Lazgi", "Shashmaqom",
    "O'zbek milliy taomlari", "Plov", "Manti", "Samsa",
    "O'zbek milliy kiyimlari", "Atlas mato", "Suzana",

    # ── DASTURLASH VA IT ───────────────────────────────────
    "Python (dasturlash tili)", "JavaScript", "TypeScript",
    "Java (dasturlash tili)", "C++ dasturlash", "C# dasturlash",
    "Rust (dasturlash tili)", "Go (dasturlash tili)", "Kotlin",
    "Swift (dasturlash tili)", "PHP", "Ruby", "Scala", "Dart",
    "HTML va CSS", "SQL", "NoSQL ma'lumotlar bazasi",
    "PostgreSQL", "MySQL", "MongoDB", "Redis",
    "React.js", "Vue.js", "Angular", "Node.js",
    "Django", "FastAPI", "Flask", "Spring Boot",
    "Docker", "Kubernetes", "Microservices", "REST API",
    "GraphQL", "WebSocket", "gRPC",
    "Git va GitHub", "CI/CD", "DevOps",
    "Linux buyruqlari", "Bash scripting", "PowerShell",
    "Algoritm va ma'lumotlar tuzilmasi", "Big O notation",
    "Saralash algoritmlari", "Qidiruv algoritmlari",
    "Dinamik dasturlash", "Rekursiya",
    "Ob'ektga yo'naltirilgan dasturlash",
    "Funksional dasturlash", "Design patterns",
    "Test driven development", "Agile metodologiya", "Scrum",
    "Web scraping", "API integration",
    "Mobile app development", "Flutter",
    "Bulutli hisoblash", "AWS", "Google Cloud", "Azure",
    "Serverless architecture", "Edge computing",

    # ── KIBERXAVFSIZLIK VA HACKING ─────────────────────────
    "Kiberxavfsizlik asoslari", "Axborot xavfsizligi",
    "Etik hacking (Penetration testing)", "Bug bounty",
    "Kali Linux", "Metasploit framework",
    "Nmap tarmoq skaneri", "Wireshark",
    "SQL injection hujumi", "XSS (Cross-site scripting)",
    "CSRF hujumi", "Buffer overflow",
    "Man-in-the-middle hujumi", "Phishing hujumi",
    "Social engineering", "Brute force hujumi",
    "DDoS hujumi va himoya", "Zero-day zaiflik",
    "CVE (Common Vulnerabilities)", "OWASP Top 10",
    "Firewall va IDS/IPS", "VPN texnologiyasi",
    "Tor tarmog'i", "Dark web",
    "Kriptografiya asoslari", "Simmetrik shifrlash",
    "Asimmetrik shifrlash", "RSA algoritmi",
    "AES shifrlash", "SHA hash funksiyasi",
    "SSL va TLS protokoli", "HTTPS",
    "Raqamli imzo", "PKI (Public Key Infrastructure)",
    "Password hashing", "Salting",
    "Two-factor authentication", "OAuth",
    "JWT (JSON Web Token)", "Session hijacking",
    "Reverse engineering", "Binary exploitation",
    "Forensics (Raqamli kriminalistika)",
    "Malware tahlili", "Sandbox muhiti",
    "SIEM tizimi", "SOC (Security Operations Center)",
    "Incident response", "Threat hunting",
    "Red team va Blue team", "CTF (Capture the Flag)",
    "Steganografiya", "OSINT (Ochiq ma'lumot razvedkasi)",
    "Network security", "Wireless hacking",
    "Bluetooth xavfsizligi", "IoT xavfsizligi",
    "Cloud security", "Container security",
    "Rootkit", "Trojan", "Ransomware",
    "Spyware", "Adware", "Keylogger",
    "Botnet", "C2 server",

    # ── SUN'IY INTELLEKT ──────────────────────────────────
    "Sun'iy intellekt tarixi", "Mashinali o'rganish",
    "Chuqur o'rganish (Deep Learning)",
    "Neyron tarmoqlari", "Konvolyutsion neyron tarmoq",
    "Rekurrent neyron tarmoq", "Transformer modeli",
    "GPT modellari", "BERT modeli", "LLaMA",
    "Generativ AI", "Diffusion modellari",
    "GAN (Generative Adversarial Network)",
    "Natural Language Processing", "Kompyuter ko'rishi",
    "Ovozni tanish", "Tavsiya tizimlari",
    "Reinforcement learning", "Q-learning",
    "Transfer learning", "Fine-tuning",
    "RAG (Retrieval Augmented Generation)",
    "Vector database", "Embedding",
    "Prompt engineering", "LangChain",
    "AutoGPT", "AI agentlar",
    "Robotlar va AI", "Inson-robot interfeysi",
    "AI etikasi", "AI xavfsizligi",
    "Turing testi", "AGI (Sun'iy umumiy intellekt)",

    # ── BLOCKCHAIN VA KRIPTO ───────────────────────────────
    "Blockchain texnologiyasi", "Bitcoin",
    "Ethereum", "Smart contract",
    "DeFi (Decentralized Finance)",
    "NFT (Non-fungible token)", "Web3",
    "Kriptovalyuta minish", "Proof of Work",
    "Proof of Stake", "Konsensus mexanizmi",
    "Kripto hamyon", "Kripto birjalar",
    "Solana", "Cardano", "Polkadot",
    "Metaverse va blockchain", "DAO",
    "Layer 2 yechimlar", "Cross-chain",

    # ── TARMOQ VA INFRATUZILMA ─────────────────────────────
    "Kompyuter tarmoqlari asoslari",
    "TCP/IP protokoli", "UDP protokoli",
    "DNS tizimi", "DHCP", "NAT",
    "OSI modeli", "HTTP va HTTPS",
    "FTP", "SSH protokoli", "SMTP",
    "IPv4 va IPv6", "Subnet mask",
    "Router va Switch", "Load balancer",
    "CDN (Content Delivery Network)",
    "Proxy server", "Reverse proxy",
    "5G texnologiyasi", "Wi-Fi standartlari",
    "Ethernet", "Fiber optik",

    # ── OPERATSION TIZIMLAR ───────────────────────────────
    "Linux tarixi va asoslari", "Ubuntu",
    "Debian", "Arch Linux", "Fedora",
    "Windows operatsion tizimi",
    "macOS operatsion tizimi",
    "Android operatsion tizimi",
    "iOS operatsion tizimi",
    "Kernel va userspace",
    "Jarayon boshqaruvi (Process management)",
    "Fayl tizimi", "Virtual xotira",

    # ── FAN VA MATEMATIKA ─────────────────────────────────
    "Matematika tarixi", "Algebra",
    "Geometriya", "Trigonometriya",
    "Differensial hisoblar", "Integral hisoblar",
    "Statistika", "Ehtimollar nazariyasi",
    "Diskret matematika", "Chiziqli algebra",
    "Matematik mantiq", "Graflar nazariyasi",
    "Kvant fizikasi", "Kvant mexanikasi",
    "Nisbiylik nazariyasi", "Termodynamika",
    "Elektromagnitizm", "Optika",
    "Yadro fizikasi", "Astrofizika",
    "Kimyo asoslari", "Organik kimyo",
    "Biokimyo", "Molekulyar biologiya",
    "Genetika", "Evolyutsiya nazariyasi",
    "Ekologiya", "Qora tuynuk",
    "Kosmologiya", "Koinotning kelib chiqishi",
    "Kosmik kema", "Marsni o'zlashtirish",
    "Kvant kompyuteri",

    # ── IQTISODIYOT VA MOLIYA ─────────────────────────────
    "Makroiqtisodiyot", "Mikroiqtisodiyot",
    "Inflyatsiya", "YaIM (Yalpi ichki mahsulot)",
    "Moliyaviy bozorlar", "Fond bozori",
    "Fyuchers va opsionlar", "Forex bozori",
    "Investitsiya strategiyalari",
    "Warren Buffett investitsiya falsafasi",
    "Startap ekotizimi", "Venchur kapital",
    "IPO (Initial Public Offering)",
    "Korporativ moliya", "Bank tizimi",
    "Markaziy bank va monetar siyosat",
    "Raqamli iqtisodiyot", "E-commerce",
    "Marketing strategiyasi", "SEO",
    "SMM (Social Media Marketing)",
    "Menejment asoslari", "Liderlik",
    "Biznes strategiyasi", "SWOT tahlili",
    "Logistika va ta'minot zanjiri",
    "Franchayzing", "Agrobiznes",

    # ── TIBBIYOT VA SALOMATLIK ────────────────────────────
    "Inson anatomiyasi", "Fiziologiya",
    "Inson miyasi va neyronlar",
    "Yurak-qon tomir tizimi",
    "Immunitet tizimi", "Vaksinalar",
    "Virusologiya", "Bakteriologiya",
    "Onkologiya (Saraton)", "Kardiologiya",
    "Nevrologiya", "Psixiatriya",
    "Genetik kasalliklar", "Farmakologiya",
    "Jarrohlik asoslari", "Teletibbiyot",
    "Psixologiya", "Kognitiv psixologiya",
    "Xulq-atvor psixologiyasi",
    "Neyrobiologiya", "Stressni boshqarish",
    "Meditatsiya va mindfulness",
    "Sog'lom turmush tarzi",
    "Sport tibbiyoti", "Dietologiya",

    # ── SAN'AT VA MADANIYAT ───────────────────────────────
    "Rassomchilik tarixi", "Zamonaviy san'at",
    "Musiqa nazariyasi", "Klassik musiqa",
    "Jazz musiqa", "Rock musiqa",
    "Hip-hop madaniyati", "Elektron musiqa",
    "Kinematograf tarixi", "Rejissyorlik",
    "Screenwriting (Ssenariy yozish)",
    "Fotosurat san'ati", "Grafik dizayn",
    "UX/UI dizayn", "3D modelling",
    "Animatsiya", "VFX (Visual Effects)",
    "Arxitektura tarixi", "Zamonaviy arxitektura",
    "Adabiyot nazariyasi", "Romanlar tahlili",
    "Dramaturgiya", "She'riyat",

    # ── SPORT ─────────────────────────────────────────────
    "Futbol tarixi", "Futbol taktikasi",
    "NBA basketbol", "Tennis",
    "Shaxmat strategiyasi", "Kurash",
    "MMA (Aralash kurash)", "Boks",
    "Olimpiada tarixi", "Kibersport",
    "eSports strategiyalari", "Dota 2",
    "Counter-Strike", "League of Legends",

    # ── FALSAFA VA PSIXOLOGIYA ────────────────────────────
    "G'arb falsafasi tarixi", "Sharq falsafasi",
    "Stoitsizm", "Ekzistensializm",
    "Platonizm", "Aristotel falsafasi",
    "Kant falsafasi", "Nitsshe falsafasi",
    "Tasavvuf ilmi", "Buddizm falsafasi",
    "Islom falsafasi", "Etika",
    "Siyosat falsafasi", "Estetika",
    "Mantiq ilmi", "Epistemologiya",
    "Psixologiya tarixi", "Freyд nazariyasi",
    "Yung arxetiplari", "Pozitiv psixologiya",
    "Kognitiv buzilishlar",
    "Ijtimoiy ta'sir va manipulyatsiya",
    "NLP (Neyrolingvistik dasturlash)",
    "Motivatsiya psixologiyasi",

    # ── JAMIYAT VA SIYOSAT ────────────────────────────────
    "Demokratiya", "Avtoritarizm",
    "Geopolitika", "Xalqaro munosabatlar",
    "BMT (Birlashgan Millatlar)",
    "NATO", "Shanxay Hamkorlik Tashkiloti",
    "Sovuq urush tarixi", "Ikkinchi jahon urushi",
    "Birinchi jahon urushi", "Mustamlakachiliik tarixi",
    "Inson huquqlari", "Demokratiya",
    "Konstitutsiya", "Huquq tizimi",
    "Korrupsiyaga qarshi kurash",
    "Ijtimoiy adolat", "Feminizm",
    "Media savodxonligi", "Propaganda",
    "Sotsiologiya", "Urbanizatsiya",
    "Globalizatsiya", "Migratsiya",

    # ── TABIAT VA EKOLOGIYA ───────────────────────────────
    "Global isish", "Iqlim o'zgarishi",
    "Ozon qatlami", "Karbon izи",
    "Qayta tiklanuvchi energiya",
    "Quyosh energiyasi", "Shamol energiyasi",
    "Gidroenergetika", "Yadro energiyasi",
    "Elektromobil", "Tesla texnologiyasi",
    "Orol dengizi fojiasi",
    "O'rmon kesish muammosi",
    "Okean ifloslanishi", "Plastik muammo",
    "Barqavor rivojlanish",

    # ── PSIXOLOGIK TA'SIR VA MANIPULYATSIYA ──────────────
    "Qora PR va propaganda",
    "Reklama psixologiyasi",
    "Ommaviy psixologiya",
    "Sektalar va manipulyatsiya",
    "Gaslighting nima",
    "Dark patterns (UI manipulyatsiya)",
    "Algoritmlar va fil'tr pufagi",
    "Dezinformatsiya tarqatish usullari",
    "Fake news aniqlash",

    # ── LINGVISTIKA ───────────────────────────────────────
    "Lingvistika asoslari", "O'zbek tili grammatikasi",
    "Ingliz tili tarixi", "Arab tili",
    "Rus tili grammatikasi", "Xitoy tili",
    "Tillarni o'rganish usullari",
    "Poliglotlar sirlari",
    "Tarjima nazariyasi", "Leksikologiya",

    # ── TARIX ─────────────────────────────────────────────
    "Qadimgi Misr", "Qadimgi Gretsiya",
    "Rim imperiyasi", "Mo'g'ul imperiyasi",
    "Usmonli imperiyasi", "Britaniya imperiyasi",
    "Amerika mustaqilligi", "Frantsiya inqilobi",
    "Sanoat inqilobi", "Rus inqilobi",
    "Sovuq urush", "Mustaqillik harakatlari",
    "Xolokost tarixi", "Apartheid",
]

# ──────────────────────────────────────────────────────────

def text_hash(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]

def load_memory():
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️  Xotirani o'qishda xato: {e}")
    return []

def save_memory_atomic(memory):
    tmp = MEMORY_FILE + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(memory, f, ensure_ascii=False, indent=2)
        os.replace(tmp, MEMORY_FILE)
    except Exception as e:
        print(f"⚠️  Saqlashda xato: {e}")

def chunk_text(text, max_words=60):
    words = text.split()
    return [" ".join(words[i:i+max_words])
            for i in range(0, len(words), max_words)
            if len(" ".join(words[i:i+max_words])) > 30]

def build_item(text, source):
    emb = embed_model.encode([text])[0].tolist()
    return {
        "id":        text_hash(text),
        "text":      text,
        "embedding": emb,
        "source":    source,
        "time":      datetime.now().isoformat(),
    }

def harvest_wikipedia(topic, lang="uz"):
    w = wiki if lang == "uz" else wiki_en
    print(f"  📚 Wikipedia ({lang}): {topic}")
    page = w.page(topic)
    if not page.exists():
        # O'zbek tilida topilmasa inglizcha sinab ko'r
        if lang == "uz":
            return harvest_wikipedia(topic, lang="en")
        return []
    items = [build_item(chunk, f"Wikipedia: {topic}")
             for chunk in chunk_text(page.summary)]
    print(f"     ✅ {len(items)} bo'lak")
    return items

def harvest_search(query):
    print(f"  🔍 DuckDuckGo: {query}")
    items = []
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=4))
        for r in results:
            body = r.get("body", "").strip()
            if body:
                items.append(build_item(
                    f"{r.get('title','')}. {body}",
                    f"Web: {query}"
                ))
        print(f"     ✅ {len(items)} natija")
    except Exception as e:
        print(f"     ❌ Xato: {e}")
    return items

# ──────────────────────────────────────────────────────────
# ASOSIY SIKL
# ──────────────────────────────────────────────────────────
def run():
    total_topics = len(TOPICS_TO_LEARN)
    print(f"\n{'='*60}")
    print(f"🚀 DATA HARVESTER v3.0 BOSHLANDI")
    print(f"   📋 Mavzular soni: {total_topics}")
    print(f"   To'xtatish: CTRL+C")
    print(f"{'='*60}\n")

    cycle = 0
    while True:
        cycle += 1
        memory    = load_memory()
        known_ids = {m.get("id", text_hash(m.get("text",""))) for m in memory}
        topic     = random.choice(TOPICS_TO_LEARN)

        print(f"\n[#{cycle}] 📊 Xotira: {len(memory)} fakt  →  '{topic}'")

        new_items  = harvest_wikipedia(topic)
        new_items += harvest_search(f"{topic} tutorial explanation")

        added = 0
        for item in new_items:
            if item["id"] not in known_ids:
                memory.append(item)
                known_ids.add(item["id"])
                added += 1

        if added > 0:
            save_memory_atomic(memory)
            print(f"\n  💾 +{added} yangi bilim! Jami: {len(memory)}")
        else:
            print(f"\n  👉 '{topic}' allaqachon ma'lum.")

        print(f"  ⏳ 25 soniya...\n{'─'*50}")
        time.sleep(25)

if __name__ == "__main__":
    run()
