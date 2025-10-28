from flask import Flask, render_template, request, redirect, url_for, send_file
from flask_sqlalchemy import SQLAlchemy
from yookassa import Configuration, Payment
import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import io
from flask import send_from_directory, abort
from flask import session
from flask import Flask, render_template, request
import sqlite3
from datetime import datetime




BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(
    __name__,
    static_folder=os.path.join(BASE_DIR, "static"),
    static_url_path="/static",
    template_folder=os.path.join(BASE_DIR, "templates")
)
app.secret_key = "super_secret_key"  # нужен для работы сессий

# --- путь к базе данных ---
data_dir = os.path.join(BASE_DIR, "data")
os.makedirs(data_dir, exist_ok=True)  # создаёт папку /data если её нет

db_path = os.path.join(data_dir, "templates.db")
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False



# --- указываем путь к базе ---
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(BASE_DIR, "data", "templates.db")
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"

# --- подключаем SQLAlchemy ---
db = SQLAlchemy(app)

# --- настройки YooKassa ---
Configuration.account_id = "ТВОЙ_SHOP_ID"
Configuration.secret_key = "ТВОЙ_API_KEY"

# --- модель шаблонов ---
class Template(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    description = db.Column(db.String(300))
    category = db.Column(db.String(100))
    file_docx = db.Column(db.String(300))  # путь к Word-файлу
    file_pdf = db.Column(db.String(300))   # путь к PDF-файлу (пока можно None)


        
# --- ГЕНЕРАЦИЯ PDF ---
@app.route("/download/<int:template_id>")
def download_file(template_id):
    from flask import abort, send_file, request

    t = db.session.get(Template, template_id)  # новый синтаксис вместо .query.get()

    if not t:
        abort(404)

    # формат выбирается по параметру
    file_format = request.args.get("format", "docx")
    if file_format == "pdf" and t.file_pdf:
        abs_path = os.path.join(BASE_DIR, t.file_pdf)
    elif file_format == "docx" and t.file_docx:
        abs_path = os.path.join(BASE_DIR, t.file_docx)
    else:
        abort(404)

    if not os.path.exists(abs_path):
        abort(404)

    return send_file(abs_path, as_attachment=True)



@app.route("/")
def index():
    ip = request.remote_addr
    conn = sqlite3.connect("templates.db")
    c = conn.cursor()
    c.execute("INSERT INTO visits (ip) VALUES (?)", (ip,))
    conn.commit()
    # считаем общее количество
    c.execute("SELECT COUNT(*) FROM visits")
    total_visits = c.fetchone()[0]
    conn.close()
    return render_template("index.html", total_visits=total_visits)


@app.route('/category/<category>')
def category_page(category):
    templates = Template.query.filter_by(category=category).all()
    return render_template('category.html', templates=templates, category=category)

@app.route('/template/<int:template_id>')
def template_page(template_id):
    template = Template.query.get(template_id)
    return render_template('template.html', template=template)

@app.route('/buy/<int:template_id>')
def buy(template_id):
    template = Template.query.get(template_id)
    payment = Payment.create({
        "amount": {"value": "99.00", "currency": "RUB"},
        "confirmation": {"type": "redirect", "return_url": "http://127.0.0.1:5000/cart_success"},

        "capture": True,
        "description": f"Покупка шаблона: {template.title}"
    })
    return redirect(payment.confirmation.confirmation_url)

@app.route('/init')
def init_db():
    db.drop_all()
    db.create_all()

    docs = [

        # 🎨 Креативные специалисты
        Template(
            title="Резюме креативного специалиста",
            description="Профессиональное резюме для креативных специалистов и дизайнеров.",
            category="Креативные",
            file_docx="files/creative/creative_specialist_resume.docx",
            file_pdf="files/creative/creative_specialist_resume.pdf",
        ),
        Template(
            title="Бриф на визуальный проект",
            description="Шаблон брифа для визуальных и дизайнерских проектов.",
            category="Креативные",
            file_docx="files/creative/visual_project_brief.docx",
            file_pdf="files/creative/visual_project_brief.pdf",
        ),
        Template(
            title="Коммерческое предложение для креативных услуг",
            description="Шаблон КП для дизайнерских и маркетинговых услуг.",
            category="Креативные",
            file_docx="files/creative/creative_commercial_proposal.docx",
            file_pdf="files/creative/creative_commercial_proposal.pdf",
        ),
        Template(
            title="Договор на оказание креативных услуг",
            description="Контракт на дизайн и креативные услуги.",
            category="Креативные",
            file_docx="files/creative/creative_services_agreement.docx",
            file_pdf="files/creative/creative_services_agreement.pdf",
        ),
        Template(
            title="Сопроводительное письмо креативного специалиста",
            description="Письмо к заявлению на вакансию в креативной сфере.",
            category="Креативные",
            file_docx="files/creative/creative_cover_letter.docx",
            file_pdf="files/creative/creative_cover_letter.pdf",
        ),

        # 💼 Офисные документы
        Template(
            title="Заявление на отпуск",
            description="Стандартное заявление на отпуск для сотрудников.",
            category="Для офиса",
            file_docx="files/office/vacation_application.docx",
            file_pdf="files/office/vacation_application.pdf",
        ),
        Template(
            title="Служебная записка",
            description="Шаблон внутренней служебной записки.",
            category="Для офиса",
            file_docx="files/office/office_memo.docx",
            file_pdf="files/office/office_memo.pdf",
        ),
        Template(
            title="Справка о выполнении работ",
            description="Акт выполненных работ с возможностью указания НДС.",
            category="Для офиса",
            file_docx="files/office/certificate_of_completion.docx",
            file_pdf="files/office/certificate_of_completion.pdf",
        ),
        Template(
            title="Должностная инструкция офис-менеджера",
            description="Подробная инструкция для офис-менеджера.",
            category="Для офиса",
            file_docx="files/office/office_manager_job_description.docx",
            file_pdf="files/office/office_manager_job_description.pdf",
        ),
        Template(
            title="Должностная инструкция секретаря",
            description="Описание обязанностей и функций секретаря.",
            category="Для офиса",
            file_docx="files/office/secretary_job_description.docx",
            file_pdf="files/office/secretary_job_description.pdf",
        ),
        Template(
            title="Должностная инструкция администратора",
            description="Профессиональная инструкция администратора офиса.",
            category="Для офиса",
            file_docx="files/office/administrator_job_description.docx",
            file_pdf="files/office/administrator_job_description.pdf",
        ),
        Template(
            title="Приказ о повышении заработной платы",
            description="Официальный шаблон приказа о повышении оклада.",
            category="Для офиса",
            file_docx="files/office/salary_increase_order.docx",
            file_pdf="files/office/salary_increase_order.pdf",
        ),

        # 👨‍💻 IT-специалисты
        Template(
            title="Техническое задание на разработку ПО",
            description="Шаблон ТЗ для программных проектов.",
            category="IT-специалисты",
            file_docx="files/it/technical_specification.docx",
            file_pdf="files/it/technical_specification.pdf",
        ),
        Template(
            title="Договор на разработку ПО",
            description="Юридический контракт для IT-проектов.",
            category="IT-специалисты",
            file_docx="files/it/software_development_contract.docx",
            file_pdf="files/it/software_development_contract.pdf",
        ),
        Template(
            title="Акт передачи исходного кода",
            description="Форма передачи исходного кода между исполнителем и заказчиком.",
            category="IT-специалисты",
            file_docx="files/it/source_code_transfer_certificate.docx",
            file_pdf="files/it/source_code_transfer_certificate.pdf",
        ),
        Template(
            title="Соглашение о неразглашении (NDA)",
            description="Стандартное NDA для IT-компаний и фрилансеров.",
            category="IT-специалисты",
            file_docx="files/it/nda_agreement.docx",
            file_pdf="files/it/nda_agreement.pdf",
        ),
        Template(
            title="Отчёт по IT-проекту",
            description="Шаблон прогресс-отчёта для IT-специалистов.",
            category="IT-специалисты",
            file_docx="files/it/it_project_report.docx",
            file_pdf="files/it/it_project_report.pdf"
        ),

        # 📈 Менеджеры
        Template(
            title="Должностная инструкция менеджера по продажам",
            description="Описание обязанностей и KPI менеджера по продажам.",
            category="Менеджеры",
            file_docx="files/manager/sales_manager_job_description.docx",
            file_pdf="files/manager/sales_manager_job_description.pdf",
        ),
        Template(
            title="Отчёт по продажам",
            description="Месячный отчёт по показателям продаж.",
            category="Менеджеры",
            file_docx="files/manager/sales_report.docx",
            file_pdf="files/manager/sales_report.pdf",
        ),
        Template(
            title="План KPI менеджера",
            description="План ключевых показателей эффективности.",
            category="Менеджеры",
            file_docx="files/manager/kpi_plan.docx",
            file_pdf="files/manager/kpi_plan.pdf",
        ),
        Template(
            title="Коммерческое предложение для менеджеров",
            description="Шаблон КП для коммерческих отделов.",
            category="Менеджеры",
            file_docx="files/manager/manager_commercial_proposal.docx",
            file_pdf="files/manager/manager_commercial_proposal.pdf",
        ),
        Template(
            title="Договор с клиентом",
            description="Шаблон договора на оказание услуг клиенту.",
            category="Менеджеры",
            file_docx="files/manager/client_agreement.docx",
            file_pdf="files/manager/client_agreement.pdf",
        ),

        # 🎓 Студенты
        Template(
            title="Резюме студента без опыта работы",
            description="Простое резюме для студента или выпускника.",
            category="Студенты",
            file_docx="files/student/student_resume.docx",
            file_pdf="files/student/student_resume.pdf",
        ),
        Template(
            title="Заявление на стажировку",
            description="Форма заявления для прохождения практики.",
            category="Студенты",
            file_docx="files/student/internship_application.docx",
            file_pdf="files/student/internship_application.pdf",
        ),
        Template(
            title="Рекомендательное письмо о стажировке",
            description="Шаблон рекомендации после прохождения практики.",
            category="Студенты",
            file_docx="files/student/internship_reference.docx",
            file_pdf="files/student/internship_reference.pdf",
        ),
        Template(
            title="Отчёт по практике",
            description="Полный шаблон отчёта по производственной практике.",
            category="Студенты",
            file_docx="files/student/internship_report.docx",
            file_pdf="files/student/internship_report.pdf",
        ),
        Template(
            title="Мотивационное письмо студента",
            description="Шаблон письма для поступления в университет или компанию.",
            category="Студенты",
            file_docx="files/student/motivation_letter.docx",
            file_pdf="files/student/motivation_letter.pdf",
        ),

        # 🖌️ Дизайнеры
        Template(
            title="Договор на разработку дизайн-проекта",
            description="Контракт между дизайнером и клиентом.",
            category="Дизайнеры",
            file_docx="files/designer/design_development_agreement.docx",
            file_pdf="files/designer/design_development_agreement.pdf",
        ),
        Template(
            title="Бриф на дизайн-проект",
            description="Шаблон требований к проекту от клиента.",
            category="Дизайнеры",
            file_docx="files/designer/design_project_brief.docx",
            file_pdf="files/designer/design_project_brief.pdf",
        ),
        Template(
            title="Акт приёмки дизайн-проекта",
            description="Шаблон акта сдачи-приёмки работ по дизайну.",
            category="Дизайнеры",
            file_docx="files/designer/design_acceptance_certificate.docx",
            file_pdf="files/designer/design_acceptance_certificate.pdf",
        ),
        Template(
            title="Резюме дизайнера с портфолио",
            description="Резюме для графического или UX/UI дизайнера.",
            category="Дизайнеры",
            file_docx="files/designer/designer_resume.docx",
            file_pdf="files/designer/designer_resume.pdf",
        ),
        Template(
            title="Счёт за дизайн-услуги",
            description="Шаблон счёта на оплату дизайн-услуг.",
            category="Дизайнеры",
            file_docx="files/designer/design_services_invoice.docx",
            file_pdf="files/designer/design_services_invoice.pdf",
        )
    ]

    for d in docs:
        db.session.add(d)
    db.session.commit()

    return "База успешно создана!"


 

@app.route("/debug/static-path")
def debug_static_path():
    return f"Static folder: {app.static_folder}"

@app.route("/static/img/<filename>")
def serve_images(filename):
    from flask import send_from_directory
    import os
    path = os.path.join(app.root_path, "static", "img")
    return send_from_directory(path, filename)

@app.route("/add_to_cart/<int:template_id>", methods=["POST"])
def add_to_cart(template_id):
    cart = session.get("cart", [])
    if template_id not in cart:
        cart.append(template_id)
        session["cart"] = cart
    return {"status": "ok", "cart_count": len(cart)}



@app.route("/cart")
def cart_page():
    cart = session.get("cart", [])
    if not cart:
        templates = []
    else:
        templates = Template.query.filter(Template.id.in_(cart)).all()
    return render_template("cart.html", templates=templates)

@app.route("/buy_cart")
def buy_cart():
    cart = session.get("cart", [])
    if not cart:
        return redirect(url_for("cart_page"))

    payment = Payment.create({
        "amount": {"value": f"{len(cart) * 99}.00", "currency": "RUB"},
        "confirmation": {"type": "redirect", "return_url": "http://127.0.0.1:5000/cart_success"},

        "capture": True,
        "description": f"Покупка {len(cart)} шаблонов"
    })

    return redirect(payment.confirmation.confirmation_url)

@app.route("/cart_success")
def cart_success():
    cart = session.get("cart", [])
    if cart:
        templates = Template.query.filter(Template.id.in_(cart)).all()
        for t in templates:
            t.is_paid = True
        db.session.commit()
        session.pop("cart", None)
    return render_template("payment.html", status="success")

@app.route("/remove_from_cart/<int:template_id>", methods=["POST"])
def remove_from_cart(template_id):
    cart = session.get("cart", [])
    if template_id in cart:
        cart.remove(template_id)
        session["cart"] = cart
    return {"status": "ok", "cart_count": len(cart)}


@app.route("/clear_cart")
def clear_cart():
    session.pop("cart", None)
    return redirect(url_for("cart_page"))

@app.route("/blog")
def blog_page():
    posts = [
    {
        "id": 1,
        "title": "Как составить грамотное резюме",
        "preview": "Советы по созданию эффективного резюме, которое привлечёт внимание работодателя."
    },
    {
        "id": 2,
        "title": "Юридические документы без ошибок",
        "preview": "Как правильно составить договор аренды, купли-продажи и другие юридические документы."
    },
    {
        "id": 3,
        "title": "Бесплатные шаблоны для офиса",
        "preview": "Подборка полезных шаблонов: заявления, приказы, акты и многое другое."
    }
]

    return render_template("blog.html", posts=posts)

@app.route("/blog/<int:post_id>")
def blog_post(post_id):
    posts = {
        1: {"title": "Как составить грамотное резюме", "content": "Резюме — это ваш первый шаг к новой работе. Начните с чёткой структуры: контактные данные, опыт, образование, навыки. Используйте лаконичные формулировки и укажите реальные достижения..."},
        2: {"title": "Юридические документы без ошибок", "content": "Даже мелкая неточность в договоре может привести к большим последствиям. Чтобы этого избежать, используйте проверенные шаблоны, регулярно обновляемые под актуальное законодательство..."},
        3: {"title": "Бесплатные шаблоны для офиса", "content": "На нашем сайте вы найдёте полезные документы для офиса: приказы, заявления, акты, отчёты и многое другое. Все шаблоны оформлены в деловом стиле и готовы к использованию."},
    }
    post = posts.get(post_id)
    return render_template("blog_post.html", post=post)

@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html", title="Политика конфиденциальности")

@app.route("/terms")
def terms():
    return render_template("terms.html", title="Пользовательское соглашение")

@app.route("/contacts")
def contacts():
    return render_template("contacts.html", title="Контакты")

def init_db():
    conn = sqlite3.connect("templates.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS visits (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ip TEXT,
        visit_time DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')
    conn.commit()
    conn.close()

init_db()










if __name__ == "__main__":
    app.run(debug=True)


