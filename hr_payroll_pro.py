from common_app import ConnectedApp
from datetime import date, datetime

class App(ConnectedApp):
    APP_TITLE = "HR & Payroll Management Pro"
    DB_NAME = "hr_payroll_pro.db"
    SUBTITLE = "Department • Employee • Attendance • Leave • Payroll"
    SCHEMA = """
    CREATE TABLE IF NOT EXISTS departments(id INTEGER PRIMARY KEY, department_name TEXT NOT NULL UNIQUE);
    CREATE TABLE IF NOT EXISTS designations(id INTEGER PRIMARY KEY, designation_name TEXT NOT NULL UNIQUE);
    CREATE TABLE IF NOT EXISTS employees(id INTEGER PRIMARY KEY, employee_code TEXT NOT NULL UNIQUE, full_name TEXT NOT NULL,
        department_id INTEGER, designation_id INTEGER, phone TEXT, joining_date TEXT, monthly_salary REAL DEFAULT 0,
        FOREIGN KEY(department_id) REFERENCES departments(id), FOREIGN KEY(designation_id) REFERENCES designations(id));
    CREATE TABLE IF NOT EXISTS attendance(id INTEGER PRIMARY KEY, employee_id INTEGER NOT NULL, work_date TEXT NOT NULL,
        status TEXT, in_time TEXT, out_time TEXT, hours REAL DEFAULT 0, FOREIGN KEY(employee_id) REFERENCES employees(id));
    CREATE TABLE IF NOT EXISTS leaves(id INTEGER PRIMARY KEY, employee_id INTEGER NOT NULL, leave_type TEXT,
        from_date TEXT, to_date TEXT, days REAL DEFAULT 1, status TEXT DEFAULT 'Pending', reason TEXT,
        FOREIGN KEY(employee_id) REFERENCES employees(id));
    CREATE TABLE IF NOT EXISTS payroll(id INTEGER PRIMARY KEY, employee_id INTEGER NOT NULL, month TEXT NOT NULL,
        basic_salary REAL DEFAULT 0, allowance REAL DEFAULT 0, deduction REAL DEFAULT 0,
        net_salary REAL DEFAULT 0, paid_status TEXT DEFAULT 'Pending', FOREIGN KEY(employee_id) REFERENCES employees(id));
    """
    COMBOS = {
        "departments": {"sql":"SELECT id,department_name FROM departments ORDER BY department_name",
                        "format":lambda r:r["department_name"]},
        "designations": {"sql":"SELECT id,designation_name FROM designations ORDER BY designation_name",
                         "format":lambda r:r["designation_name"]},
        "employees": {"sql":"SELECT id,employee_code,full_name FROM employees ORDER BY full_name",
                      "format":lambda r:f'{r["employee_code"]} - {r["full_name"]}'}
    }
    SECTIONS = {
        "departments":{"label":"Departments","table":"departments","columns":["department_name"],
            "fields":[("department_name","Department Name","text","")],"required":["department_name"]},
        "designations":{"label":"Designations","table":"designations","columns":["designation_name"],
            "fields":[("designation_name","Designation Name","text","")],"required":["designation_name"]},
        "employees":{"label":"Employee Master","table":"employees","columns":["employee_code","full_name","department_id","designation_id","phone","joining_date","monthly_salary"],
            "fields":[("employee_code","Employee Code","text",""),("full_name","Employee Name","text",""),
            ("department_id","Department","combo:departments",""),("designation_id","Designation","combo:designations",""),
            ("phone","Phone","text",""),("joining_date","Joining Date (YYYY-MM-DD)","text",date.today().isoformat()),
            ("monthly_salary","Monthly Salary (₹)","number","0")],"required":["employee_code","full_name"]},
        "attendance":{"label":"Attendance Register","table":"attendance","columns":["employee_id","work_date","status","in_time","out_time","hours"],
            "fields":[("employee_id","Employee","combo:employees",""),("work_date","Work Date (YYYY-MM-DD)","text",date.today().isoformat()),
            ("status","Status","choice:Present|Absent|Half Day|Work From Home|Holiday","Present"),
            ("in_time","In Time (HH:MM)","text","09:00"),("out_time","Out Time (HH:MM)","text","18:00"),
            ("hours","Hours (auto calculated)","number","0")],"required":["employee_id","work_date"]},
        "leaves":{"label":"Leave Applications","table":"leaves","columns":["employee_id","leave_type","from_date","to_date","days","status","reason"],
            "fields":[("employee_id","Employee","combo:employees",""),("leave_type","Leave Type","choice:Casual|Sick|Earned|Unpaid|Other","Casual"),
            ("from_date","From Date (YYYY-MM-DD)","text",date.today().isoformat()),("to_date","To Date (YYYY-MM-DD)","text",date.today().isoformat()),
            ("days","Days","number","1"),("status","Approval Status","choice:Pending|Approved|Rejected","Pending"),
            ("reason","Reason","text","")],"required":["employee_id","from_date","to_date"]},
        "payroll":{"label":"Payroll Register","table":"payroll","columns":["employee_id","month","basic_salary","allowance","deduction","net_salary","paid_status"],
            "fields":[("employee_id","Employee","combo:employees",""),("month","Payroll Month (YYYY-MM)","text",date.today().strftime("%Y-%m")),
            ("basic_salary","Basic Salary (₹)","number","0"),("allowance","Allowance (₹)","number","0"),
            ("deduction","Deduction (₹)","number","0"),("net_salary","Net Salary (auto)","number","0"),
            ("paid_status","Payment Status","choice:Pending|Paid|On Hold","Pending")],"required":["employee_id","month"]}
    }
    DISPLAY_SQL = {
        "employees":"""SELECT e.id,e.employee_code,e.full_name,COALESCE(d.department_name,'') department_id,
            COALESCE(g.designation_name,'') designation_id,e.phone,e.joining_date,e.monthly_salary
            FROM employees e LEFT JOIN departments d ON d.id=e.department_id LEFT JOIN designations g ON g.id=e.designation_id ORDER BY e.id DESC""",
        "attendance":"""SELECT a.id,COALESCE(e.employee_code||' - '||e.full_name,'') employee_id,a.work_date,a.status,a.in_time,a.out_time,a.hours
            FROM attendance a LEFT JOIN employees e ON e.id=a.employee_id ORDER BY a.id DESC""",
        "leaves":"""SELECT l.id,COALESCE(e.employee_code||' - '||e.full_name,'') employee_id,l.leave_type,l.from_date,l.to_date,l.days,l.status,l.reason
            FROM leaves l LEFT JOIN employees e ON e.id=l.employee_id ORDER BY l.id DESC""",
        "payroll":"""SELECT p.id,COALESCE(e.employee_code||' - '||e.full_name,'') employee_id,p.month,p.basic_salary,p.allowance,p.deduction,p.net_salary,p.paid_status
            FROM payroll p LEFT JOIN employees e ON e.id=p.employee_id ORDER BY p.id DESC"""
    }
    METRICS = [
        ("Employees","emp","SELECT COUNT(*) FROM employees"),
        ("Present Today","present","SELECT COUNT(*) FROM attendance WHERE work_date=date('now','localtime') AND status='Present'"),
        ("Pending Leaves","leave","SELECT COUNT(*) FROM leaves WHERE status='Pending'"),
        ("Payroll Entries","pay","SELECT COUNT(*) FROM payroll")
    ]
    def prepare_record(self,key,data,record_id):
        if key=="employees":
            if not data["employee_code"].strip(): raise ValueError("Employee code is required.")
            sql="SELECT id FROM employees WHERE employee_code=?"
            old=self.db.execute(sql,(data["employee_code"],)).fetchone()
            if old and old["id"] != record_id: raise ValueError("Employee code already exists.")
            try: datetime.strptime(data["joining_date"],"%Y-%m-%d")
            except ValueError: raise ValueError("Joining date must be YYYY-MM-DD.")
        if key=="attendance":
            try:
                start=datetime.strptime(data["in_time"],"%H:%M")
                end=datetime.strptime(data["out_time"],"%H:%M")
                hrs=(end-start).total_seconds()/3600
                if hrs<0: hrs+=24
                data["hours"]=round(hrs,2)
                datetime.strptime(data["work_date"],"%Y-%m-%d")
            except ValueError: raise ValueError("Enter valid date YYYY-MM-DD and time HH:MM.")
        if key=="leaves":
            try:
                a=datetime.strptime(data["from_date"],"%Y-%m-%d")
                b=datetime.strptime(data["to_date"],"%Y-%m-%d")
                if b<a: raise ValueError()
                data["days"]=(b-a).days+1
            except ValueError: raise ValueError("Leave dates are invalid or To Date is before From Date.")
        if key=="payroll":
            try: datetime.strptime(data["month"],"%Y-%m")
            except ValueError: raise ValueError("Payroll month must be YYYY-MM.")
            emp=self.db.execute("SELECT monthly_salary FROM employees WHERE id=?",(data["employee_id"],)).fetchone()
            if not emp: raise ValueError("Select an employee.")
            if not record_id and float(data["basic_salary"] or 0)==0:
                data["basic_salary"]=float(emp["monthly_salary"] or 0)
            data["net_salary"]=round(float(data["basic_salary"])+float(data["allowance"])-float(data["deduction"]),2)
            if data["net_salary"]<0: raise ValueError("Net salary cannot be negative.")
            dup=self.db.execute("SELECT id FROM payroll WHERE employee_id=? AND month=?",(data["employee_id"],data["month"])).fetchone()
            if dup and dup["id"]!=record_id: raise ValueError("Payroll already exists for this employee and month.")
    def refresh_all(self):
        super().refresh_all()

if __name__=="__main__":
    App().mainloop()
