import os
import shutil
import tempfile
from datetime import datetime, timedelta
from pypdf import PdfReader, PdfWriter


def get_pdf_page_count(pdf_path):
    reader = PdfReader(pdf_path)
    return len(reader.pages)


def cleanup_old_backups(base_pdf, days=90):
    base_dir = os.path.dirname(base_pdf)
    base_stem = os.path.splitext(os.path.basename(base_pdf))[0]
    tmp_dir = os.path.join(base_dir, "tmp")
    os.makedirs(tmp_dir, exist_ok=True)

    cutoff = datetime.now() - timedelta(days=days)

    for name in os.listdir(tmp_dir):
        if name.startswith(f"{base_stem}_backup_") and name.endswith(".pdf"):
            path = os.path.join(tmp_dir, name)
            if datetime.fromtimestamp(os.path.getmtime(path)) < cutoff:
                os.remove(path)


def make_backup(base_pdf):
    base_dir = os.path.dirname(base_pdf)
    base_stem = os.path.splitext(os.path.basename(base_pdf))[0]
    tmp_dir = os.path.join(base_dir, "tmp")
    os.makedirs(tmp_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(tmp_dir, f"{base_stem}_backup_{timestamp}.pdf")
    shutil.copy2(base_pdf, backup_path)
    return backup_path


def delete_pages(base_pdf, pages_to_delete):
    cleanup_old_backups(base_pdf)
    make_backup(base_pdf)

    reader = PdfReader(base_pdf)
    writer = PdfWriter()

    total_pages = len(reader.pages)

    # 0-based로 변환
    delete_set = {p - 1 for p in pages_to_delete if 1 <= p <= total_pages}

    for i in range(total_pages):
        if i not in delete_set:
            writer.add_page(reader.pages[i])

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        temp_path = tmp.name

    with open(temp_path, "wb") as f:
        writer.write(f)

    os.replace(temp_path, base_pdf)