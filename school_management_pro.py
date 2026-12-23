from common_app import ConnectedApp
from datetime import date, datetime

class App(ConnectedApp):
    APP_TITLE = "School Management ERP Pro"
    DB_NAME = "school_erp_pro.db"
    SUBTITLE = "Classes • Students • Teachers • Fees • Attendance • Exams • Results"
    SCHEMA = """
    CREATE TABLE IF NOT EXISTS classes(id INTEGER PRIMARY KEY, class_name TEXT NOT NULL UNIQUE);
    CREATE TABLE IF NOT EXISTS sections(id INTEGER PRIMARY KEY, class_id INTEGER NOT NULL, section_name TEXT NOT NULL,
        FOREIGN KEY(class_id) REFERENCES classes(id));
    CREATE TABLE IF NOT EXISTS teachers(id INTEGER PRIMARY KEY, employee_code TEXT UNIQUE, full_name TEXT NOT NULL, phone TEXT, subject TEXT, salary REAL DEFAULT 0);
    CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY, admission_no TEXT NOT NULL UNIQUE, full_name TEXT NOT NULL,
        class_id INTEGER NOT NULL, section_id INTEGER, guardian_name TEXT, guardian_phone TEXT, admission_date TEXT,
        FOREIGN KEY(class_id) REFERENCES classes(id), FOREIGN KEY(section_id) REFERENCES sections(id));
    CREATE TABLE IF NOT EXISTS fee_structure(id INTEGER PRIMARY KEY, class_id INTEGER NOT NULL, fee_head TEXT NOT NULL,
        amount REAL DEFAULT 0, frequency TEXT, FOREIGN KEY(class_id) REFERENCES classes(id));
    CREATE TABLE IF NOT EXISTS fee_collection(id INTEGER PRIMARY KEY, receipt_no TEXT NOT NULL UNIQUE, student_id INTEGER NOT NULL,
        fee_head TEXT, payment_date TEXT, amount REAL DEFAULT 0, mode TEXT, remarks TEXT,
        FOREIGN KEY(student_id) REFERENCES students(id));
    CREATE TABLE IF NOT EXISTS student_attendance(id INTEGER PRIMARY KEY, student_id INTEGER NOT NULL, attendance_date TEXT,
        status TEXT, remarks TEXT, FOREIGN KEY(student_id) REFERENCES students(id));
    CREATE TABLE IF NOT EXISTS exams(id INTEGER PRIMARY KEY, exam_name TEXT NOT NULL, class_id INTEGER NOT NULL,
        exam_date TEXT, max_marks REAL DEFAULT 100, FOREIGN KEY(class_id) REFERENCES classes(id));
    CREATE TABLE IF NOT EXISTS results(id INTEGER PRIMARY KEY, exam_id INTEGER NOT NULL, student_id INTEGER NOT NULL,
        subject TEXT, marks_obtained REAL DEFAULT 0, max_marks REAL DEFAULT 100, grade TEXT,
        FOREIGN KEY(exam_id) REFERENCES exams(id), FOREIGN KEY(student_id) REFERENCES students(id));
    """
    COMBOS = {
        "classes":{"sql":"SELECT id,class_name FROM classes ORDER BY class_name","format":lambda r:r["class_name"]},
        "sections":{"sql":"SELECT s.id,s.section_name,c.class_name FROM sections s JOIN classes c ON c.id=s.class_id ORDER BY c.class_name,s.section_name","format":lambda r:f'{r["class_name"]} - {r["section_name"]}'},
        "students":{"sql":"SELECT id,admission_no,full_name FROM students ORDER BY full_name","format":lambda r:f'{r["admission_no"]} - {r["full_name"]}'},
        "teachers":{"sql":"SELECT id,full_name,subject FROM teachers ORDER BY full_name","format":lambda r:f'{r["full_name"]} ({r["subject"] or "Teacher"})'},
        "exams":{"sql":"SELECT id,exam_name FROM exams ORDER BY id DESC","format":lambda r:r["exam_name"]}
    }
    SECTIONS = {
        "classes":{"label":"Class Master","table":"classes","columns":["class_name"],
            "fields":[("class_name","Class Name","text","")],"required":["class_name"]},
        "sections":{"label":"Section Master","table":"sections","columns":["class_id","section_name"],
            "fields":[("class_id","Class","combo:classes",""),("section_name","Section Name","text","")],"required":["class_id","section_name"]},
        "teachers":{"label":"Teacher Master","table":"teachers","columns":["employee_code","full_name","phone","subject","salary"],
            "fields":[("employee_code","Teacher Code","text",""),("full_name","Teacher Name","text",""),
            ("phone","Phone","text",""),("subject","Subject","text",""),("salary","Monthly Salary (₹)","number","0")],"required":["full_name"]},
        "students":{"label":"Student Admission","table":"students","columns":["admission_no","full_name","class_id","section_id","guardian_name","guardian_phone","admission_date"],
            "fields":[("admission_no","Admission Number","text",""),("full_name","Student Name","text",""),
            ("class_id","Class","combo:classes",""),("section_id","Section","combo:sections",""),
            ("guardian_name","Parent / Guardian Name","text",""),("guardian_phone","Guardian Phone","text",""),
            ("admission_date","Admission Date (YYYY-MM-DD)","text",date.today().isoformat())],"required":["admission_no","full_name","class_id"]},
        "fee_structure":{"label":"Fee Structure","table":"fee_structure","columns":["class_id","fee_head","amount","frequency"],
            "fields":[("class_id","Class","combo:classes",""),("fee_head","Fee Head","choice:Tuition|Admission|Transport|Exam|Activity|Other","Tuition"),
            ("amount","Amount (₹)","number","0"),("frequency","Frequency","choice:Monthly|Quarterly|Half Yearly|Annual|One Time","Monthly")],"required":["class_id","fee_head"]},
        "fee_collection":{"label":"Fee Collection","table":"fee_collection","columns":["receipt_no","student_id","fee_head","payment_date","amount","mode","remarks"],
            "fields":[("receipt_no","Receipt Number","text",""),("student_id","Student","combo:students",""),
            ("fee_head","Fee Head","choice:Tuition|Admission|Transport|Exam|Activity|Other","Tuition"),
            ("payment_date","Payment Date (YYYY-MM-DD)","text",date.today().isoformat()),
            ("amount","Amount (₹)","number","0"),("mode","Payment Mode","choice:Cash|UPI|Card|Bank Transfer|Cheque","Cash"),
            ("remarks","Remarks","text","")],"required":["receipt_no","student_id","amount"]},
        "student_attendance":{"label":"Student Attendance","table":"student_attendance","columns":["student_id","attendance_date","status","remarks"],
            "fields":[("student_id","Student","combo:students",""),("attendance_date","Date (YYYY-MM-DD)","text",date.today().isoformat()),
            ("status","Status","choice:Present|Absent|Late|Leave","Present"),("remarks","Remarks","text","")],"required":["student_id","attendance_date"]},
        "exams":{"label":"Exam Setup","table":"exams","columns":["exam_name","class_id","exam_date","max_marks"],
            "fields":[("exam_name","Exam Name","text",""),("class_id","Class","combo:classes",""),
            ("exam_date","Exam Date (YYYY-MM-DD)","text",date.today().isoformat()),("max_marks","Maximum Marks","number","100")],"required":["exam_name","class_id"]},
        "results":{"label":"Exam Results","table":"results","columns":["exam_id","student_id","subject","marks_obtained","max_marks","grade"],
            "fields":[("exam_id","Exam","combo:exams",""),("student_id","Student","combo:students",""),
            ("subject","Subject","text",""),("marks_obtained","Marks Obtained","number","0"),
            ("max_marks","Maximum Marks","number","100"),("grade","Grade","text","")],"required":["exam_id","student_id","subject"]}
    }
    DISPLAY_SQL = {
        "sections":"""SELECT s.id,c.class_name class_id,s.section_name FROM sections s JOIN classes c ON c.id=s.class_id ORDER BY s.id DESC""",
        "students":"""SELECT st.id,st.admission_no,st.full_name,COALESCE(c.class_name,'') class_id,
            COALESCE(sc.section_name,'') section_id,st.guardian_name,st.guardian_phone,st.admission_date
            FROM students st LEFT JOIN classes c ON c.id=st.class_id LEFT JOIN sections sc ON sc.id=st.section_id ORDER BY st.id DESC""",
        "fee_structure":"""SELECT f.id,COALESCE(c.class_name,'') class_id,f.fee_head,f.amount,f.frequency
            FROM fee_structure f LEFT JOIN classes c ON c.id=f.class_id ORDER BY f.id DESC""",
        "fee_collection":"""SELECT f.id,f.receipt_no,COALESCE(s.admission_no||' - '||s.full_name,'') student_id,
            f.fee_head,f.payment_date,f.amount,f.mode,f.remarks FROM fee_collection f
            LEFT JOIN students s ON s.id=f.student_id ORDER BY f.id DESC""",
        "student_attendance":"""SELECT a.id,COALESCE(s.admission_no||' - '||s.full_name,'') student_id,a.attendance_date,a.status,a.remarks
            FROM student_attendance a LEFT JOIN students s ON s.id=a.student_id ORDER BY a.id DESC""",
        "exams":"""SELECT e.id,e.exam_name,COALESCE(c.class_name,'') class_id,e.exam_date,e.max_marks
            FROM exams e LEFT JOIN classes c ON c.id=e.class_id ORDER BY e.id DESC""",
        "results":"""SELECT r.id,COALESCE(e.exam_name,'') exam_id,COALESCE(s.admission_no||' - '||s.full_name,'') student_id,
            r.subject,r.marks_obtained,r.max_marks,r.grade FROM results r
            LEFT JOIN exams e ON e.id=r.exam_id LEFT JOIN students s ON s.id=r.student_id ORDER BY r.id DESC"""
    }
    METRICS = [
        ("Students","students","SELECT COUNT(*) FROM students"),
        ("Teachers","teachers","SELECT COUNT(*) FROM teachers"),
        ("Fees Collected","fees","SELECT COALESCE(SUM(amount),0) FROM fee_collection"),
        ("Exam Results","results","SELECT COUNT(*) FROM results")
    ]
    def prepare_record(self,key,data,record_id):
        if key=="students":
            old=self.db.execute("SELECT id FROM students WHERE admission_no=?",(data["admission_no"],)).fetchone()
            if old and old["id"]!=record_id: raise ValueError("Admission number already exists.")
            if data.get("section_id"):
                section=self.db.execute("SELECT class_id FROM sections WHERE id=?",(data["section_id"],)).fetchone()
                if not section or section["class_id"]!=data["class_id"]:
                    raise ValueError("Selected section does not belong to the selected class.")
            try: datetime.strptime(data["admission_date"],"%Y-%m-%d")
            except ValueError: raise ValueError("Admission date must be YYYY-MM-DD.")
        if key=="sections":
            old=self.db.execute("SELECT id FROM sections WHERE class_id=? AND section_name=?",(data["class_id"],data["section_name"])).fetchone()
            if old and old["id"]!=record_id: raise ValueError("This section already exists in the selected class.")
        if key=="results":
            if data["marks_obtained"]>data["max_marks"]: raise ValueError("Marks obtained cannot exceed maximum marks.")
            old=self.db.execute("SELECT id FROM results WHERE exam_id=? AND student_id=? AND subject=?",(data["exam_id"],data["student_id"],data["subject"])).fetchone()
            if old and old["id"]!=record_id: raise ValueError("Result already entered for this student, exam and subject.")
        if key=="fee_collection":
            try: datetime.strptime(data["payment_date"],"%Y-%m-%d")
            except ValueError: raise ValueError("Payment date must be YYYY-MM-DD.")
    def bind_form_events(self,key,widgets,maps):
        if key=="students":
            def filter_sections(_event=None):
                class_id=maps["class_id"].get(widgets["class_id"].get())
                allopts=self.combo_items("sections")
                rows=self.db.execute("SELECT s.id,s.section_name,c.class_name FROM sections s JOIN classes c ON c.id=s.class_id WHERE c.id=? ORDER BY s.section_name",(class_id,)).fetchall() if class_id else []
                opts=[(f'{r["class_name"]} - {r["section_name"]}',r["id"]) for r in rows]
                widgets["section_id"]["values"]=[x[0] for x in opts]
                maps["section_id"].clear(); maps["section_id"].update({a:b for a,b in opts})
                widgets["section_id"].set("")
            widgets["class_id"].bind("<<ComboboxSelected>>",filter_sections)
    def save_record(self,key,data,record):
        if key=="fee_collection":
            old = self.db.execute("SELECT id FROM fee_collection WHERE receipt_no=?",(data["receipt_no"],)).fetchone()
            if old and (not record or old["id"]!=record["id"]): raise ValueError("Receipt number already exists.")
        super().save_record(key,data,record)

if __name__=="__main__":
    App().mainloop()
