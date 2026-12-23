CONNECTED BUSINESS DESKTOP APPS

Requirements:
- Python 3.10 or newer
- Tkinter and SQLite (included with standard Windows Python installer)

Run each app from this folder:
  python hr_payroll_pro.py
  python school_management_pro.py
  python medical_store_pro.py

All databases are created beside their Python files.

HR PAYROLL:
- Departments and Designations feed Employee dropdowns.
- Employees feed Attendance, Leave and Payroll dropdowns.
- Attendance hours and payroll net salary are calculated.
- Payroll basic salary defaults from employee monthly salary when creating a payroll record.

SCHOOL:
- Classes feed Sections, Students, Fee Structure and Exams.
- Section dropdown is filtered by selected class in Student Admission.
- Students feed Fee Collection, Attendance and Results.
- Exams and students feed Results.

MEDICAL STORE:
- Categories and Suppliers feed Medicine Master.
- Suppliers and Medicines feed Purchase.
- Purchases increase medicine stock.
- Customers and Medicines feed Sales.
- Sales deduct medicine stock and calculate GST/line total.
- Deleting a sale restores stock; deleting a purchase reverses stock if possible.

Important:
- These are connected desktop starter applications, not certified payroll, school ERP,
  pharmacy POS, or statutory accounting products.
- Medical sale records are line-level records (one medicine per row/invoice number).
  Batch-wise stock allocation, prescription control, Schedule H/H1 compliance,
  barcode support, GST invoice printing, and e-invoicing are not included.
- HR PF/ESI/TDS statutory calculations, payslip printing, biometric integration,
  and bank salary file are not included.
- School transport, timetable, parent portal, SMS, report card printing and
  statutory education-board integrations are not included.
- Back up each .db file regularly.
