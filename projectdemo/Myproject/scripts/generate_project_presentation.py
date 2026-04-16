from pathlib import Path
import textwrap


PAGE_WIDTH = 841.89
PAGE_HEIGHT = 595.28
MARGIN_X = 54
TOP_Y = 520
LINE_HEIGHT = 22

SLIDES = [
    (
        "Maid Hiring Management System",
        "Project Presentation",
        [
            "A web-based platform to connect customers with available maids in a secure and organized way.",
            "Built with HTML, CSS, JavaScript, Django, Python, and SQLite3.",
            "Supports customer, maid, and admin workflows in one integrated system.",
        ],
    ),
    (
        "Problem Statement",
        "Why this project is needed",
        [
            "Traditional maid hiring is mostly manual and unorganized.",
            "Customers face difficulty in finding trusted maids and tracking bookings.",
            "Manual systems do not maintain payments, ratings, and complaints properly.",
            "A digital solution improves transparency, record keeping, and service management.",
        ],
    ),
    (
        "Project Objective",
        "Main goal of the system",
        [
            "Provide an easy platform for users to search and hire maids.",
            "Maintain a structured database of users, maids, bookings, and payments.",
            "Enable feedback, ratings, and complaints for quality control.",
            "Help the admin manage the entire maid hiring process efficiently.",
        ],
    ),
    (
        "Technology Stack",
        "Tools used in development",
        [
            "Frontend: HTML, CSS, JavaScript",
            "Backend: Python with Django framework",
            "Database: SQLite3",
            "Platform: Windows-based web application",
        ],
    ),
    (
        "System Roles",
        "Three user types in the application",
        [
            "Customer: Registers, logs in, searches maids, books services, makes payments, gives feedback, raises complaints.",
            "Maid: Maintains service profile and monitors assigned bookings.",
            "Admin: Manages users, maids, bookings, payments, feedback, and complaints from a central dashboard.",
        ],
    ),
    (
        "Main Modules",
        "Core features of the project",
        [
            "User Management: registration, login, profile, and role handling.",
            "Maid Management: maid details, skills, salary, availability, verification, and ID proof.",
            "Booking Module: maid selection, date, time, duration, and status.",
            "Payment Module: amount, transaction ID, status, and payment date.",
            "Feedback and Complaint: ratings, comments, issue reporting, and status tracking.",
        ],
    ),
    (
        "System Workflow",
        "Step-by-step working",
        [
            "User registers and logs in to the system.",
            "Customer browses available maid profiles.",
            "Customer books a maid by selecting date, time, and duration.",
            "Maid or admin updates booking status.",
            "Customer makes payment and the transaction is recorded.",
            "After service completion, customer gives feedback or raises complaint if needed.",
        ],
    ),
    (
        "Advantages and Future Scope",
        "Conclusion of the project",
        [
            "Reduces manual effort and improves record maintenance.",
            "Makes maid hiring transparent, simple, and organized.",
            "Suitable for academic demonstration and further enhancement.",
            "Future scope includes payment gateway integration, notifications, uploads, reports, and mobile app support.",
        ],
    ),
]


def esc(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def wrap(text: str, width: int) -> list[str]:
    return textwrap.wrap(text, width=width) or [text]


def slide_stream(slide_no: int, title: str, subtitle: str, bullets: list[str], total: int) -> bytes:
    cmds = []
    cmds.append("0.06 0.15 0.26 rg")
    cmds.append(f"0 {PAGE_HEIGHT - 78:.2f} {PAGE_WIDTH:.2f} 78 re f")
    cmds.append("0.95 0.64 0.32 rg")
    cmds.append(f"0 0 {PAGE_WIDTH:.2f} 14 re f")

    cmds += [
        "BT",
        "/F2 28 Tf",
        "1 1 1 rg",
        f"1 0 0 1 {MARGIN_X} {PAGE_HEIGHT - 48:.2f} Tm",
        f"({esc(title)}) Tj",
        "ET",
        "BT",
        "/F1 16 Tf",
        "0.20 0.25 0.31 rg",
        f"1 0 0 1 {MARGIN_X} {TOP_Y:.2f} Tm",
        f"({esc(subtitle)}) Tj",
        "ET",
    ]

    y = TOP_Y - 44
    for bullet in bullets:
        lines = wrap("- " + bullet, 72)
        for line in lines:
            cmds += [
                "BT",
                "/F1 20 Tf",
                "0.15 0.17 0.20 rg",
                f"1 0 0 1 {MARGIN_X} {y:.2f} Tm",
                f"({esc(line)}) Tj",
                "ET",
            ]
            y -= LINE_HEIGHT
        y -= 8

    cmds += [
        "BT",
        "/F1 12 Tf",
        "0.35 0.38 0.42 rg",
        f"1 0 0 1 {MARGIN_X} 22 Tm",
        "(Maid Hiring Management System) Tj",
        "ET",
        "BT",
        "/F1 12 Tf",
        "0.35 0.38 0.42 rg",
        f"1 0 0 1 {PAGE_WIDTH - 100:.2f} 22 Tm",
        f"(Slide {slide_no} of {total}) Tj",
        "ET",
    ]
    return ("\n".join(cmds) + "\n").encode("latin-1", errors="replace")


class PDFBuilder:
    def __init__(self):
        self.objects: list[bytes] = []

    def add(self, data: bytes) -> int:
        self.objects.append(data)
        return len(self.objects)

    def build(self, root_id: int) -> bytes:
        out = [b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"]
        offsets = [0]
        current = len(out[0])
        for i, obj in enumerate(self.objects, start=1):
            offsets.append(current)
            chunk = f"{i} 0 obj\n".encode("ascii") + obj + b"\nendobj\n"
            out.append(chunk)
            current += len(chunk)
        xref_offset = current
        xref = [f"xref\n0 {len(self.objects) + 1}\n".encode("ascii"), b"0000000000 65535 f \n"]
        for off in offsets[1:]:
            xref.append(f"{off:010d} 00000 n \n".encode("ascii"))
        trailer = f"trailer\n<< /Size {len(self.objects) + 1} /Root {root_id} 0 R >>\nstartxref\n{xref_offset}\n%%EOF".encode(
            "ascii"
        )
        out.extend(xref)
        out.append(trailer)
        return b"".join(out)


def generate(output: Path) -> None:
    pdf = PDFBuilder()
    font1 = pdf.add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    font2 = pdf.add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")

    page_ids = []
    pending_page_objects = []

    for idx, (title, subtitle, bullets) in enumerate(SLIDES, start=1):
        stream = slide_stream(idx, title, subtitle, bullets, len(SLIDES))
        content_id = pdf.add(b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"endstream")
        pending_page_objects.append(content_id)

    pages_id = len(pdf.objects) + len(SLIDES) + 1

    for content_id in pending_page_objects:
        page_id = pdf.add(
            (
                f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {PAGE_WIDTH:.2f} {PAGE_HEIGHT:.2f}] "
                f"/Resources << /Font << /F1 {font1} 0 R /F2 {font2} 0 R >> >> "
                f"/Contents {content_id} 0 R >>"
            ).encode("ascii")
        )
        page_ids.append(page_id)

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    actual_pages_id = pdf.add(f"<< /Type /Pages /Count {len(page_ids)} /Kids [{kids}] >>".encode("ascii"))
    catalog_id = pdf.add(f"<< /Type /Catalog /Pages {actual_pages_id} 0 R >>".encode("ascii"))
    output.write_bytes(pdf.build(catalog_id))


if __name__ == "__main__":
    out = Path("Maid_Hiring_Management_System_Presentation_v2.pdf")
    generate(out)
    print(out.resolve())
