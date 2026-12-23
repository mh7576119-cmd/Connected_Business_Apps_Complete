from common_app import ConnectedApp
from datetime import date, datetime

class App(ConnectedApp):
    APP_TITLE = "Medical Store Management Pro"
    DB_NAME = "medical_store_pro.db"
    SUBTITLE = "Medicine • Supplier • Purchase • Batch & Expiry • Sales • Stock"
    SCHEMA = """
    CREATE TABLE IF NOT EXISTS categories(id INTEGER PRIMARY KEY, category_name TEXT NOT NULL UNIQUE);
    CREATE TABLE IF NOT EXISTS suppliers(id INTEGER PRIMARY KEY, supplier_name TEXT NOT NULL, phone TEXT, gstin TEXT, address TEXT);
    CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY, customer_name TEXT NOT NULL, phone TEXT);
    CREATE TABLE IF NOT EXISTS medicines(id INTEGER PRIMARY KEY, medicine_name TEXT NOT NULL, generic_name TEXT, category_id INTEGER,
        supplier_id INTEGER, unit TEXT, purchase_price REAL DEFAULT 0, selling_price REAL DEFAULT 0,
        gst_rate REAL DEFAULT 5, reorder_level INTEGER DEFAULT 10, stock INTEGER DEFAULT 0,
        FOREIGN KEY(category_id) REFERENCES categories(id), FOREIGN KEY(supplier_id) REFERENCES suppliers(id));
    CREATE TABLE IF NOT EXISTS purchases(id INTEGER PRIMARY KEY, purchase_no TEXT NOT NULL UNIQUE, purchase_date TEXT,
        supplier_id INTEGER NOT NULL, medicine_id INTEGER NOT NULL, batch_no TEXT, expiry_date TEXT,
        quantity INTEGER, unit_cost REAL, total REAL, FOREIGN KEY(supplier_id) REFERENCES suppliers(id),
        FOREIGN KEY(medicine_id) REFERENCES medicines(id));
    CREATE TABLE IF NOT EXISTS sales(id INTEGER PRIMARY KEY, invoice_no TEXT NOT NULL, sale_date TEXT,
        customer_id INTEGER, medicine_id INTEGER NOT NULL, batch_no TEXT, quantity INTEGER,
        unit_price REAL, discount REAL DEFAULT 0, gst_rate REAL DEFAULT 5, gst_amount REAL DEFAULT 0,
        line_total REAL DEFAULT 0, payment_mode TEXT,
        FOREIGN KEY(customer_id) REFERENCES customers(id), FOREIGN KEY(medicine_id) REFERENCES medicines(id));
    """
    COMBOS = {
        "categories":{"sql":"SELECT id,category_name FROM categories ORDER BY category_name","format":lambda r:r["category_name"]},
        "suppliers":{"sql":"SELECT id,supplier_name FROM suppliers ORDER BY supplier_name","format":lambda r:r["supplier_name"]},
        "customers":{"sql":"SELECT id,customer_name,phone FROM customers ORDER BY customer_name","format":lambda r:f'{r["customer_name"]} - {r["phone"] or ""}'},
        "medicines":{"sql":"SELECT id,medicine_name,stock,selling_price FROM medicines ORDER BY medicine_name","format":lambda r:f'{r["medicine_name"]} | Stock {r["stock"]} | ₹{r["selling_price"]}'}
    }
    SECTIONS = {
        "categories":{"label":"Medicine Categories","table":"categories","columns":["category_name"],
            "fields":[("category_name","Category Name","text","")],"required":["category_name"]},
        "suppliers":{"label":"Supplier Master","table":"suppliers","columns":["supplier_name","phone","gstin","address"],
            "fields":[("supplier_name","Supplier Name","text",""),("phone","Phone","text",""),
            ("gstin","GSTIN","text",""),("address","Address","text","")],"required":["supplier_name"]},
        "customers":{"label":"Customer Master","table":"customers","columns":["customer_name","phone"],
            "fields":[("customer_name","Customer Name","text",""),("phone","Phone","text","")],"required":["customer_name"]},
        "medicines":{"label":"Medicine Master & Stock","table":"medicines","columns":["medicine_name","generic_name","category_id","supplier_id","unit","purchase_price","selling_price","gst_rate","reorder_level","stock"],
            "fields":[("medicine_name","Medicine Name","text",""),("generic_name","Generic Name","text",""),
            ("category_id","Category","combo:categories",""),("supplier_id","Default Supplier","combo:suppliers",""),
            ("unit","Unit","choice:Tablet|Capsule|Bottle|Strip|Tube|Injection|Piece|Other","Tablet"),
            ("purchase_price","Purchase Price (₹)","number","0"),("selling_price","Selling Price (₹)","number","0"),
            ("gst_rate","GST Rate (%)","number","5"),("reorder_level","Reorder Level","integer","10"),
            ("stock","Opening / Current Stock","integer","0")],"required":["medicine_name"]},
        "purchases":{"label":"Purchase & Stock Inward","table":"purchases","columns":["purchase_no","purchase_date","supplier_id","medicine_id","batch_no","expiry_date","quantity","unit_cost","total"],
            "fields":[("purchase_no","Purchase Number","text",""),("purchase_date","Purchase Date (YYYY-MM-DD)","text",date.today().isoformat()),
            ("supplier_id","Supplier","combo:suppliers",""),("medicine_id","Medicine","combo:medicines",""),
            ("batch_no","Batch Number","text",""),("expiry_date","Expiry Date (YYYY-MM-DD)","text",""),
            ("quantity","Quantity","integer","1"),("unit_cost","Unit Cost (₹)","number","0"),("total","Total (auto)","number","0")],
            "required":["purchase_no","supplier_id","medicine_id","quantity"]},
        "sales":{"label":"Sales Billing Register","table":"sales","columns":["invoice_no","sale_date","customer_id","medicine_id","batch_no","quantity","unit_price","discount","gst_rate","gst_amount","line_total","payment_mode"],
            "fields":[("invoice_no","Invoice Number","text",""),("sale_date","Sale Date (YYYY-MM-DD)","text",date.today().isoformat()),
            ("customer_id","Customer (optional)","combo:customers",""),("medicine_id","Medicine","combo:medicines",""),
            ("batch_no","Batch Number","text",""),("quantity","Quantity","integer","1"),("unit_price","Selling Price (₹)","number","0"),
            ("discount","Discount (₹)","number","0"),("gst_rate","GST Rate (%)","number","5"),
            ("gst_amount","GST Amount (auto)","number","0"),("line_total","Line Total (auto)","number","0"),
            ("payment_mode","Payment Mode","choice:Cash|UPI|Card|Credit|Bank Transfer","Cash")],
            "required":["invoice_no","medicine_id","quantity"]}
    }
    DISPLAY_SQL = {
        "medicines":"""SELECT m.id,m.medicine_name,m.generic_name,COALESCE(c.category_name,'') category_id,
            COALESCE(s.supplier_name,'') supplier_id,m.unit,m.purchase_price,m.selling_price,m.gst_rate,m.reorder_level,m.stock
            FROM medicines m LEFT JOIN categories c ON c.id=m.category_id LEFT JOIN suppliers s ON s.id=m.supplier_id ORDER BY m.id DESC""",
        "purchases":"""SELECT p.id,p.purchase_no,p.purchase_date,COALESCE(s.supplier_name,'') supplier_id,
            COALESCE(m.medicine_name,'') medicine_id,p.batch_no,p.expiry_date,p.quantity,p.unit_cost,p.total
            FROM purchases p LEFT JOIN suppliers s ON s.id=p.supplier_id LEFT JOIN medicines m ON m.id=p.medicine_id ORDER BY p.id DESC""",
        "sales":"""SELECT x.id,x.invoice_no,x.sale_date,COALESCE(c.customer_name,'Walk-in') customer_id,
            COALESCE(m.medicine_name,'') medicine_id,x.batch_no,x.quantity,x.unit_price,x.discount,x.gst_rate,
            x.gst_amount,x.line_total,x.payment_mode FROM sales x LEFT JOIN customers c ON c.id=x.customer_id
            LEFT JOIN medicines m ON m.id=x.medicine_id ORDER BY x.id DESC"""
    }
    METRICS = [
        ("Medicines","meds","SELECT COUNT(*) FROM medicines"),
        ("Suppliers","sup","SELECT COUNT(*) FROM suppliers"),
        ("Low Stock","low","SELECT COUNT(*) FROM medicines WHERE stock<=reorder_level"),
        ("Sales Lines","sales","SELECT COUNT(*) FROM sales")
    ]
    def bind_form_events(self,key,widgets,maps):
        if key=="purchases":
            def fill_cost(_event=None):
                mid=maps["medicine_id"].get(widgets["medicine_id"].get())
                if mid:
                    row=self.db.execute("SELECT purchase_price FROM medicines WHERE id=?",(mid,)).fetchone()
                    widgets["unit_cost"].delete(0,"end"); widgets["unit_cost"].insert(0,str(row["purchase_price"] or 0))
            widgets["medicine_id"].bind("<<ComboboxSelected>>",fill_cost)
        if key=="sales":
            def fill_sale(_event=None):
                mid=maps["medicine_id"].get(widgets["medicine_id"].get())
                if mid:
                    row=self.db.execute("SELECT selling_price,gst_rate FROM medicines WHERE id=?",(mid,)).fetchone()
                    widgets["unit_price"].delete(0,"end"); widgets["unit_price"].insert(0,str(row["selling_price"] or 0))
                    widgets["gst_rate"].delete(0,"end"); widgets["gst_rate"].insert(0,str(row["gst_rate"] or 0))
            widgets["medicine_id"].bind("<<ComboboxSelected>>",fill_sale)
    def prepare_record(self,key,data,record_id):
        if key=="purchases":
            try: datetime.strptime(data["purchase_date"],"%Y-%m-%d")
            except ValueError: raise ValueError("Purchase date must be YYYY-MM-DD.")
            if data["expiry_date"]:
                try: datetime.strptime(data["expiry_date"],"%Y-%m-%d")
                except ValueError: raise ValueError("Expiry date must be YYYY-MM-DD.")
            data["total"]=round(data["quantity"]*data["unit_cost"],2)
            if record_id: raise ValueError("Purchase records cannot be edited here; delete and re-enter to keep stock correct.")
        if key=="sales":
            try: datetime.strptime(data["sale_date"],"%Y-%m-%d")
            except ValueError: raise ValueError("Sale date must be YYYY-MM-DD.")
            taxable=max(0,data["quantity"]*data["unit_price"]-data["discount"])
            data["gst_amount"]=round(taxable*data["gst_rate"]/100,2)
            data["line_total"]=round(taxable+data["gst_amount"],2)
            if record_id: raise ValueError("Sales records cannot be edited here; delete and re-enter to restore stock correctly.")
    def save_record(self,key,data,record):
        if key=="purchases":
            self.db.execute("""INSERT INTO purchases(purchase_no,purchase_date,supplier_id,medicine_id,batch_no,expiry_date,quantity,unit_cost,total)
                VALUES(?,?,?,?,?,?,?,?,?)""",tuple(data.values()))
            self.db.execute("UPDATE medicines SET stock=stock+? WHERE id=?",(data["quantity"],data["medicine_id"]))
            if data["unit_cost"]>0:
                self.db.execute("UPDATE medicines SET purchase_price=? WHERE id=?",(data["unit_cost"],data["medicine_id"]))
            return
        if key=="sales":
            med=self.db.execute("SELECT stock FROM medicines WHERE id=?",(data["medicine_id"],)).fetchone()
            if not med: raise ValueError("Medicine not found.")
            if data["quantity"]>med["stock"]: raise ValueError(f'Insufficient stock. Available: {med["stock"]}')
            self.db.execute("""INSERT INTO sales(invoice_no,sale_date,customer_id,medicine_id,batch_no,quantity,unit_price,discount,gst_rate,gst_amount,line_total,payment_mode)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",tuple(data.values()))
            self.db.execute("UPDATE medicines SET stock=stock-? WHERE id=?",(data["quantity"],data["medicine_id"]))
            return
        super().save_record(key,data,record)
    def before_delete(self,key,row):
        if key=="purchases":
            self.db.execute("UPDATE medicines SET stock=stock-? WHERE id=?",(row["quantity"],row["medicine_id"]))
            if self.db.execute("SELECT stock FROM medicines WHERE id=?",(row["medicine_id"],)).fetchone()[0]<0:
                raise ValueError("Cannot delete this purchase because the purchased stock has already been sold or used.")
        if key=="sales":
            self.db.execute("UPDATE medicines SET stock=stock+? WHERE id=?",(row["quantity"],row["medicine_id"]))

if __name__=="__main__":
    App().mainloop()
