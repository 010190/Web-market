from flask import Flask, render_template, request, session
from flask_bootstrap import Bootstrap4
from flask_login import UserMixin, login_user, LoginManager, current_user
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from sqlalchemy import MetaData
from sqlalchemy import Table, Column, Integer, String
from sqlalchemy import create_engine, Float, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase, Mapped, mapped_column, relationship
from werkzeug.security import generate_password_hash, check_password_hash
from wtforms import SelectField
from wtforms.fields.simple import SubmitField
from wtforms.validators import DataRequired

app = Flask(__name__)
bootstrap = Bootstrap4(app)
app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'

engine = create_engine('sqlite:///product_dbase.sqlite')
app.config["SQLALCHEMY_DATABASE_URI"] = 'sqlite:///product_dbase.sqlite'
conn = engine.connect()


login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)
db.init_app(app)


#

# print(data_frame["price"])
#

# data_frame.to_csv("products_asos.csv")

# data_frame = pd.read_csv('products_asos.csv')
# data_frame = data_frame.dropna().drop_duplicates(subset=["images","name", "description"])
# correct_list = []
# for item in data_frame["price"]:
#     if "Now" in str(item):
#         item = item.replace("Now", "").strip()
#
#         correct_list.append(float(item))
#     elif "From" in str(item):
#         item = item.replace("From", "").strip()
#
#         correct_list.append(float(item))
#     else:
#         correct_list.append(float(item))
# # data_frame["images"] = [ast.literal_eval(item)[0] for item in data_frame["images"]]
# data_frame["description"] = [ast.literal_eval(item)['Product Details'] for item in data_frame["description"]]
#
# data_frame["price"] = correct_list
# data_frame.to_csv('products_asos.csv')
class Size(FlaskForm):
    size = SelectField("Size", validators=[DataRequired()], choices=["S", "M", "L", "XL"])
    submit = SubmitField("Buy")


class Products(Base):
    __tablename__ = "products_table"
    id = Column(Integer, primary_key=True)
    url = Column(String(200))
    name = Column(String(200))

    size = Column(String(200))
    category = Column(String(100))
    price = Column(Float)
    color = Column(String(20))
    description = Column(String(1000))
    images = Column(String(1000))


class Wishlist(Base):
    __tablename__ = "user_wishlist"
    id = Column(Integer, primary_key=True)

    name = Column(String(200))

    size = Column(String(200))
    price = Column(Float)
    user = relationship("User", back_populates="wishlist")
    user_id: Mapped[int] = mapped_column(Integer, db.ForeignKey("users.id"))


class User(UserMixin,Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)

    email = Column(String(250), nullable=False, unique=True)

    password = Column(String(250), nullable=False)
    basket = relationship("Basket", back_populates="user")
    wishlist = relationship("Wishlist", back_populates="user")


class Basket(Base):
    __tablename__ = "user_basket"
    id = Column(Integer, primary_key=True)

    name = Column(String(200))

    size = Column(String(200))
    price = Column(Float)
    user = relationship("User", back_populates="basket")
    user_id: Mapped[int] = mapped_column(Integer, db.ForeignKey("users.id"))


metadata = MetaData()
products = Table('products_table', metadata, autoload_with=engine)
#
#
Base.metadata.create_all(engine)
#
# #
# #
# Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)


@login_manager.user_loader
def load_user(user_id):
    return db.get_or_404(user_id)


# with open('products_asos.csv', encoding='utf-8', newline='') as csv_file:
#     csvreader = csv.DictReader(csv_file, quotechar='"')
#     product_list = []
#     for row in list(csvreader)[:200]:
#         product = Products(url=row["url"], name=row["name"], price=row["price"],size=row["size"],category=row["category"], color=row["color"],
#                            description=row["description"], images=row["images"])
#
#         session = Session()
#         session.add(product)
#         session.commit()

#
@app.route('/', methods=['GET', 'POST'])
def index():
    query = products.select()
    result = conn.execute(query).fetchmany(10)

    return render_template("index.html", results=result)


@app.route('/product/<int:id>', methods=['GET', 'POST'])
def product(id):
    query = products.select().where(products.columns.id == id)
    result = conn.execute(query).fetchone()
    form = Size()

    if request.method == "POST":
        # email = session['email']
        user = db.session.query(User).where(User.email == current_user.email).first()
        size = request.form.get('size')
        quantity = request.form.get('quantity')
        basket = Basket(name=result.name, size=size, quantity=quantity, price=result.price, user=user.id)
        #                            description=row["description"], images=row["images"])
        #
        session1 = Session()
        session1.add(basket)
        session1.commit()
    return render_template("product_view.html", result=result, form=form)


@app.route('/search', methods=['GET', 'POST'])
def search():
    if request.method == "POST":
        description = request.form.get('name')
        print(f"Description:{description}")
        output = conn.execute(
            text(f"SELECT * FROM products_table  WHERE description LIKE '%{description}%' ")).fetchall()
        return render_template('search_result.html', results=output)
    return render_template('search_result.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == "POST":
        email = request.form.get('email')
        print(email)
        with engine.connect() as conn:
            user = db.session.query(User).where(User.email == email).first()
            print(user)
            if check_password_hash(user.password, login.password.data):
                session['email'] = email
                login_user(user)
                print("user logged in ")
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == "POST":
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        email = request.form.get("email")
        print(email, password, confirm_password)
        if password == confirm_password:
            user = User(
                email=email,
                password=generate_password_hash(password=password, method="pbkdf2:sha256",
                                                salt_length=8),
            )
            login_user(user)
            session['email'] = email
            session1 = Session()
            session1.add(user)
            session1.commit()
            print(f"User added {email}, {password}, {confirm_password}")

    return render_template('register.html')


@app.route('/basket', methods=['GET', 'POST'])
def basket():
    email = session['email']
    user = db.session.query(User).where(User.email == email).first
    basket = db.session.query(Basket).where(Basket.user_id == user.id).all()
    return render_template('basket.html', results=basket)


if __name__ == "__main__":
    app.run(debug=True)
