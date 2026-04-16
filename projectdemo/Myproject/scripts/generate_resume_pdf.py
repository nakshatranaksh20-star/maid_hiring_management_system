from __future__ import annotations

import textwrap
from pathlib import Path


PAGE_WIDTH = 595
PAGE_HEIGHT = 842
LEFT = 48
RIGHT = 48
TOP = 50
BOTTOM = 50
CONTENT_WIDTH = PAGE_WIDTH - LEFT - RIGHT


def pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def wrap_text(text: str, width: int) -> list[str]:
    return textwrap.wrap(text, width=width, break_long_words=False, break_on_hyphens=False)


def draw_text(commands: list[str], x: int, y: int, text: str, font: str, size: int) -> None:
    commands.append("BT")
    commands.append(f"/{font} {size} Tf")
    commands.append(f"1 0 0 1 {x} {y} Tm")
    commands.append(f"({pdf_escape(text)}) Tj")
    commands.append("ET")


def build_resume_lines() -> list[tuple[str, str]]:
    lines: list[tuple[str, str]] = []

    lines.append(("name", "NAKSHATRA"))
    lines.append(("title", "Bachelor of Computer Applications (BCA)"))
    lines.append(("contact", "Phone: 8050098854  |  Email: nakshatranaksh20@gmail.com"))
    lines.append(("contact", "Address: 9-12-17/1, Maddipet Near Maddipet School, Gadwal Road, Raichur, Karnataka - 584101"))
    lines.append(("space", ""))

    lines.append(("section", "PROFESSIONAL SUMMARY"))
    summary = (
        "Motivated BCA student with basic knowledge of HTML, CSS, Python, and Java. Interested in "
        "web development and building simple software projects."
    )
    for line in wrap_text(summary, 92):
        lines.append(("body", line))
    lines.append(("space", ""))

    lines.append(("section", "EDUCATION"))
    lines.append(("subhead", "Bachelor of Computer Applications (BCA)"))
    lines.append(("meta", "Karnataka University | 2023 - 2026"))
    lines.append(("space", ""))

    lines.append(("section", "TECHNICAL SKILLS"))
    skills = "HTML, CSS, Python, Java"
    for line in wrap_text(f"Languages & Tools: {skills}", 92):
        lines.append(("body", line))
    lines.append(("space", ""))

    lines.append(("section", "ACADEMIC PROJECT"))
    lines.append(("subhead", "Maid Hiring Management System"))
    lines.append(("meta", "Django | Python | SQLite3 | HTML | CSS | JavaScript"))
    bullets = [
        "Developed a full-stack web application using Django, Python, SQLite3, HTML, CSS, and JavaScript to manage maid hiring workflows.",
        "Implemented user authentication, maid profiles, booking management, payment tracking, feedback, complaints, and role-based dashboards for customers, maids, and administrators.",
        "Built responsive interfaces and integrated backend modules to improve usability, transparency, and service management.",
    ]
    for bullet in bullets:
        wrapped = wrap_text(f"- {bullet}", 90)
        for i, line in enumerate(wrapped):
            lines.append(("body", line if i == 0 else f"  {line}"))
    lines.append(("space", ""))

    lines.append(("section", "CERTIFICATIONS"))
    certification = (
        "Completed a Generative AI workshop conducted by NxtWave under the guidance of AI expert "
        "Mr. Abhinav Devaguptapu, focused on AI fundamentals and building basic generative AI models."
    )
    for line in wrap_text(certification, 92):
        lines.append(("body", line))
    lines.append(("space", ""))

    lines.append(("section", "LANGUAGES"))
    lines.append(("body", "English, Kannada, Hindi, Telugu"))

    return lines


def create_pdf(output_path: Path) -> None:
    lines = build_resume_lines()
    commands: list[str] = []
    y = PAGE_HEIGHT - TOP

    for kind, text in lines:
        if kind == "space":
          y -= 10
          continue
        if kind == "name":
            draw_text(commands, 215, y, text, "F2", 20)
            y -= 24
        elif kind == "title":
            draw_text(commands, 180, y, text, "F1", 11)
            y -= 18
        elif kind == "contact":
            draw_text(commands, LEFT, y, text, "F1", 10)
            y -= 14
        elif kind == "section":
            draw_text(commands, LEFT, y, text, "F2", 11)
            y -= 6
            commands.append(f"{LEFT} {y} m {PAGE_WIDTH - RIGHT} {y} l S")
            y -= 14
        elif kind == "subhead":
            draw_text(commands, LEFT, y, text, "F2", 11)
            y -= 14
        elif kind == "meta":
            draw_text(commands, LEFT, y, text, "F3", 10)
            y -= 14
        else:
            draw_text(commands, LEFT, y, text, "F1", 10)
            y -= 13

        if y < BOTTOM:
            raise ValueError("Resume content exceeded one page.")

    content_stream = "\n".join(commands).encode("latin-1", errors="replace")

    objects: list[bytes] = []
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    objects.append(
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {PAGE_WIDTH} {PAGE_HEIGHT}] "
        f"/Contents 4 0 R /Resources << /Font << /F1 5 0 R /F2 6 0 R /F3 7 0 R >> >> >>".encode("latin-1")
    )
    objects.append(
        f"<< /Length {len(content_stream)} >>\nstream\n".encode("latin-1")
        + content_stream
        + b"\nendstream"
    )
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]

    for index, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{index} 0 obj\n".encode("latin-1"))
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")

    xref_start = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("latin-1"))

    pdf.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_start}\n%%EOF"
        ).encode("latin-1")
    )

    output_path.write_bytes(pdf)


if __name__ == "__main__":
    output = Path(r"C:\Users\NAKSHTRA\Desktop\projectdemo\Myproject\Nakshtra_Traditional_Resume.pdf")
    create_pdf(output)
    print(output)
