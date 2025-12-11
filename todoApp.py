from flask import Flask,render_template,request,redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json #jasonfile so that customized paras can be configured in this website



# Flask is a class in flak module
# render_template is another class in flask ji se template files render hopati

# flas-sqlalchemy ek orm hai jo flask ko multiple types k databases se connect karti hai jese mysql,sqlite etc
# Python objects ko database tables me convert karta hai.

app = Flask(__name__) #Flask ka ek object banate hain (app)
with open("config.json") as f:
    params=json.load(f)["params_url"]

if(params['local_server']=="True"):
    
    app.config['SQLALCHEMY_DATABASE_URI'] = params['localdatabase_URI'] 
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# SQLAlchemy by default track karta rehta hai har object (model) me changes — even agar wo database me commit nahi hua ho.
# so we make it false ta k unnecessary traccking band ho
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = params["proddatabase_URI"] 
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# db instance craete karenge
db = SQLAlchemy(app)

# Model
class Todo(db.Model):
    taskNo = db.Column(db.Integer, primary_key=True)  #id ko humne prim key rakhliya
    title = db.Column(db.String(100), nullable=False) #means ye field empty nahi reh sakti.
    desc = db.Column(db.String(500),nullable=False)
    date_created = db.Column(db.DateTime,default=datetime.utcnow)


# Ye Python ka special method hai jaise __init__
# Ye decide karta hai ki object print hone par kaisa dikhe.
# mostly for debuggig
    def __repr__(self):
        return f'Task {self.taskNo}'

@app.route("/add_todo" ,methods=['GET','POST']) 
#Ye route batata hai ki jab koi user browser me / (home page) khole, to Flask ye function run kare aur "Hello, Flask learning!" message dikhaye.
def add_todo():
    if request.method=='POST':
        print("post working")
        title=request.form['todo title']
        # Ye 'todo title' aur 'todo decrption'HTML form ke input ka name attribute hota hai.
        desc=request.form['todo description']
        todo=Todo(title=title, desc=desc)
        db.session.add(todo)
        db.session.commit()    #add karke changes commit kardega
    return redirect("/")

@app.route("/" ) 
#Ye route batata hai ki jab koi user browser me / (home page) khole, to Flask ye function run kare aur "Hello, Flask learning!" message dikhaye.
def home():
    update=False
    
    return render_template("home.html",update=update)



@app.route("/todolist")
def todolist(): 
    todo = Todo.query.all()
    return render_template("todolist.html",todos=todo)


@app.route("/update/<int:taskNo>",methods=['GET','POST'])
def update(taskNo): 
   if request.method=='POST':
       title=request.form['todo title']
       desc=request.form['todo description']
       todo = Todo.query.filter_by(taskNo=taskNo).first()
       todo.desc=desc
       todo.title=title
       db.session.add(todo)
       db.session.commit()  
       return redirect("/")
   update=True
   todo = Todo.query.filter_by(taskNo=taskNo).first()
   return render_template("home.html",update=update,todo=todo)

@app.route("/delete/<int:taskNo>")
def delete(taskNo): 
    todo = Todo.query.filter_by(taskNo=taskNo).first()
    db.session.delete(todo)
    db.session.commit()
    return redirect("/todolist")


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True,port=2000)#finally run
#   debug=True ka matlab: agar code me koi change karo, Flask automatically restart ho jata hai