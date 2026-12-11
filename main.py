import os
import re
from datetime import datetime
import flet as ft
from fpdf import FPDF


def calculate_age_from_dob(dob_str: str) -> str:
    """Calculates exact age in years from DD-MM-YYYY or DD/MM/YYYY."""
    cleaned = dob_str.strip().replace("/", "-")
    for fmt in ("%d-%m-%Y", "%d-%m-%y"):
        try:
            birth_date = datetime.strptime(cleaned, fmt)
            today = datetime.today()
            years = today.year - birth_date.year - (
                (today.month, today.day) < (birth_date.month, birth_date.day)
            )
            if 0 <= years <= 100:
                return str(years)
        except ValueError:
            continue
    return ""


def validate_indian_mobile(raw_num: str) -> tuple[bool, str]:
    """Validates a strict 10-digit Indian mobile number (starts with 6-9) and returns +91 formatted string."""
    digits = re.sub(r"\D", "", (raw_num or "").strip())
    if len(digits) != 10 or digits[0] not in "6789":
        return False, ""
    return True, f"+91 {digits}"


def calculate_grade_and_percentage(marks_str: str) -> tuple[bool, str, float]:
    """Validates marks (0..100) and returns (is_valid, formatted_grade_pct, numeric_val)."""
    raw = marks_str.strip()
    if not raw:
        return False, "", 0.0
    try:
        val = float(raw)
    except ValueError:
        return False, "Invalid", 0.0

    if val < 0 or val > 100:
        return False, "Max 100!", val

    pct_display = f"{int(val)}%" if val.is_integer() else f"{val:.1f}%"
    if val >= 91:
        grade = "A1"
    elif val >= 81:
        grade = "A2"
    elif val >= 71:
        grade = "B1"
    elif val >= 61:
        grade = "B2"
    elif val >= 51:
        grade = "C1"
    elif val >= 41:
        grade = "C2"
    elif val >= 35:
        grade = "D"
    else:
        grade = "E (Needs Support)"
    return True, f"{pct_display} ({grade})", val


class CaseStudyPDF(FPDF):
    def __init__(self, school_name: str):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.school_name = school_name
        self.set_margins(left=11, top=9, right=11)
        self.set_auto_page_break(auto=True, margin=10)

    def header(self):
        self.set_text_color(20, 45, 95)
        self.set_font("Times", "B", 13.5)
        self.cell(0, 6, self.school_name.upper(), align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(130, 35, 55)
        self.set_font("Times", "B", 10.5)
        self.cell(0, 5, "COMPREHENSIVE STUDENT CASE STUDY & INTERVENTION REPORT", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(20, 45, 95)
        self.line(11, self.get_y() + 1, 199, self.get_y() + 1)
        self.ln(2.5)

    def section_banner(self, title: str, rgb: tuple[int, int, int]):
        self.ln(1.8)
        self.set_fill_color(*rgb)
        self.set_text_color(255, 255, 255)
        self.set_font("Times", "B", 9.8)
        self.cell(0, 5.5, f"  {title}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(25, 25, 25)

    def kv_row(self, k1: str, v1: str, k2: str, v2: str, label_bg: tuple[int, int, int]):
        w = [38, 56, 38, 56]
        h = 5.0
        self.set_draw_color(160, 170, 185)
        self.set_fill_color(*label_bg)
        self.set_text_color(20, 35, 65)
        self.set_font("Times", "B", 8.8)
        self.cell(w[0], h, f" {k1}", border=1, fill=True)

        self.set_text_color(20, 20, 20)
        self.set_font("Times", "", 8.8)
        self.cell(w[1], h, f" {self._clean(v1)[:34]}", border=1)

        self.set_text_color(20, 35, 65)
        self.set_font("Times", "B", 8.8)
        self.cell(w[2], h, f" {k2}", border=1, fill=True)

        self.set_text_color(20, 20, 20)
        self.set_font("Times", "", 8.8)
        self.cell(w[3], h, f" {self._clean(v2)[:34]}", border=1, new_x="LMARGIN", new_y="NEXT")

    def full_width_row(self, label: str, value: str, label_bg: tuple[int, int, int]):
        w_label = 38
        w_val = 150
        h = 5.0
        self.set_draw_color(160, 170, 185)
        self.set_fill_color(*label_bg)
        self.set_text_color(20, 35, 65)
        self.set_font("Times", "B", 8.8)
        self.cell(w_label, h, f" {label}", border=1, fill=True)

        self.set_text_color(20, 20, 20)
        self.set_font("Times", "", 8.8)
        self.cell(w_val, h, f" {self._clean(value)[:95]}", border=1, new_x="LMARGIN", new_y="NEXT")

    @staticmethod
    def _clean(text: str) -> str:
        return str(text).encode("latin-1", "replace").decode("latin-1")


def generate_a4_case_study_pdf(data: dict, output_path: str):
    pdf = CaseStudyPDF(data["school_name"])
    pdf.add_page()

    # 1. Student Identification & Detailed Address
    pdf.section_banner("1. STUDENT IDENTIFICATION & RESIDENTIAL ADDRESS", (26, 54, 104))
    full_student_name = f"{data['first_name']} {data['last_name']}".strip()
    pdf.kv_row("Student Name:", full_student_name, "Class & Section:", data["student_class"], (235, 241, 252))
    pdf.kv_row("Roll No / Adm No:", f"{data['roll_no']} / {data['admission_no']}", "DOB & Age:", f"{data['dob']} ({data['age']} Yrs)", (235, 241, 252))
    pdf.kv_row("Gender:", data["gender"], "Mother Tongue / Medium:", f"{data['mother_tongue']} / {data['medium']}", (235, 241, 252))
    pdf.kv_row("Aadhaar No:", data["aadhaar_no"], "PEN / APAAR ID:", f"{data['pen_no']} / {data['apaar_id']}", (235, 241, 252))
    pdf.kv_row("House No:", data["house_no"], "Street / Lane:", data["street_lane"], (235, 241, 252))
    pdf.kv_row("City / Town:", data["city"], "District:", data["district"], (235, 241, 252))
    pdf.kv_row("State & PIN Code:", f"{data['state']} - {data['pin_code']}", "House Structure:", f"{data['house_type']} ({data['floors']} Flr, {data['ownership']})", (235, 241, 252))

    # 2. Family Background & Home Environment
    pdf.section_banner("2. FAMILY BACKGROUND & HOME ENVIRONMENT", (15, 105, 110))
    f_w = [38, 50, 50, 50]
    pdf.set_fill_color(228, 246, 246)
    pdf.set_text_color(12, 70, 75)
    pdf.set_font("Times", "B", 8.8)
    for idx, col_h in enumerate(["Particulars", "Father", "Mother", "Guardian (If Any)"]):
        pdf.cell(f_w[idx], 5.0, f" {col_h}", border=1, fill=True, new_x=("LMARGIN" if idx == 3 else "RIGHT"), new_y=("NEXT" if idx == 3 else "TOP"))

    fam_rows = [
        ("Full Name", data["father_name"], data["mother_name"], data["guardian_name"]),
        ("Qualification", data["father_qual"], data["mother_qual"], data["guardian_qual"]),
        ("Occupation", data["father_occ"], data["mother_occ"], data["guardian_occ"]),
        ("Annual/Monthly Inc.", data["father_inc"], data["mother_inc"], data["guardian_inc"]),
        ("Mobile Number", data["father_mobile"], data["mother_mobile"], data["guardian_mobile"]),
    ]
    for label, v_f, v_m, v_g in fam_rows:
        pdf.set_fill_color(240, 250, 250)
        pdf.set_text_color(15, 75, 80)
        pdf.set_font("Times", "B", 8.6)
        pdf.cell(f_w[0], 4.8, f" {label}", border=1, fill=True)
        pdf.set_text_color(20, 20, 20)
        pdf.set_font("Times", "", 8.6)
        pdf.cell(f_w[1], 4.8, f" {pdf._clean(v_f or '-')[:28]}", border=1)
        pdf.cell(f_w[2], 4.8, f" {pdf._clean(v_m or '-')[:28]}", border=1)
        pdf.cell(f_w[3], 4.8, f" {pdf._clean(v_g or '-')[:28]}", border=1, new_x="LMARGIN", new_y="NEXT")

    pdf.full_width_row(
        "Home Environment:",
        f"{data['family_type']} | Children: {data['total_children']} (Order: {data['birth_order']}) | Study Env: {data['study_env']} | Attitude: {data['parent_attitude']}",
        (228, 246, 246),
    )

    # 3. Physical & Health Profile
    pdf.section_banner("3. PHYSICAL & HEALTH PROFILE", (25, 115, 70))
    pdf.kv_row("Height / Weight:", f"{data['height_cm']} cm / {data['weight_kg']} kg", "Blood Group:", data["blood_group"], (232, 248, 238))
    pdf.kv_row("Vision / Hearing:", f"{data['sight']} / {data['hearing']}", "Speech / Health:", f"{data['speech']} / {data['chronic_health']}", (232, 248, 238))

    # 4. Academic & Cognitive Performance (5 Mandatory + Up to 3 Optional Subjects)
    subj_count = len(data["subjects"])
    pdf.section_banner(f"4. ACADEMIC PERFORMANCE & COGNITIVE PROFILE ({subj_count} SUBJECTS)", (55, 65, 145))
    pdf.kv_row("Attendance:", data["attendance"], "Grasping Power:", data["grasping_power"], (236, 238, 252))
    pdf.kv_row("Handwriting / HW:", f"{data['handwriting']} / {data['homework']}", "Class Concentration:", data["concentration"], (236, 238, 252))
    pdf.kv_row("Strong Subjects:", data["strong_subjects"], "Weak Subjects:", data["weak_subjects"], (236, 238, 252))

    s_w = [12, 48, 20, 28, 80]
    pdf.set_fill_color(228, 232, 252)
    pdf.set_text_color(35, 45, 110)
    pdf.set_font("Times", "B", 8.6)
    for idx, h_txt in enumerate(["S.No", "Subject", "Marks", "% & Grade", "Subject Teacher Observation"]):
        pdf.cell(s_w[idx], 5.0, f" {h_txt}", border=1, fill=True, new_x=("LMARGIN" if idx == 4 else "RIGHT"), new_y=("NEXT" if idx == 4 else "TOP"))

    for idx, subj in enumerate(data["subjects"], start=1):
        pdf.set_text_color(20, 20, 20)
        pdf.set_font("Times", "", 8.6)
        pdf.cell(s_w[0], 4.7, f" {idx}", border=1)
        pdf.set_font("Times", "B", 8.6)
        pdf.cell(s_w[1], 4.7, f" {pdf._clean(subj['name'])[:26]}", border=1)
        pdf.set_font("Times", "", 8.6)
        pdf.cell(s_w[2], 4.7, f" {pdf._clean(subj['marks'])}/100", border=1)
        pdf.set_text_color(25, 60, 130)
        pdf.set_font("Times", "B", 8.6)
        pdf.cell(s_w[3], 4.7, f" {pdf._clean(subj['grade_pct'])}", border=1)
        pdf.set_text_color(20, 20, 20)
        pdf.set_font("Times", "", 8.6)
        pdf.cell(s_w[4], 4.7, f" {pdf._clean(subj['remark'])[:48]}", border=1, new_x="LMARGIN", new_y="NEXT")

    pdf.set_fill_color(236, 238, 252)
    pdf.set_text_color(35, 45, 110)
    pdf.set_font("Times", "B", 8.8)
    pdf.cell(188, 5.0, f" Overall {subj_count}-Subject Total: {data['total_marks_display']}   |   Aggregate Percentage & Grade: {data['overall_grade_pct']}", border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

    # 5. Socio-Emotional & Behavioral Traits
    pdf.section_banner("5. SOCIO-EMOTIONAL & BEHAVIORAL TRAITS", (105, 45, 125))
    pdf.kv_row("Peer Relations:", data["peer_relations"], "Participation:", data["leadership"], (246, 235, 250))
    pdf.kv_row("Emotional State:", data["emotional_state"], "Hobbies / Talents:", data["hobbies"], (246, 235, 250))

    # 6. Problem Statement & Evidence
    pdf.section_banner("6. PROBLEM STATEMENT & EVIDENCE COLLECTED", (150, 35, 50))
    pdf.set_x(pdf.l_margin)
    pdf.set_text_color(30, 30, 30)
    pdf.set_font("Times", "I", 8.8)
    pdf.multi_cell(pdf.epw, 4.4, pdf._clean(f"Evidence Sources: {data['data_methods']}"))
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Times", "", 9.0)
    pdf.multi_cell(pdf.epw, 4.5, pdf._clean(data["problem_statement"]))

    # 7. Root Cause Analysis
    pdf.section_banner("7. ROOT CAUSE ANALYSIS", (155, 85, 20))
    pdf.set_x(pdf.l_margin)
    pdf.set_text_color(115, 55, 10)
    pdf.set_font("Times", "B", 8.8)
    pdf.multi_cell(pdf.epw, 4.4, pdf._clean(f"Primary Factor: {data['root_cause_type']}"))
    pdf.set_x(pdf.l_margin)
    pdf.set_text_color(25, 25, 25)
    pdf.set_font("Times", "", 9.0)
    pdf.multi_cell(pdf.epw, 4.5, pdf._clean(data["root_causes"]))

    # 8. Remedial Measures & Interventions
    pdf.section_banner("8. REMEDIAL MEASURES & INTERVENTION PLAN", (20, 100, 85))
    pdf.set_x(pdf.l_margin)
    pdf.set_text_color(20, 20, 20)
    pdf.set_font("Times", "", 9.0)
    pdf.multi_cell(
       pdf.epw,
        4.5,
        pdf._clean(
            f"- Classroom Teacher Actions: {data['teacher_actions']}\n"
            f"- Special Coaching / Counseling: {data['counseling_details']}\n"
            f"- Home-School Collaboration (Parents): {data['parent_actions']}"
        ),
    )

    # 9. Monitoring, Follow-Up & Signatures
    pdf.section_banner("9. MONITORING, FOLLOW-UP & OUTCOMES", (45, 70, 95))
    pdf.set_x(pdf.l_margin)
    pdf.set_text_color(20, 20, 20)
    pdf.set_font("Times", "", 9.0)
    pdf.multi_cell(
        pdf.epw,
        4.5,
        pdf._clean(
            f"Target Review Period: {data['review_days']} | Measurable Goal: {data['measurable_goal']}\n"
            f"Academic Progress: {data['academic_outcome']}   |   Behavioral Progress: {data['behavioral_outcome']}"
        ),
    )

    pdf.ln(6)
    pdf.set_text_color(20, 45, 95)
    pdf.set_font("Times", "B", 9.0)
    pdf.cell(62, 5, f"Date: {data['assessment_date']}", align="L")
    pdf.cell(62, 5, "Parent / Guardian Signature", align="C")
    pdf.cell(64, 5, "Class Teacher & Principal Signature", align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.output(output_path)


def get_pdf_output_path(filename: str) -> str:
    """Saves into Downloads folder if available, otherwise local Generated_Case_Studies folder."""
    downloads_dir = os.path.join(os.path.expanduser("~"), "Downloads")
    if os.path.isdir(downloads_dir):
        target_dir = os.path.join(downloads_dir, "Student_Case_Studies")
    else:
        target_dir = os.path.abspath("Generated_Case_Studies")
    os.makedirs(target_dir, exist_ok=True)
    return os.path.join(target_dir, filename)


def section_card(title: str, subtitle: str, header_color: str, card_bg: str, border_color: str, controls: list):
    """Wraps each section in a color-coded visual block with custom typography."""
    return ft.Container(
        bgcolor=card_bg,
        border=ft.border.all(1.5, border_color),
        border_radius=10,
        padding=14,
        margin=ft.margin.only(bottom=12),
        content=ft.Column(
            spacing=10,
            controls=[
                ft.Container(
                    bgcolor=header_color,
                    border_radius=6,
                    padding=ft.padding.symmetric(horizontal=12, vertical=8),
                    content=ft.Column(
                        spacing=2,
                        controls=[
                            ft.Text(title, size=16, weight=ft.FontWeight.BOLD, color=ft.colors.WHITE),
                            ft.Text(subtitle, size=12, italic=True, color=ft.colors.WHITE70),
                        ],
                    ),
                ),
                *controls,
            ],
        ),
    )


def main(page: ft.Page):
    page.title = "Student Case Study A4 PDF Generator"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = ft.colors.GREY_100
    page.padding = 14
    page.scroll = ft.ScrollMode.AUTO

    pending_payload = {}
    pdf_state = {"count": 0, "last_path": ""}

    # --- 1. BASIC IDENTIFICATION & AUTO AGE ---
    school_name = ft.TextField(label="School Name", value="SVN Digital High School", bgcolor=ft.colors.WHITE, col={"xs": 12, "md": 8})
    assessment_date = ft.TextField(label="Assessment Date", value=datetime.now().strftime("%d-%m-%Y"), bgcolor=ft.colors.WHITE, col={"xs": 12, "md": 4})

    first_name = ft.TextField(label="Student First Name *", hint_text="e.g., Aarav", bgcolor=ft.colors.WHITE, col={"xs": 12, "md": 4})
    last_name = ft.TextField(label="Student Last Name *", hint_text="e.g., Sharma", bgcolor=ft.colors.WHITE, col={"xs": 12, "md": 4})
    student_class = ft.TextField(label="Class & Section *", hint_text="e.g., Class 4 - A", bgcolor=ft.colors.WHITE, col={"xs": 12, "md": 4})

    roll_no = ft.TextField(label="Roll No", bgcolor=ft.colors.WHITE, col={"xs": 6, "md": 3})
    admission_no = ft.TextField(label="Admission No", bgcolor=ft.colors.WHITE, col={"xs": 6, "md": 3})
    age = ft.TextField(
        label="Age (Auto-Updated)",
        hint_text="Auto-calculates from DOB",
        read_only=True,
        bgcolor=ft.colors.BLUE_50,
        text_style=ft.TextStyle(weight=ft.FontWeight.BOLD, color=ft.colors.INDIGO_900),
        col={"xs": 5, "md": 2},
    )

    def on_dob_change(e):
        age.value = calculate_age_from_dob(dob.value)
        age.update()

    dob = ft.TextField(
        label="Date of Birth (DD-MM-YYYY) *",
        hint_text="e.g., 15-08-2016",
        on_change=on_dob_change,
        bgcolor=ft.colors.WHITE,
        col={"xs": 7, "md": 4},
    )

    gender = ft.Dropdown(label="Gender", value="Male", bgcolor=ft.colors.WHITE, options=[ft.dropdown.Option("Male"), ft.dropdown.Option("Female")], col={"xs": 4, "md": 4})
    mother_tongue = ft.TextField(label="Mother Tongue", value="Telugu", bgcolor=ft.colors.WHITE, col={"xs": 4, "md": 4})
    medium = ft.Dropdown(label="Medium", value="English", bgcolor=ft.colors.WHITE, options=[ft.dropdown.Option("English"), ft.dropdown.Option("Telugu")], col={"xs": 4, "md": 4})
    aadhaar_no = ft.TextField(
        label="Aadhaar Number (Optional)",
        hint_text="12-digit Aadhaar (Optional)",
        max_length=12,
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor=ft.colors.GREY_50,
        col={"xs": 12, "md": 4},
    )
    pen_no = ft.TextField(
        label="PEN Number (Optional)",
        hint_text="Permanent Education No.",
        max_length=15,
        bgcolor=ft.colors.GREY_50,
        col={"xs": 6, "md": 4},
    )
    apaar_id = ft.TextField(
        label="APAAR ID (Optional)",
        hint_text="12-digit APAAR ID",
        max_length=12,
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor=ft.colors.GREY_50,
        col={"xs": 6, "md": 4},
    )

    # Detailed Address Fields
    house_no = ft.TextField(label="House Number *", hint_text="e.g., H.No 4-12/A", bgcolor=ft.colors.WHITE, col={"xs": 12, "md": 4})
    street_lane = ft.TextField(label="Street / Lane / Colony *", hint_text="e.g., Vidya Nagar, Road No. 2", bgcolor=ft.colors.WHITE, col={"xs": 12, "md": 8})
    city = ft.TextField(label="City / Town / Village *", hint_text="e.g., Bhongir", bgcolor=ft.colors.WHITE, col={"xs": 12, "md": 4})
    district = ft.TextField(label="District *", hint_text="e.g., Yadadri Bhuvanagiri", bgcolor=ft.colors.WHITE, col={"xs": 12, "md": 4})
    state = ft.TextField(label="State *", value="Telangana", bgcolor=ft.colors.WHITE, col={"xs": 7, "md": 2})
    pin_code = ft.TextField(label="PIN Code *", hint_text="e.g., 508116", keyboard_type=ft.KeyboardType.NUMBER, bgcolor=ft.colors.WHITE, col={"xs": 5, "md": 2})

    house_type = ft.Dropdown(label="House Type", value="Independent House", bgcolor=ft.colors.WHITE, options=[
        ft.dropdown.Option("Independent House"), ft.dropdown.Option("Apartment / Flat"),
        ft.dropdown.Option("Tiled / Kutcha House"), ft.dropdown.Option("Portion / Shared")
    ], col={"xs": 12, "md": 5})
    floors = ft.TextField(label="Floors", value="1", keyboard_type=ft.KeyboardType.NUMBER, bgcolor=ft.colors.WHITE, col={"xs": 5, "md": 3})
    ownership = ft.Dropdown(label="Ownership", value="Own House", bgcolor=ft.colors.WHITE, options=[
        ft.dropdown.Option("Own House"), ft.dropdown.Option("Rented House"), ft.dropdown.Option("Lease / Quarters")
    ], col={"xs": 7, "md": 4})

    # --- 2. FAMILY BACKGROUND & HOME ENVIRONMENT (+91 INDIAN MOBILE VALIDATION) ---
    def make_indian_mobile_handler(mob_field):
        def on_mob_change(e):
            digits_only = re.sub(r"\D", "", mob_field.value or "")[:10]
            if mob_field.value != digits_only:
                mob_field.value = digits_only
            if digits_only and (len(digits_only) != 10 or digits_only[0] not in "6789"):
                mob_field.error_text = "Enter valid 10-digit Indian mobile"
            else:
                mob_field.error_text = None
            mob_field.update()
        return on_mob_change

    father_name = ft.TextField(label="Father's Name *", bgcolor=ft.colors.WHITE, col={"xs": 12, "md": 4})
    father_qual = ft.TextField(label="Qualification", bgcolor=ft.colors.WHITE, col={"xs": 6, "md": 2})
    father_occ = ft.TextField(label="Occupation", bgcolor=ft.colors.WHITE, col={"xs": 6, "md": 2})
    father_inc = ft.TextField(label="Income", bgcolor=ft.colors.WHITE, col={"xs": 6, "md": 1})
    father_mobile = ft.TextField(
        label="Father Mobile (India) *",
        prefix_text="+91 ",
        hint_text="10-digit mobile",
        max_length=10,
        keyboard_type=ft.KeyboardType.PHONE,
        bgcolor=ft.colors.WHITE,
        col={"xs": 6, "md": 3},
    )
    father_mobile.on_change = make_indian_mobile_handler(father_mobile)

    mother_name = ft.TextField(label="Mother's Name *", bgcolor=ft.colors.WHITE, col={"xs": 12, "md": 4})
    mother_qual = ft.TextField(label="Qualification", bgcolor=ft.colors.WHITE, col={"xs": 6, "md": 2})
    mother_occ = ft.TextField(label="Occupation", bgcolor=ft.colors.WHITE, col={"xs": 6, "md": 2})
    mother_inc = ft.TextField(label="Income", bgcolor=ft.colors.WHITE, col={"xs": 6, "md": 1})
    mother_mobile = ft.TextField(
        label="Mother Mobile (India) *",
        prefix_text="+91 ",
        hint_text="10-digit mobile",
        max_length=10,
        keyboard_type=ft.KeyboardType.PHONE,
        bgcolor=ft.colors.WHITE,
        col={"xs": 6, "md": 3},
    )
    mother_mobile.on_change = make_indian_mobile_handler(mother_mobile)

    guardian_name = ft.TextField(label="Guardian Name (Optional)", bgcolor=ft.colors.WHITE, col={"xs": 12, "md": 4})
    guardian_qual = ft.TextField(label="Qualification", bgcolor=ft.colors.WHITE, col={"xs": 6, "md": 2})
    guardian_occ = ft.TextField(label="Occupation", bgcolor=ft.colors.WHITE, col={"xs": 6, "md": 2})
    guardian_inc = ft.TextField(label="Income", bgcolor=ft.colors.WHITE, col={"xs": 6, "md": 1})
    guardian_mobile = ft.TextField(
        label="Guardian Mobile (Optional)",
        prefix_text="+91 ",
        hint_text="10 digits",
        max_length=10,
        keyboard_type=ft.KeyboardType.PHONE,
        bgcolor=ft.colors.WHITE,
        col={"xs": 6, "md": 3},
    )
    guardian_mobile.on_change = make_indian_mobile_handler(guardian_mobile)

    family_type = ft.Dropdown(label="Family Type", value="Nuclear Family", bgcolor=ft.colors.TEAL_50, options=[
        ft.dropdown.Option("Nuclear Family"), ft.dropdown.Option("Joint Family")
    ], col={"xs": 6, "md": 3})
    total_children = ft.TextField(label="Total Children", value="2", keyboard_type=ft.KeyboardType.NUMBER, bgcolor=ft.colors.TEAL_50, col={"xs": 6, "md": 2})
    birth_order = ft.Dropdown(label="Student Order", value="First", bgcolor=ft.colors.TEAL_50, options=[
        ft.dropdown.Option("First"), ft.dropdown.Option("Second"), ft.dropdown.Option("Third"), ft.dropdown.Option("Only Child")
    ], col={"xs": 6, "md": 2})
    study_env = ft.Dropdown(label="Home Study Env.", value="Supportive", bgcolor=ft.colors.CYAN_50, options=[
        ft.dropdown.Option("Supportive"), ft.dropdown.Option("Average"), ft.dropdown.Option("Lacks Attention / Noisy")
    ], col={"xs": 6, "md": 2})
    parent_attitude = ft.Dropdown(label="Parental Attitude", value="Encouraging", bgcolor=ft.colors.CYAN_50, options=[
        ft.dropdown.Option("Encouraging"), ft.dropdown.Option("Over-pampering"),
        ft.dropdown.Option("Strict"), ft.dropdown.Option("Neglectful / Busy")
    ], col={"xs": 12, "md": 3})

    # --- 3. PHYSICAL & HEALTH PROFILE ---
    height_cm = ft.TextField(label="Height (cm)", bgcolor=ft.colors.GREEN_50, text_style=ft.TextStyle(weight=ft.FontWeight.W_600, color=ft.colors.GREEN_900), col={"xs": 4, "md": 2})
    weight_kg = ft.TextField(label="Weight (kg)", bgcolor=ft.colors.GREEN_50, text_style=ft.TextStyle(weight=ft.FontWeight.W_600, color=ft.colors.GREEN_900), col={"xs": 4, "md": 2})
    blood_group = ft.TextField(label="Blood Group", hint_text="e.g., O+", bgcolor=ft.colors.RED_50, text_style=ft.TextStyle(weight=ft.FontWeight.BOLD, color=ft.colors.RED_900), col={"xs": 4, "md": 2})
    sight = ft.Dropdown(label="Vision (Sight)", value="Normal", bgcolor=ft.colors.WHITE, options=[
        ft.dropdown.Option("Normal"), ft.dropdown.Option("Wears Spectacles"), ft.dropdown.Option("Has Vision Difficulty")
    ], col={"xs": 6, "md": 3})
    hearing = ft.Dropdown(label="Hearing", value="Clear", bgcolor=ft.colors.WHITE, options=[
        ft.dropdown.Option("Clear"), ft.dropdown.Option("Mild Difficulty")
    ], col={"xs": 6, "md": 3})
    speech = ft.Dropdown(label="Speech", value="Clear", bgcolor=ft.colors.WHITE, options=[
        ft.dropdown.Option("Clear"), ft.dropdown.Option("Stammering"), ft.dropdown.Option("Hesitant / Soft")
    ], col={"xs": 12, "md": 4})
    chronic_health = ft.TextField(label="Chronic Health Issues (If any)", value="None", bgcolor=ft.colors.WHITE, col={"xs": 12, "md": 8})

    # --- 4. ACADEMIC & COGNITIVE PERFORMANCE (5 MANDATORY + 3 OPTIONAL SUBJECTS) ---
    attendance = ft.Dropdown(label="Attendance Pattern", value="Regular", bgcolor=ft.colors.INDIGO_50, options=[
        ft.dropdown.Option("Regular"), ft.dropdown.Option("Occasional Absence"), ft.dropdown.Option("Frequent Absenteeism")
    ], col={"xs": 6, "md": 3})
    grasping_power = ft.Dropdown(label="Grasping Power", value="Average", bgcolor=ft.colors.INDIGO_50, options=[
        ft.dropdown.Option("Fast"), ft.dropdown.Option("Average"), ft.dropdown.Option("Slow")
    ], col={"xs": 6, "md": 3})
    handwriting = ft.Dropdown(label="Handwriting", value="Neat & Legible", bgcolor=ft.colors.INDIGO_50, options=[
        ft.dropdown.Option("Neat & Legible"), ft.dropdown.Option("Needs Clarity")
    ], col={"xs": 6, "md": 3})
    homework = ft.Dropdown(label="Homework", value="Regular", bgcolor=ft.colors.INDIGO_50, options=[
        ft.dropdown.Option("Regular"), ft.dropdown.Option("Incomplete"), ft.dropdown.Option("Does Not Complete")
    ], col={"xs": 6, "md": 3})

    concentration = ft.Dropdown(label="Classroom Concentration", value="Good", bgcolor=ft.colors.AMBER_50, options=[
        ft.dropdown.Option("Good"), ft.dropdown.Option("Distracted / Daydreaming"), ft.dropdown.Option("Restless / Fidgety")
    ], col={"xs": 12, "md": 4})
    strong_subjects = ft.TextField(label="Strong Subjects (Strengths)", hint_text="e.g., Science, Mathematics", bgcolor=ft.colors.LIGHT_GREEN_50, col={"xs": 12, "md": 4})
    weak_subjects = ft.TextField(label="Weak Subjects (Challenges)", hint_text="e.g., English, Telugu", bgcolor=ft.colors.DEEP_ORANGE_50, col={"xs": 12, "md": 4})

    default_subjects = [
        ("Telugu", True),
        ("Hindi", True),
        ("English", True),
        ("Mathematics", True),
        ("EVS / Science", True),
        ("Social Studies", False),
        ("Biology / Additional Lang.", False),
        ("Robotics / Computer", False),
    ]
    subject_rows = []
    subject_controls = []

    for i, (subj_default, is_mandatory) in enumerate(default_subjects, start=1):
        req_tag = "*" if is_mandatory else "(Optional)"
        field_bg = ft.colors.WHITE if is_mandatory else ft.colors.GREY_50

        s_name = ft.TextField(label=f"Subject {i} {req_tag}", value=subj_default, bgcolor=field_bg, col={"xs": 12, "md": 3})
        s_grade_pct = ft.TextField(
            label="% & Grade (Auto)",
            hint_text="Auto",
            read_only=True,
            bgcolor=ft.colors.BLUE_50,
            text_style=ft.TextStyle(weight=ft.FontWeight.BOLD, color=ft.colors.INDIGO_900),
            col={"xs": 6, "md": 3},
        )
        s_marks = ft.TextField(
            label=f"Marks (Max 100) {req_tag}",
            hint_text="0 - 100",
            keyboard_type=ft.KeyboardType.NUMBER,
            bgcolor=field_bg,
            col={"xs": 6, "md": 2},
        )

        def make_marks_handler(marks_field, grade_field):
            def on_marks_change(e):
                is_ok, label_txt, _ = calculate_grade_and_percentage(marks_field.value)
                grade_field.value = label_txt
                if marks_field.value.strip() and not is_ok:
                    marks_field.error_text = "Must be 0–100"
                    grade_field.bgcolor = ft.colors.RED_50
                else:
                    marks_field.error_text = None
                    grade_field.bgcolor = ft.colors.BLUE_50
                marks_field.update()
                grade_field.update()
            return on_marks_change

        s_marks.on_change = make_marks_handler(s_marks, s_grade_pct)
        s_remark = ft.TextField(
            label=f"Teacher Observation {req_tag}",
            hint_text="e.g., Good conceptual clarity" if is_mandatory else "Leave blank if not applicable",
            bgcolor=field_bg,
            col={"xs": 12, "md": 4},
        )
        subject_controls.append((s_name, s_marks, s_grade_pct, s_remark, is_mandatory))
        if i == 6:
            subject_rows.append(
                ft.Container(
                    padding=ft.padding.only(top=6, bottom=2),
                    content=ft.Text(
                        "Optional Subjects (Subjects 6 to 8 — Fill only if applicable to this class):",
                        size=13,
                        weight=ft.FontWeight.BOLD,
                        color=ft.colors.INDIGO_800,
                    ),
                )
            )
        subject_rows.append(ft.ResponsiveRow([s_name, s_marks, s_grade_pct, s_remark], spacing=8, run_spacing=8))

    # --- 5. SOCIO-EMOTIONAL & BEHAVIORAL TRAITS ---
    peer_relations = ft.Dropdown(label="Peer Relationships", value="Mingles Easily", bgcolor=ft.colors.PURPLE_50, options=[
        ft.dropdown.Option("Mingles Easily"), ft.dropdown.Option("Stays Isolated"), ft.dropdown.Option("Quarrels Frequently")
    ], col={"xs": 6, "md": 3})
    leadership = ft.Dropdown(label="Participation & Leadership", value="Active Participant", bgcolor=ft.colors.PINK_50, options=[
        ft.dropdown.Option("Active Participant"), ft.dropdown.Option("Only When Prompted"), ft.dropdown.Option("Avoids Activities")
    ], col={"xs": 6, "md": 3})
    emotional_state = ft.Dropdown(label="Emotional Disposition", value="Confident", bgcolor=ft.colors.DEEP_PURPLE_50, options=[
        ft.dropdown.Option("Confident"), ft.dropdown.Option("Patient / Calm"),
        ft.dropdown.Option("Shy / Timid"), ft.dropdown.Option("Fearful / Anxious"), ft.dropdown.Option("Short-Tempered / Angry")
    ], col={"xs": 12, "md": 3})
    hobbies = ft.TextField(label="Hobbies & Talents", hint_text="Sports, Drawing, Robotics, Music...", bgcolor=ft.colors.WHITE, col={"xs": 12, "md": 3})

    # --- 6. PROBLEM STATEMENT & EVIDENCE ---
    data_methods = ft.TextField(
        label="Evidence / Data Collection Methods",
        value="Unit Test Marks, Classroom Observation, Parent & Student Interaction",
        bgcolor=ft.colors.WHITE,
    )
    problem_statement = ft.TextField(
        label="Problem Statement & Referral Reason *",
        hint_text="Example: During 40-minute class periods, the student struggles to read multi-syllable English words and hesitates to answer aloud.",
        bgcolor=ft.colors.WHITE,
        multiline=True, min_lines=2, max_lines=4,
    )

    # --- 7. ROOT CAUSE ANALYSIS ---
    root_cause_type = ft.Dropdown(
        label="Primary Root Cause Category",
        value="Skill-Based Gap (Foundational Concepts)",
        bgcolor=ft.colors.AMBER_50,
        options=[
            ft.dropdown.Option("Skill-Based Gap (Foundational Concepts)"),
            ft.dropdown.Option("Motivation / Confidence / Anxiety"),
            ft.dropdown.Option("Environmental / Home Support"),
            ft.dropdown.Option("Health / Sensory / Attendance"),
        ],
    )
    root_causes = ft.TextField(
        label="Detailed Root Cause Analysis *",
        hint_text="Example: Irregular attendance last term created a gap in basic phonics and multiplication tables, leading to low classroom confidence.",
        bgcolor=ft.colors.WHITE,
        multiline=True, min_lines=2, max_lines=4,
    )

    # --- 8. REMEDIAL MEASURES & INTERVENTIONS ---
    teacher_actions = ft.TextField(
        label="Classroom Teacher Actions / Instructional Modifications *",
        hint_text="Example: Seat student in the front row, provide visual step-by-step worksheets, and pair with a supportive peer buddy.",
        bgcolor=ft.colors.WHITE,
        multiline=True, min_lines=2, max_lines=3,
    )
    counseling_details = ft.TextField(
        label="Special Remedial Classes / Counseling Details",
        hint_text="Example: Conduct 20-minute daily post-school reading and foundational math practice sessions.",
        bgcolor=ft.colors.WHITE,
    )
    parent_actions = ft.TextField(
        label="Home-School Collaboration (Advice to Parents) *",
        hint_text="Example: Supervise 15 minutes of loud reading every evening at home and ensure regular school attendance.",
        bgcolor=ft.colors.WHITE,
        multiline=True, min_lines=2, max_lines=3,
    )

    # --- 9. MONITORING, FOLLOW-UP & OUTCOMES ---
    review_days = ft.TextField(
        label="Target Review Period (Days / Months) *",
        hint_text="Example: 45 Days (6 Weeks) — Next Review on 25-01-2027",
        bgcolor=ft.colors.WHITE,
        col={"xs": 12, "md": 5},
    )
    measurable_goal = ft.TextField(
        label="Measurable Goal *",
        hint_text="Example: Increase Mathematics score from 38% to 60% and complete 100% of daily homework.",
        bgcolor=ft.colors.WHITE,
        col={"xs": 12, "md": 7},
    )
    academic_outcome = ft.TextField(
        label="Observed Academic Progress (Fill after review)",
        hint_text="Example: Student improved reading fluency and scored 64% in the follow-up unit test.",
        bgcolor=ft.colors.WHITE,
        col={"xs": 12, "md": 6},
    )
    behavioral_outcome = ft.TextField(
        label="Observed Behavioral Progress (Fill after review)",
        hint_text="Example: Actively participates in group activities and raises hand to answer questions.",
        bgcolor=ft.colors.WHITE,
        col={"xs": 12, "md": 6},
    )

    status_text = ft.Text("", size=14, weight=ft.FontWeight.BOLD)

    # --- SAVE, EDIT, AND PREVIEW (WITH SUBMIT & AUTO PDF INSIDE PREVIEW) ---
    editable_fields = [
        school_name, assessment_date, first_name, last_name, student_class,
        roll_no, admission_no, aadhaar_no, pen_no, apaar_id, dob, gender, mother_tongue, medium,
        house_no, street_lane, city, district, state, pin_code,
        house_type, floors, ownership,
        father_name, father_qual, father_occ, father_inc, father_mobile,
        mother_name, mother_qual, mother_occ, mother_inc, mother_mobile,
        guardian_name, guardian_qual, guardian_occ, guardian_inc, guardian_mobile,
        family_type, total_children, birth_order, study_env, parent_attitude,
        height_cm, weight_kg, blood_group, sight, hearing, speech, chronic_health,
        attendance, grasping_power, handwriting, homework,
        concentration, strong_subjects, weak_subjects,
        peer_relations, leadership, emotional_state, hobbies,
        data_methods, problem_statement, root_cause_type, root_causes,
        teacher_actions, counseling_details, parent_actions,
        review_days, measurable_goal, academic_outcome, behavioral_outcome,
    ]
    for s_n, s_m, _, s_r, _ in subject_controls:
        editable_fields.extend([s_n, s_m, s_r])

    def set_form_locked(locked: bool):
        for ctrl in editable_fields:
            ctrl.disabled = locked
            ctrl.update()

    def validate_and_collect() -> bool:
        mandatory_fields = [
            first_name, last_name, student_class, dob,
            house_no, street_lane, city, district, state, pin_code,
            father_name, mother_name,
            problem_statement, root_causes, teacher_actions,
            parent_actions, review_days, measurable_goal,
        ]
        missing = []
        for field in mandatory_fields:
            if not (field.value or "").strip():
                field.error_text = "Required *"
                missing.append(field.label)
            else:
                field.error_text = None
            field.update()

        # Strict +91 10-digit Indian mobile validation for Father and Mother
        f_ok, f_mob_formatted = validate_indian_mobile(father_mobile.value)
        if not f_ok:
            father_mobile.error_text = "Enter 10-digit Indian mobile *"
            missing.append("Father Mobile")
        else:
            father_mobile.error_text = None
        father_mobile.update()

        m_ok, m_mob_formatted = validate_indian_mobile(mother_mobile.value)
        if not m_ok:
            mother_mobile.error_text = "Enter 10-digit Indian mobile *"
            missing.append("Mother Mobile")
        else:
            mother_mobile.error_text = None
        mother_mobile.update()

        g_mob_formatted = "-"
        if (guardian_mobile.value or "").strip():
            g_ok, g_mob_formatted = validate_indian_mobile(guardian_mobile.value)
            if not g_ok:
                guardian_mobile.error_text = "Must be 10-digit Indian mobile"
                missing.append("Guardian Mobile")
            else:
                guardian_mobile.error_text = None
            guardian_mobile.update()

        # Validate Subjects 1..5 (Mandatory) and Subjects 6..8 (Optional)
        subjects_data = []
        total_obtained = 0.0
        for idx, (s_n, s_m, s_gp, s_r, is_mandatory) in enumerate(subject_controls, start=1):
            name_val = (s_n.value or "").strip()
            marks_val = (s_m.value or "").strip()
            remark_val = (s_r.value or "").strip()

            if not is_mandatory and not marks_val:
                # Optional subject skipped by teacher
                s_n.error_text = None
                s_m.error_text = None
                s_r.error_text = None
                s_n.update()
                s_m.update()
                s_r.update()
                continue

            s_ok = True
            if not name_val:
                s_n.error_text = "Required *"
                s_ok = False
            else:
                s_n.error_text = None

            is_num_ok, grade_pct_str, num_val = calculate_grade_and_percentage(marks_val)
            if not marks_val or not is_num_ok:
                s_m.error_text = "0–100 *"
                s_ok = False
            else:
                s_m.error_text = None

            if is_mandatory and not remark_val:
                s_r.error_text = "Required *"
                s_ok = False
            else:
                s_r.error_text = None

            s_n.update()
            s_m.update()
            s_r.update()

            if not s_ok:
                missing.append(f"Subject {idx}")
            else:
                total_obtained += num_val
                subjects_data.append({
                    "name": name_val,
                    "marks": f"{int(num_val) if num_val.is_integer() else num_val}",
                    "grade_pct": grade_pct_str,
                    "remark": remark_val or "Satisfactory",
                })

        if missing:
            status_text.value = f"Please fill all mandatory (*) fields correctly ({len(missing)} remaining)."
            status_text.color = ft.colors.RED_700
            page.update()
            return False

        entered_count = len(subjects_data)
        avg_pct = total_obtained / float(entered_count)
        _, overall_gp, _ = calculate_grade_and_percentage(f"{avg_pct:.1f}")
        max_total = entered_count * 100
        total_display = f"{int(total_obtained) if total_obtained.is_integer() else f'{total_obtained:.1f}'}/{max_total}"
        computed_age = age.value.strip() or calculate_age_from_dob(dob.value) or "-"
        
        raw_aadhaar = re.sub(r"\D", "", (aadhaar_no.value or "").strip())
        if raw_aadhaar and len(raw_aadhaar) != 12:
           aadhaar_no.error_text = "Must be 12 digits if entered"
           aadhaar_no.update()
           missing.append("Aadhaar Number")
        else:
            aadhaar_no.error_text = None
            aadhaar_no.update()
        formatted_aadhaar = f"{raw_aadhaar[:4]} {raw_aadhaar[4:8]} {raw_aadhaar[8:]}" if raw_aadhaar else "-"

        raw_apaar = re.sub(r"\D", "", (apaar_id.value or "").strip())
        if raw_apaar and len(raw_apaar) != 12:
           apaar_id.error_text = "Must be 12 digits if entered"
           apaar_id.update()
           missing.append("APAAR ID")
        else:
            apaar_id.error_text = None
            apaar_id.update()
        pending_payload.clear()
        pending_payload.update({
            "school_name": school_name.value.strip() or "SCHOOL CASE STUDY REPORT",
            "assessment_date": assessment_date.value.strip() or datetime.now().strftime("%d-%m-%Y"),
            "first_name": first_name.value.strip(),
            "last_name": last_name.value.strip(),
            "student_class": student_class.value.strip(),
            "roll_no": roll_no.value.strip() or "-",
            "admission_no": admission_no.value.strip() or "-",
            "dob": dob.value.strip(),
            "age": computed_age,
            "gender": gender.value,
            "mother_tongue": mother_tongue.value.strip() or "Telugu",
            "medium": medium.value,
            "aadhaar_no": formatted_aadhaar,
            "pen_no": (pen_no.value or "").strip() or "-",
            "apaar_id": raw_apaar or "-",
            "house_no": house_no.value.strip(),
            "street_lane": street_lane.value.strip(),
            "city": city.value.strip(),
            "district": district.value.strip(),
            "state": state.value.strip(),
            "pin_code": pin_code.value.strip(),
            "house_type": house_type.value,
            "floors": floors.value.strip() or "1",
            "ownership": ownership.value,
            "father_name": father_name.value.strip(),
            "father_qual": father_qual.value.strip(),
            "father_occ": father_occ.value.strip(),
            "father_inc": father_inc.value.strip(),
            "father_mobile": f_mob_formatted,
            "mother_name": mother_name.value.strip(),
            "mother_qual": mother_qual.value.strip(),
            "mother_occ": mother_occ.value.strip(),
            "mother_inc": mother_inc.value.strip(),
            "mother_mobile": m_mob_formatted,
            "guardian_name": guardian_name.value.strip(),
            "guardian_qual": guardian_qual.value.strip(),
            "guardian_occ": guardian_occ.value.strip(),
            "guardian_inc": guardian_inc.value.strip(),
            "guardian_mobile": g_mob_formatted,
            "family_type": family_type.value,
            "total_children": total_children.value.strip() or "-",
            "birth_order": birth_order.value,
            "study_env": study_env.value,
            "parent_attitude": parent_attitude.value,
            "height_cm": height_cm.value.strip() or "-",
            "weight_kg": weight_kg.value.strip() or "-",
            "blood_group": blood_group.value.strip() or "-",
            "sight": sight.value,
            "hearing": hearing.value,
            "speech": speech.value,
            "chronic_health": chronic_health.value.strip() or "None",
            "attendance": attendance.value,
            "grasping_power": grasping_power.value,
            "handwriting": handwriting.value,
            "homework": homework.value,
            "concentration": concentration.value,
            "strong_subjects": strong_subjects.value.strip() or "Not Specified",
            "weak_subjects": weak_subjects.value.strip() or "Not Specified",
            "subjects": subjects_data,
            "total_marks_display": total_display,
            "overall_grade_pct": overall_gp,
            "peer_relations": peer_relations.value,
            "leadership": leadership.value,
            "emotional_state": emotional_state.value,
            "hobbies": hobbies.value.strip() or "Not Specified",
            "data_methods": data_methods.value.strip(),
            "problem_statement": problem_statement.value.strip(),
            "root_cause_type": root_cause_type.value,
            "root_causes": root_causes.value.strip(),
            "teacher_actions": teacher_actions.value.strip(),
            "counseling_details": counseling_details.value.strip() or "As required",
            "parent_actions": parent_actions.value.strip(),
            "review_days": review_days.value.strip(),
            "measurable_goal": measurable_goal.value.strip(),
            "academic_outcome": academic_outcome.value.strip() or "Pending follow-up review",
            "behavioral_outcome": behavioral_outcome.value.strip() or "Pending follow-up review",
        })
        return True

    def on_save_click(e):
        if not validate_and_collect():
            return
        set_form_locked(True)
        pdf_state["count"] = 0
        pdf_state["last_path"] = ""
        edit_btn.disabled = False
        preview_btn.disabled = False
        status_text.value = "Saved & Locked! Click 'Preview' to verify and generate your A4 PDF."
        status_text.color = ft.colors.BLUE_800
        page.update()

    def on_edit_click(e):
        set_form_locked(False)
        status_text.value = "Edit mode unlocked. Update details and click 'Save' again."
        status_text.color = ft.colors.AMBER_900
        page.update()

    def on_preview_click(e):
        if not pending_payload and not validate_and_collect():
            return
        d = pending_payload
        subj_lines = "\n".join(
            f"  {i}. {s['name']}: {s['marks']}/100 ({s['grade_pct']}) — {s['remark']}"
            for i, s in enumerate(d["subjects"], start=1)
        )
        preview_body = (
            f"School: {d['school_name']} | Date: {d['assessment_date']}\n"
            f"Student: {d['first_name']} {d['last_name']} ({d['student_class']}) | DOB: {d['dob']} (Age: {d['age']})\n"
            f"Address: {d['house_no']}, {d['street_lane']}, {d['city']}, {d['district']}, {d['state']} - {d['pin_code']}\n\n"
            f"Father: {d['father_name']} ({d['father_mobile']}) | Mother: {d['mother_name']} ({d['mother_mobile']})\n"
            f"Health: {d['height_cm']} cm, {d['weight_kg']} kg, Blood: {d['blood_group']} | Vision: {d['sight']}\n\n"
            f"Subject Marks ({len(d['subjects'])} Subjects | Total: {d['total_marks_display']} | {d['overall_grade_pct']}):\n{subj_lines}\n\n"
            f"Problem Statement: {d['problem_statement']}\n"
            f"Root Cause ({d['root_cause_type']}): {d['root_causes']}\n"
            f"Remedial Plan: {d['teacher_actions']} | Parents: {d['parent_actions']}\n"
            f"Review Period: {d['review_days']} | Goal: {d['measurable_goal']}"
        )

        preview_status = ft.Text(
            value=(f"Previously generated PDF:\n{pdf_state['last_path']}" if pdf_state["count"] > 0 else ""),
            size=12,
            weight=ft.FontWeight.BOLD,
            color=ft.colors.GREEN_800,
        )

        def create_pdf_now():
            safe_name = "".join(c if c.isalnum() else "_" for c in f"{d['first_name']}_{d['last_name']}")
            copy_suffix = f"_Copy{pdf_state['count'] + 1}" if pdf_state["count"] > 0 else ""
            filename = f"CaseStudy_{safe_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{copy_suffix}.pdf"
            out_path = get_pdf_output_path(filename)
            generate_a4_case_study_pdf(d, out_path)
            pdf_state["count"] += 1
            pdf_state["last_path"] = out_path

            if hasattr(os, "startfile"):
                try:
                    os.startfile(out_path)
                except Exception:
                    pass

            msg = f"A4 PDF #{pdf_state['count']} generated automatically:\n{out_path}"
            preview_status.value = msg
            status_text.value = msg
            status_text.color = ft.colors.GREEN_800
            page.snack_bar = ft.SnackBar(ft.Text(f"PDF #{pdf_state['count']} saved!"), bgcolor=ft.colors.GREEN_800)
            page.snack_bar.open = True
            page.update()

        def handle_submit_generate(ev):
            if pdf_state["count"] == 0:
                create_pdf_now()
            else:
                def close_confirm(ce):
                    confirm_dialog.open = False
                    page.update()

                def confirm_yes(ce):
                    confirm_dialog.open = False
                    create_pdf_now()

                confirm_dialog = ft.AlertDialog(
                    title=ft.Text("Generate One More PDF?", weight=ft.FontWeight.BOLD, color=ft.colors.INDIGO_900),
                    content=ft.Text(
                        f"You have already generated {pdf_state['count']} PDF file(s) for {d['first_name']} {d['last_name']}.\n"
                        "Do you want to generate one more PDF?"
                    ),
                    actions=[
                        ft.TextButton("No", on_click=close_confirm),
                        ft.ElevatedButton(
                            "Yes, Generate One More PDF",
                            on_click=confirm_yes,
                            style=ft.ButtonStyle(bgcolor=ft.colors.GREEN_700, color=ft.colors.WHITE),
                        ),
                    ],
                )
                page.overlay.append(confirm_dialog)
                confirm_dialog.open = True
                page.update()

        def close_preview(ev):
            preview_dialog.open = False
            page.update()

        preview_dialog = ft.AlertDialog(
            title=ft.Text("Case Study Preview", weight=ft.FontWeight.BOLD, color=ft.colors.INDIGO_900),
            content=ft.Container(
                width=660,
                height=430,
                content=ft.Column(
                    spacing=10,
                    controls=[
                        ft.Column([ft.Text(preview_body, size=13)], scroll=ft.ScrollMode.AUTO, expand=True),
                        preview_status,
                    ],
                ),
            ),
            actions=[
                ft.TextButton("Close Preview", on_click=close_preview),
                ft.ElevatedButton(
                    "Submit & Generate PDF",
                    icon=ft.icons.PICTURE_AS_PDF,
                    on_click=handle_submit_generate,
                    style=ft.ButtonStyle(bgcolor=ft.colors.GREEN_700, color=ft.colors.WHITE),
                ),
            ],
        )
        page.overlay.append(preview_dialog)
        preview_dialog.open = True
        page.update()

    save_btn = ft.ElevatedButton(
        "Save",
        icon=ft.icons.SAVE,
        on_click=on_save_click,
        style=ft.ButtonStyle(bgcolor=ft.colors.BLUE_700, color=ft.colors.WHITE, padding=ft.padding.symmetric(horizontal=24, vertical=16)),
    )
    edit_btn = ft.ElevatedButton(
        "Edit",
        icon=ft.icons.EDIT,
        on_click=on_edit_click,
        disabled=True,
        style=ft.ButtonStyle(bgcolor=ft.colors.AMBER_500, color=ft.colors.BLACK, padding=ft.padding.symmetric(horizontal=24, vertical=16)),
    )
    preview_btn = ft.ElevatedButton(
        "Preview",
        icon=ft.icons.VISIBILITY,
        on_click=on_preview_click,
        disabled=True,
        style=ft.ButtonStyle(bgcolor=ft.colors.ORANGE_700, color=ft.colors.WHITE, padding=ft.padding.symmetric(horizontal=24, vertical=16)),
    )

    action_buttons_row = ft.ResponsiveRow(
        spacing=12,
        run_spacing=10,
        controls=[
            ft.Container(save_btn, col={"xs": 4, "md": 4}),
            ft.Container(edit_btn, col={"xs": 4, "md": 4}),
            ft.Container(preview_btn, col={"xs": 4, "md": 4}),
        ],
    )

    page.add(
        ft.Container(
            bgcolor=ft.colors.INDIGO_900,
            border_radius=10,
            padding=16,
            margin=ft.margin.only(bottom=12),
            content=ft.Column(
                spacing=4,
                controls=[
                    ft.Text("Student Case Study A4 PDF Generator", size=22, weight=ft.FontWeight.BOLD, color=ft.colors.WHITE),
                    ft.Text("Creates a read-only, non-editable A4 PDF report (5 mandatory subjects + 3 optional subjects).", size=13, color=ft.colors.BLUE_100),
                ],
            ),
        ),
        section_card(
            "1. Student Identification & Detailed Residential Address",
            "Enter First & Last Name, DOB (auto-calculates age), and complete street-level address.",
            ft.colors.BLUE_900, "#F3F7FD", ft.colors.BLUE_300,
            [
                ft.ResponsiveRow([school_name, assessment_date], spacing=8, run_spacing=8),
                ft.ResponsiveRow([first_name, last_name, student_class], spacing=8, run_spacing=8),
                ft.ResponsiveRow([roll_no, admission_no, dob, age], spacing=8, run_spacing=8),
                ft.ResponsiveRow([gender, mother_tongue, medium], spacing=8, run_spacing=8),
                ft.ResponsiveRow([aadhaar_no, pen_no, apaar_id], spacing=8, run_spacing=8),
                ft.ResponsiveRow([house_no, street_lane], spacing=8, run_spacing=8),
                ft.ResponsiveRow([city, district, state, pin_code], spacing=8, run_spacing=8),
                ft.ResponsiveRow([house_type, floors, ownership], spacing=8, run_spacing=8),
            ],
        ),
        section_card(
            "2. Family Background & Home Environment",
            "Enter 10-digit Indian mobile numbers (+91) for Father & Mother, family structure, and home environment.",
            ft.colors.TEAL_800, "#F0FAFA", ft.colors.TEAL_300,
            [
                ft.ResponsiveRow([father_name, father_qual, father_occ, father_inc, father_mobile], spacing=8, run_spacing=8),
                ft.ResponsiveRow([mother_name, mother_qual, mother_occ, mother_inc, mother_mobile], spacing=8, run_spacing=8),
                ft.ResponsiveRow([guardian_name, guardian_qual, guardian_occ, guardian_inc, guardian_mobile], spacing=8, run_spacing=8),
                ft.ResponsiveRow([family_type, total_children, birth_order, study_env, parent_attitude], spacing=8, run_spacing=8),
            ],
        ),
        section_card(
            "3. Physical & Health Profile",
            "Growth metrics, blood group, and sensory/health screening.",
            ft.colors.GREEN_800, "#F1F9F3", ft.colors.GREEN_300,
            [
                ft.ResponsiveRow([height_cm, weight_kg, blood_group, sight, hearing], spacing=8, run_spacing=8),
                ft.ResponsiveRow([speech, chronic_health], spacing=8, run_spacing=8),
            ],
        ),
        section_card(
            "4. Academic & Cognitive Performance (Subjects 1–5 Mandatory, 6–8 Optional)",
            "Enter marks up to 100; percentage and grade calculate automatically.",
            ft.colors.INDIGO_800, "#F3F4FC", ft.colors.INDIGO_300,
            [
                ft.ResponsiveRow([attendance, grasping_power, handwriting, homework], spacing=8, run_spacing=8),
                ft.ResponsiveRow([concentration, strong_subjects, weak_subjects], spacing=8, run_spacing=8),
                *subject_rows,
            ],
        ),
        section_card(
            "5. Socio-Emotional & Behavioral Traits",
            "Peer bonding, classroom participation, emotional traits, and student talents.",
            ft.colors.PURPLE_800, "#F9F2FC", ft.colors.PURPLE_300,
            [
                ft.ResponsiveRow([peer_relations, leadership, emotional_state, hobbies], spacing=8, run_spacing=8),
            ],
        ),
        section_card(
            "6. Problem Statement & Evidence Collected",
            "Click inside any box below to replace the sample guide sentence with your observation.",
            ft.colors.RED_900, "#FDF2F4", ft.colors.RED_300,
            [data_methods, problem_statement],
        ),
        section_card(
            "7. Root Cause Analysis",
            "Identify the underlying skill, confidence, or home environment reason.",
            ft.colors.ORANGE_900, "#FEF7EE", ft.colors.ORANGE_300,
            [root_cause_type, root_causes],
        ),
        section_card(
            "8. Remedial Measures & Interventions",
            "Action steps for the classroom teacher, remedial coaching, and parents.",
            "#0F6B5B", "#EFF9F7", ft.colors.TEAL_400,
            [teacher_actions, counseling_details, parent_actions],
        ),
        section_card(
            "9. Monitoring, Follow-Up & Outcomes",
            "Set the review period (in days/months) and measurable improvement targets.",
            ft.colors.BLUE_GREY_800, "#F2F5F8", ft.colors.BLUE_GREY_300,
            [
                ft.ResponsiveRow([review_days, measurable_goal], spacing=8, run_spacing=8),
                ft.ResponsiveRow([academic_outcome, behavioral_outcome], spacing=8, run_spacing=8),
            ],
        ),
        ft.Container(height=6),
        action_buttons_row,
        status_text,
        ft.Container(height=20),
    )


if __name__ == "__main__":
    ft.app(target=main)