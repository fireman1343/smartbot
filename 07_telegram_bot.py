"""
=============================================================
🤖 SMART TELEGRAM BOT v2.0 — Railway Ready + Aqlli Qidiruv
=============================================================

✅ Groq API (Llama 3.3 70B)
✅ Embedding asosida SEMANTIC SEARCH (yangi!)
✅ Harvester BOT ICHIDA fon rejimida ishlaydi (Railway uchun!)
✅ Har 5 daqiqada yangi bilimlarni avtomatik yuklaydi
✅ 24/7 Railway serverda ishlaydi

Deploy:
  1. requirements.txt, Procfile, bu fayl → GitHub ga yuklang
  2. railway.app → New Project → GitHub
  3. Environment Variables:
       GROQ_API_KEY = gsk_...
       BOT_TOKEN    = 8667...
  4. Deploy ✅
"""

import os, re, json, asyncio, subprocess, sys, tempfile, hashlib, logging
import numpy as np
from datetime import datetime
from threading import Thread
import time, random

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
log = logging.getLogger(__name__)

# ──────────────────────────────────────────────
# SOZLAMALAR  (Railway da Environment Variables)
# ──────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
BOT_TOKEN    = os.getenv("BOT_TOKEN", "")
MEMORY_FILE  = os.getenv("MEMORY_FILE", "bot_memory.json")

if not GROQ_API_KEY or not BOT_TOKEN:
    log.error("❌ GROQ_API_KEY yoki BOT_TOKEN aniqlanmadi!")
    sys.exit(1)

MODELS = {
    "llama":   "llama-3.3-70b-versatile",
    "mixtral": "mixtral-8x7b-32768",
    "gemma":   "gemma2-9b-it",
}
DEFAULT_MODEL = "llama"

print("📦 Kutubxonalar yuklanmoqda...")

# ──────────────────────────────────────────────
# AI CLIENTS
# ──────────────────────────────────────────────
from groq import Groq
from sentence_transformers import SentenceTransformer

groq_client = Groq(api_key=GROQ_API_KEY)
print("🧠 Embedding modeli yuklanmoqda (bir marta ~80MB)...")
embed_model = SentenceTransformer("all-MiniLM-L6-v2")
print("✅ Tayyor!")

# ──────────────────────────────────────────────
# BILIMLAR BAZASI  (RAG + Semantic Search)
# ──────────────────────────────────────────────
knowledge_base: list = []
kb_matrix: np.ndarray | None = None   # shape: (N, 384)
_kb_lock = asyncio.Lock()

def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def _load_kb_sync() -> tuple[list, np.ndarray | None]:
    """Fayldan xotirani o'qish (sinxron, thread-safe)"""
    if not os.path.exists(MEMORY_FILE):
        return [], None
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not data:
            return [], None
        # Eski formatda (embedding yo'q) bo'lsa ham ishlaydi
        vecs = []
        valid = []
        for item in data:
            if "embedding" in item and item["embedding"]:
                vecs.append(np.array(item["embedding"], dtype=np.float32))
                valid.append(item)
        if vecs:
            matrix = np.vstack(vecs)
            # L2 normalize (cosine similarity uchun)
            norms = np.linalg.norm(matrix, axis=1, keepdims=True) + 1e-12
            matrix = matrix / norms
            return valid, matrix
        return data, None
    except Exception as e:
        log.warning(f"KB o'qish xato: {e}")
        return [], None


async def reload_kb():
    """Asinxron xotirani qayta yuklash"""
    global knowledge_base, kb_matrix
    kb, mat = await asyncio.to_thread(_load_kb_sync)
    async with _kb_lock:
        knowledge_base = kb
        kb_matrix = mat
    log.info(f"✅ KB yangilandi: {len(knowledge_base)} yozuv")


def semantic_search(query: str, top_k: int = 4) -> list:
    """Cosine similarity asosida eng mos bilimlarni topish"""
    if kb_matrix is None or not knowledge_base:
        return []
    q_emb = embed_model.encode([query])[0].astype(np.float32)
    q_emb /= (np.linalg.norm(q_emb) + 1e-12)
    scores  = kb_matrix @ q_emb
    idxs    = np.argsort(scores)[::-1][:top_k]
    results = []
    for i in idxs:
        if scores[i] > 0.2:  # minimal threshold
            results.append({
                "text":   knowledge_base[i]["text"],
                "source": knowledge_base[i].get("source", ""),
                "score":  float(scores[i]),
            })
    return results


# ──────────────────────────────────────────────
# GROQ AI
# ──────────────────────────────────────────────
def ask_ai(prompt: str, system: str | None = None,
           model: str | None = None, max_tokens: int = 1200,
           temperature: float = 0.4) -> str:
    model_name = MODELS.get(model or DEFAULT_MODEL, MODELS[DEFAULT_MODEL])
    msgs = []
    if system:
        msgs.append({"role": "system", "content": system})
    msgs.append({"role": "user", "content": prompt})
    try:
        r = groq_client.chat.completions.create(
            model=model_name, messages=msgs,
            max_tokens=max_tokens, temperature=temperature,
        )
        return r.choices[0].message.content.strip()
    except Exception as e:
        return f"❌ AI xatolik: {str(e)[:200]}"


# ──────────────────────────────────────────────
# WEB QIDIRUV
# ──────────────────────────────────────────────
def _web_search_sync(query: str, n: int = 4) -> list:
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            return list(ddgs.text(query, max_results=n))
    except Exception as e:
        return [{"title": "Xato", "body": str(e), "href": ""}]

async def web_search(query: str, n: int = 4) -> list:
    return await asyncio.to_thread(_web_search_sync, query, n)


# ──────────────────────────────────────────────
# KOD BAJARISH
# ──────────────────────────────────────────────
_tmp_dir = tempfile.mkdtemp()

def run_code_sync(code: str, timeout: int = 15) -> dict:
    fp = os.path.join(_tmp_dir, "code.py")
    with open(fp, "w", encoding="utf-8") as f:
        f.write(code)
    try:
        r = subprocess.run(
            [sys.executable, fp], capture_output=True,
            text=True, timeout=timeout, cwd=_tmp_dir
        )
        return {"ok": r.returncode == 0, "out": r.stdout[:2000], "err": r.stderr[:800]}
    except subprocess.TimeoutExpired:
        return {"ok": False, "out": "", "err": f"⏰ Timeout ({timeout}s)"}
    except Exception as e:
        return {"ok": False, "out": "", "err": str(e)}

async def run_code(code: str) -> dict:
    return await asyncio.to_thread(run_code_sync, code)


# ──────────────────────────────────────────────
# THINKING CHAIN  (asosiy fikrlash)
# ──────────────────────────────────────────────
user_histories: dict = {}
user_modes:     dict = {}

def get_mode(uid: int) -> str:
    return user_modes.get(uid, "chat")

def set_mode(uid: int, mode: str):
    user_modes[uid] = mode

MODE_NAMES = {
    "chat":       "💬 Suhbat",
    "code":       "👨‍💻 Kodchi",
    "search":     "🔍 Qidiruvchi",
    "autonomous": "🚀 Avtonom",
}

async def thinking_chain(user_id: int, text: str) -> str:
    mode    = get_mode(user_id)
    history = user_histories.setdefault(user_id, [])

    # 1. Semantic search — bilimlar bazasidan kontekst topish
    rag_results  = await asyncio.to_thread(semantic_search, text)
    rag_context  = ""
    if rag_results:
        snippets    = "\n".join(f"• {r['text'][:300]} [{r['source']}]" for r in rag_results)
        rag_context = f"\n\n[Bilimlar bazasidan topildi]\n{snippets}"

    # 2. Web qidiruv (search yoki autonomous rejimda)
    web_context = ""
    if mode in ("search", "autonomous"):
        results = await web_search(text)
        if results:
            snippets    = "\n".join(f"• {r.get('title','')}: {r.get('body','')[:200]}" for r in results[:3])
            web_context = f"\n\n[Internet qidiruv natijalari]\n{snippets}"

    # 3. Sistem ko'rsatmasi
    system = f"""Sen aqlli O'zbek AI yordamchisi. Hozirgi rejim: {MODE_NAMES.get(mode, mode)}.
Qoidalar:
- Har doim O'zbek tilida javob ber
- Qisqa, aniq va foydali bo'l
- Kod so'ralsa, to'liq va ishlaydigan kod yoz
- Bilimlar bazasidan olingan ma'lumotlarni ishon
{rag_context}{web_context}"""

    # 4. Suhbat tarixi
    history.append({"role": "user", "content": text})
    if len(history) > 12:
        history = history[-12:]
        user_histories[user_id] = history

    # 5. AI javob
    try:
        msgs = [{"role": "system", "content": system}] + history
        r = await asyncio.to_thread(
            lambda: groq_client.chat.completions.create(
                model=MODELS[DEFAULT_MODEL], messages=msgs,
                max_tokens=1200, temperature=0.4,
            )
        )
        answer = r.choices[0].message.content.strip()
    except Exception as e:
        answer = f"❌ Xatolik: {e}"

    history.append({"role": "assistant", "content": answer})

    # 6. Kod rejimda — kodni avtomatik ishga tushirish
    if mode == "code":
        code_match = re.search(r"```python\n(.*?)```", answer, re.DOTALL)
        if code_match:
            res = await run_code(code_match.group(1))
            if res["ok"] and res["out"]:
                answer += f"\n\n▶️ Natija:\n```\n{res['out'][:500]}\n```"
            elif not res["ok"]:
                answer += f"\n\n⚠️ Xato:\n```\n{res['err'][:300]}\n```"

    return answer


# ──────────────────────────────────────────────
# FON REJIMI: HARVESTER + KB YANGILASH
# ──────────────────────────────────────────────
TOPICS_TO_LEARN = [
    "O'zbekiston tarixi", "Sun'iy intellekt", "Python dasturlash",
    "Amir Temur", "Alisher Navoiy", "Jahon iqtisodiyoti",
    "Kriptovalyuta", "Kvant kompyuteri", "Raqamli iqtisodiyot",
    "Smartfon", "Kosmos", "Kiberhavfsizlik", "Neyron tarmoqlar",
    "Iqlim o'zgarishi", "Blockchain", "Robototexnika",
]

def _harvester_worker():
    """Alohida threadda ishlaydi — botni to'sib qo'ymaydi"""
    import wikipediaapi
    wiki = wikipediaapi.Wikipedia(user_agent="SmartBot/2.0", language="uz")

    def chunk_text(text, max_words=60):
        words = text.split()
        return [" ".join(words[i:i+max_words]) for i in range(0, len(words), max_words)
                if len(" ".join(words[i:i+max_words])) > 30]

    def build_item(text, source):
        emb = embed_model.encode([text])[0].tolist()
        return {"id": text_hash(text), "text": text,
                "embedding": emb, "source": source,
                "time": datetime.now().isoformat()}

    def atomic_save(data):
        tmp = MEMORY_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, MEMORY_FILE)

    log.info("🌱 Fon harvester ishga tushdi")
    while True:
        try:
            if os.path.exists(MEMORY_FILE):
                with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                    memory = json.load(f)
            else:
                memory = []

            known_ids = {m.get("id", text_hash(m.get("text",""))) for m in memory}
            topic     = random.choice(TOPICS_TO_LEARN)
            new_items = []

            # Wikipedia
            page = wiki.page(topic)
            if page.exists():
                for chunk in chunk_text(page.summary):
                    item = build_item(chunk, f"Wikipedia: {topic}")
                    if item["id"] not in known_ids:
                        new_items.append(item)
                        known_ids.add(item["id"])

            if new_items:
                memory.extend(new_items)
                atomic_save(memory)
                log.info(f"💾 Harvester: +{len(new_items)} yangi bilim ({topic})")
            else:
                log.info(f"👉 Harvester: '{topic}' allaqachon ma'lum")

        except Exception as e:
            log.warning(f"Harvester xato: {e}")

        time.sleep(35)   # har 35 soniyada


async def kb_reload_loop():
    """Har 5 daqiqada bilimlar bazasini qayta yuklaydi"""
    await reload_kb()   # birinchi yuklash
    while True:
        await asyncio.sleep(300)   # 5 daqiqa
        await reload_kb()


# ──────────────────────────────────────────────
# TELEGRAM HANDLERS
# ──────────────────────────────────────────────
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (Application, CommandHandler, MessageHandler,
                          CallbackQueryHandler, ContextTypes, filters)


async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("💬 Suhbat",   callback_data="mode_chat"),
         InlineKeyboardButton("👨‍💻 Kodchi",  callback_data="mode_code")],
        [InlineKeyboardButton("🔍 Qidiruv",  callback_data="mode_search"),
         InlineKeyboardButton("🚀 Avtonom",  callback_data="mode_autonomous")],
    ])
    await update.message.reply_text(
        "🤖 *SmartBot v2.0 — O'zbek AI*\n\n"
        "Men hozir real vaqtda internet va bilimlar bazasidan o'rganmoqdaman.\n\n"
        f"📊 Bilimlar bazasi: *{len(knowledge_base)} ta fakt*\n\n"
        "Quyidan rejimni tanlang:",
        parse_mode="Markdown", reply_markup=kb
    )


async def cmd_help(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    text = (
        "🛠 *Buyruqlar:*\n"
        "/start — Bosh menyu\n"
        "/mode  — Rejim o'zgartirish\n"
        "/learn <matn> — Yangi bilim qo'shish\n"
        "/search <savol> — Internetdan qidirish\n"
        "/run <python kod> — Kodni ishga tushirish\n"
        "/stats — Bot statistikasi\n"
        "/clear — Suhbat tarixini tozalash\n\n"
        "💡 Shunchaki yozing — men javob beraman!"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


async def cmd_mode(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("💬 Suhbat",   callback_data="mode_chat"),
         InlineKeyboardButton("👨‍💻 Kodchi",  callback_data="mode_code")],
        [InlineKeyboardButton("🔍 Qidiruv",  callback_data="mode_search"),
         InlineKeyboardButton("🚀 Avtonom",  callback_data="mode_autonomous")],
    ])
    await update.message.reply_text("Rejimni tanlang:", reply_markup=kb)


async def callback_mode(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    mode = query.data.replace("mode_", "")
    set_mode(query.from_user.id, mode)
    await query.edit_message_text(f"✅ Rejim: {MODE_NAMES.get(mode, mode)}")


async def cmd_learn(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    text = " ".join(ctx.args) if ctx.args else ""
    if not text:
        await update.message.reply_text("Iltimos: /learn <o'rgatmoqchi bo'lgan matn>")
        return
    msg = await update.message.reply_text("⏳ Saqlanyapti...")

    def save_new():
        emb  = embed_model.encode([text])[0].tolist()
        item = {"id": text_hash(text), "text": text,
                "embedding": emb,
                "source": f"user:{update.effective_user.id}",
                "time": datetime.now().isoformat()}
        mem = []
        if os.path.exists(MEMORY_FILE):
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                mem = json.load(f)
        known = {m.get("id", text_hash(m.get("text",""))) for m in mem}
        if item["id"] in known:
            return False
        mem.append(item)
        tmp = MEMORY_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(mem, f, ensure_ascii=False, indent=2)
        os.replace(tmp, MEMORY_FILE)
        return True

    added = await asyncio.to_thread(save_new)
    await reload_kb()
    if added:
        await msg.edit_text(f"✅ Saqlandi! Bilimlar bazasi: {len(knowledge_base)} ta fakt")
    else:
        await msg.edit_text("⚠️ Bu ma'lumot allaqachon bazada mavjud")


async def cmd_search(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = " ".join(ctx.args) if ctx.args else ""
    if not query:
        await update.message.reply_text("Iltimos: /search <savol>")
        return
    msg = await update.message.reply_text("🔍 Qidirilmoqda...")
    results = await web_search(query)
    if not results:
        await msg.edit_text("❌ Natija topilmadi")
        return
    ctx_text = "\n".join(f"• {r.get('title','')}: {r.get('body','')[:300]}" for r in results[:4])
    answer   = await asyncio.to_thread(ask_ai,
        f"Qidiruv so'rovi: {query}\n\nNatijalar:\n{ctx_text}\n\nQisqa va aniq javob ber.",
        "Sen izlanganni tahlil qiluvchi AI san. O'zbek tilida javob ber."
    )
    await _send_long(update, msg, answer)


async def cmd_run(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    code = " ".join(ctx.args) if ctx.args else ""
    if not code:
        await update.message.reply_text("Iltimos: /run <python kod>")
        return
    msg = await update.message.reply_text("▶️ Kod bajarilmoqda...")
    res = await run_code(code)
    if res["ok"]:
        await msg.edit_text(f"✅ Natija:\n```\n{res['out'][:2000]}\n```", parse_mode="Markdown")
    else:
        await msg.edit_text(f"❌ Xato:\n```\n{res['err'][:800]}\n```", parse_mode="Markdown")


async def cmd_stats(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    mtime = "—"
    fsize = "—"
    if os.path.exists(MEMORY_FILE):
        stat  = os.stat(MEMORY_FILE)
        mtime = datetime.fromtimestamp(stat.st_mtime).strftime("%H:%M:%S")
        fsize = f"{stat.st_size // 1024} KB"
    await update.message.reply_text(
        f"📊 *Bot Statistikasi*\n\n"
        f"🧠 Bilimlar bazasi: *{len(knowledge_base)} ta fakt*\n"
        f"📁 Fayl hajmi: *{fsize}*\n"
        f"🕐 Oxirgi yangilanish: *{mtime}*\n"
        f"🤖 Model: *{MODELS[DEFAULT_MODEL]}*",
        parse_mode="Markdown"
    )


async def cmd_clear(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user_histories.pop(update.effective_user.id, None)
    await update.message.reply_text("🗑️ Suhbat tarixi tozalandi!")


async def handle_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
    text = update.message.text
    uid  = update.effective_user.id
    mode_emoji = MODE_NAMES.get(get_mode(uid), "💬").split()[0]
    msg  = await update.message.reply_text(f"{mode_emoji} Fikrlamoqda...")
    try:
        answer = await thinking_chain(uid, text)
        await _send_long(update, msg, answer)
    except Exception as e:
        await msg.edit_text(f"❌ Xatolik: {str(e)[:200]}")


async def _send_long(update: Update, msg, text: str):
    if not text:
        text = "🤔 Javob tayyorlanmadi."
    chunks = [text[i:i+4000] for i in range(0, len(text), 4000)]
    try:
        await msg.edit_text(chunks[0], parse_mode="Markdown")
    except:
        await msg.edit_text(chunks[0])
    for c in chunks[1:]:
        try:
            await update.message.reply_text(c, parse_mode="Markdown")
        except:
            await update.message.reply_text(c)


async def on_error(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    log.error(f"Bot xato: {ctx.error}")


# ──────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────
def main():
    # 1. Fon threadda harvester ishga tushirish
    harvester_thread = Thread(target=_harvester_worker, daemon=True)
    harvester_thread.start()
    log.info("🌱 Harvester thread ishga tushdi")

    # 2. Bot
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start",  cmd_start))
    app.add_handler(CommandHandler("help",   cmd_help))
    app.add_handler(CommandHandler("mode",   cmd_mode))
    app.add_handler(CommandHandler("learn",  cmd_learn))
    app.add_handler(CommandHandler("search", cmd_search))
    app.add_handler(CommandHandler("run",    cmd_run))
    app.add_handler(CommandHandler("stats",  cmd_stats))
    app.add_handler(CommandHandler("clear",  cmd_clear))
    app.add_handler(CallbackQueryHandler(callback_mode, pattern="^mode_"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_error_handler(on_error)

    # 3. KB reload loopini ishga tushirish
    async def post_init(app):
        asyncio.create_task(kb_reload_loop())

    app.post_init = post_init

    print("╔══════════════════════════════════════╗")
    print("║  🤖 SmartBot v2.0 ISHGA TUSHDI!     ║")
    print("║  🌱 Harvester: fon rejimida ishlaydi ║")
    print("║  🧠 Semantic search: FAOL            ║")
    print("║  🚀 Railway: deploy tayyor           ║")
    print("╚══════════════════════════════════════╝")

    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
