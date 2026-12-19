import io
import streamlit as st

from modules.document_engine import (
    extract_pdf_pages, extract_docx_text, split_pages_into_chunks,
    split_text_into_chunks,
)
from modules.llm_engine import answer_prompt, ask_local_model, check_ollama, summary_prompt
from modules.ocr_engine import extract_image_text
from modules.rag_engine import retrieve_cached

st.set_page_config(page_title="نبض تك | NabdTech", page_icon="💓", layout="wide")
st.markdown("""<style>
.stApp {direction:rtl;text-align:right} h1,h2,h3,p,label {text-align:right}
[data-testid="stChatMessage"] {direction:rtl;text-align:right}
[data-testid="stFileUploader"] {direction:rtl}
</style>""", unsafe_allow_html=True)

s = st.session_state
for key, default in {
    "chunks": [], "document_text": "", "document_names": [],
    "chat": [], "uploader_key": 0, "last_retrieval": "", "embedding_vectors": None, "embedding_failed": False,
}.items():
    s.setdefault(key, default)

st.title("💓 نبض تك | NabdTech")
st.caption("مساعد عربي محلي لقراءة المستندات والبحث فيها وتلخيصها.")

with st.sidebar:
    st.header("إعدادات المساعدة")
    domain = st.selectbox("مجال المساعدة", ["عام", "تقني", "طبي تعليمي"])
    semantic = st.checkbox("تفعيل البحث الدلالي Embeddings", value=True,
                           help="يتطلب تنزيل نموذج bge-m3 في Ollama. عند عدم توفره يستخدم البحث بالكلمات تلقائياً.")
    ollama_ok, ollama_message = check_ollama()
    (st.success if ollama_ok else st.warning)(ollama_message)
    st.caption("المعالجة محلية على الحاسوب عند تشغيل Ollama وTesseract محلياً.")
    if st.button("مسح المحادثة والملفات", use_container_width=True):
        s.chunks, s.document_text, s.document_names, s.chat = [], "", [], []
        s.embedding_vectors, s.embedding_failed = None, False
        s.uploader_key += 1
        st.rerun()

st.subheader("📁 رفع الملفات")
files = st.file_uploader(
    "PDF، Word، TXT أو صور PNG/JPG/JPEG",
    type=["pdf", "docx", "txt", "png", "jpg", "jpeg"],
    accept_multiple_files=True, key=f"files_{s.uploader_key}")

if st.button("⚙️ معالجة وفهرسة الملفات", type="primary", use_container_width=True):
    if not files:
        st.warning("اختر ملفاً واحداً على الأقل.")
    else:
        all_chunks, all_text, names, errors = [], [], [], []
        bar = st.progress(0)
        for i, f in enumerate(files):
            try:
                name = f.name
                lower = name.lower()
                if lower.endswith(".pdf"):
                    pages = extract_pdf_pages(f)
                    chunks = split_pages_into_chunks(pages, name)
                    extracted = "\n\n".join(f"[صفحة {p['page']}]\n{p['text']}" for p in pages)
                elif lower.endswith(".docx"):
                    extracted = extract_docx_text(f)
                    chunks = split_text_into_chunks(extracted, name)
                elif lower.endswith(".txt"):
                    extracted = f.getvalue().decode("utf-8-sig", errors="replace")
                    chunks = split_text_into_chunks(extracted, name)
                else:
                    extracted = extract_image_text(f)
                    chunks = split_text_into_chunks(extracted, name)
                if extracted.strip():
                    all_text.append(f"===== {name} =====\n{extracted}")
                    all_chunks.extend(chunks)
                    names.append(name)
                else:
                    errors.append(f"{name}: لم يتم استخراج نص.")
            except Exception as exc:
                errors.append(f"{f.name}: {exc}")
            bar.progress((i + 1) / len(files))
        s.chunks = all_chunks
        s.embedding_vectors, s.embedding_failed = None, False
        s.document_text = "\n\n".join(all_text)
        s.document_names = names
        if all_chunks:
            st.success(f"اكتملت المعالجة: {len(names)} ملف، {len(all_chunks)} مقطع.")
        for error in errors:
            st.warning(error)
        if not all_chunks:
            st.error("لم يتم استخراج نص قابل للبحث. تحقق من الملف ومحرك OCR.")

if s.chunks:
    a, b = st.columns(2)
    a.metric("الملفات المعالجة", len(s.document_names))
    b.metric("المقاطع المفهرسة", len(s.chunks))
    with st.expander("عرض النص المستخرج"):
        st.text_area("النص", s.document_text, height=250, disabled=True)
    st.download_button("تنزيل النص المستخرج TXT", s.document_text.encode("utf-8"),
                       file_name="nabdtech_extracted.txt", mime="text/plain")

st.subheader("📝 تلخيص المستندات")
if st.button("إنشاء ملخص", use_container_width=True):
    if not s.document_text:
        st.info("ارفع مستنداً وعالجه أولاً.")
    else:
        with st.spinner("يجري التلخيص بالنموذج المحلي..."):
            summary = ask_local_model(summary_prompt(s.document_text[:9000]))
        st.markdown("#### الملخص")
        st.write(summary)
        if len(s.document_text) > 9000:
            st.caption("اقتصر التلخيص على أول 9000 حرف لتقليل استهلاك الذاكرة.")

st.subheader("💬 اسأل نبض تك")
for role, content in s.chat:
    st.chat_message(role).write(content)
question = st.chat_input("اكتب سؤالك عن المستندات أو سؤالاً عاماً...")
if question:
    s.chat.append(("user", question))
    st.chat_message("user").write(question)
    selected = []
    if s.chunks:
        with st.spinner("يجري البحث في المستندات..."):
            selected, method, new_vectors = retrieve_cached(
                question, s.chunks, cached_vectors=s.embedding_vectors, limit=5,
                prefer_semantic=(semantic and not s.embedding_failed))
            if semantic and new_vectors is None:
                s.embedding_failed = True
            s.embedding_vectors = new_vectors
        s.last_retrieval = method
        context_parts = []
        for item in selected:
            page = f"، الصفحة {item['page']}" if item.get("page") else ""
            context_parts.append(f"[المصدر: {item['source']}{page}]\n{item['text']}")
        context = "\n\n".join(context_parts) or "لم يتم العثور على مقطع ذي صلة في الملفات المرفوعة."
    else:
        method = "لا يوجد مستند"
        context = "لا يوجد مستند مرفوع. أجب إجابة عامة وصرح بأنها ليست مستندة إلى ملف."
    with st.chat_message("assistant"):
        with st.spinner("نبض تك يولد الإجابة محلياً..."):
            answer = ask_local_model(answer_prompt(question, context, domain))
        st.write(answer)
        st.caption(f"طريقة الاسترجاع: {method}")
    s.chat.append(("assistant", answer))
    if selected:
        with st.expander("المصادر والمقاطع المرجعية"):
            for item in selected:
                page = f" — الصفحة {item['page']}" if item.get("page") else ""
                st.markdown(f"**{item['source']}{page}**")
                st.write(item["text"])

if s.chat:
    chat_text = "\n\n".join(("المستخدم: " if r == "user" else "نبض تك: ") + c for r, c in s.chat)
    st.download_button("تنزيل المحادثة TXT", chat_text.encode("utf-8"),
                       file_name="nabdtech_chat.txt", mime="text/plain")

st.divider()
st.warning("تنبيه: المجال الطبي تعليمي فقط ولا يقدم تشخيصاً أو علاجاً. راجع المعلومات المهمة من مصادر موثوقة. لا ترفع ملفات حساسة إلى أجهزة أو شبكات غير موثوقة.")
st.caption("NabdTech 2.0 | مشروع أكاديمي قيد الاختبار. لا تُعد الإجابات مضمونة الصحة.")
