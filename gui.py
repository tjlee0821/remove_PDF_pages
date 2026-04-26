import os
import tkinter as tk
import tkinter.messagebox as messagebox
from tkinterdnd2 import DND_FILES

from pdf_utils import get_pdf_page_count, delete_pages


def parse_pages(text):
    pages = set()

    text = text.strip().replace(" ", "")
    if not text:
        return []

    parts = text.split(",")

    for part in parts:
        if not part:
            continue

        # 혹시 긴 대시가 들어온 경우도 일반 - 로 변환
        part = part.replace("–", "-").replace("—", "-")

        if "-" in part:
            start_text, end_text = part.split("-", 1)

            if not start_text.isdigit() or not end_text.isdigit():
                raise ValueError("Invalid range")

            start = int(start_text)
            end = int(end_text)

            if start > end:
                start, end = end, start

            pages.update(range(start, end + 1))
        else:
            if not part.isdigit():
                raise ValueError("Invalid page")

            pages.add(int(part))

    return sorted(pages)


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF 페이지 삭제")
        self.root.geometry("450x450")

        self.base_pdf = None
        self.total_pages = 0

        tk.Label(
            root,
            text="PDF 드래그\n\n삭제할 페이지 입력 (예: 1,3,5 또는 2-10)",
            font=("Arial", 14),
            justify="center"
        ).pack(pady=20)

        self.status = tk.Label(root, text="기준 PDF 없음", fg="gray")
        self.status.pack()

        self.page_info = tk.Label(root, text="")
        self.page_info.pack(pady=10)

        self.entry = tk.Entry(root, font=("Arial", 14), justify="center")
        self.entry.pack(pady=10)

        tk.Button(root, text="삭제 실행", command=self.run_delete).pack(pady=20)

        root.drop_target_register(DND_FILES)
        root.dnd_bind("<<Drop>>", self.on_drop)

    def on_drop(self, event):
        files = self.root.tk.splitlist(event.data)
        pdfs = [f for f in files if f.lower().endswith(".pdf")]

        if not pdfs:
            messagebox.showwarning("경고", "PDF만 드롭하세요.")
            return

        self.base_pdf = pdfs[0]
        self.total_pages = get_pdf_page_count(self.base_pdf)

        self.status.config(text=os.path.basename(self.base_pdf))
        self.page_info.config(text=f"총 페이지: {self.total_pages}")

    def run_delete(self):
        if not self.base_pdf:
            messagebox.showwarning("경고", "PDF 먼저 선택")
            return

        text = self.entry.get().strip()

        try:
            pages = parse_pages(text)
        except Exception:
            messagebox.showwarning("경고", "형식: 1,3,5 또는 2-10")
            return

        if not pages:
            messagebox.showwarning("경고", "삭제할 페이지를 입력하세요.")
            return

        invalid_pages = [p for p in pages if p < 1 or p > self.total_pages]
        if invalid_pages:
            messagebox.showwarning(
                "경고",
                f"페이지 번호는 1부터 {self.total_pages} 사이여야 합니다."
            )
            return

        confirm = messagebox.askyesno(
            "삭제 확인",
            f"다음 페이지를 삭제할까요?\n\n{pages}"
        )

        if not confirm:
            return

        delete_pages(self.base_pdf, pages)

        self.total_pages = get_pdf_page_count(self.base_pdf)
        self.page_info.config(text=f"총 페이지: {self.total_pages}")
        self.entry.delete(0, tk.END)

        messagebox.showinfo("완료", "삭제 완료")