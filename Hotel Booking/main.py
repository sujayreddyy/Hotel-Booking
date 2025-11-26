import datetime
from bson import ObjectId
from flask import Flask, render_template, request, session, redirect
import pymongo
import os
APP_ROOT = os.path.dirname(os.path.abspath(__file__))
PROFILE_PATH = APP_ROOT + "/static/profile"
APP_ROOT1 = os.path.dirname(os.path.abspath(__file__))
PROFILE_PATH1 = APP_ROOT1 + "/static/profile"
app = Flask(__name__)
app.secret_key = "project"
my_client = pymongo.MongoClient("mongodb://localhost:27017")
my_db = my_client["hotel_booking"]
customer_collection = my_db["customers"]
admin_collection = my_db["admin"]
room_types_collection = my_db["room_types"]
rooms_collection = my_db["rooms"]
front_desk_collection = my_db["front_desk"]
booking_collection = my_db["booking"]
review_rating_collection = my_db["review_rating"]
payment_collection = my_db["payment"]
count = admin_collection.count_documents({})
if count == 0:
    query = {"username": "admin", "password": "admin"}
    admin_collection.insert_one(query)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/admin_login")
def admin_login():
    return render_template("admin_login.html")


@app.route("/front_desk_login")
def front_desk_login():
    return render_template("front_desk_login.html")


@app.route("/customer_login")
def customer_login():
    return render_template("customer_login.html")


@app.route("/customer_register")
def customer_register():
    return render_template("customer_register.html")


@app.route("/customer_register1", methods=['post'])
def customer_register1():
    name = request.form.get("name")
    email = request.form.get("email")
    phone = request.form.get("phone")
    password = request.form.get("password")
    address = request.form.get("address")
    query = {"email": email}
    count = customer_collection.count_documents(query)
    if count > 0:
        return render_template("message.html", message="Duplicate Email Address")
    query = {"phone": phone}
    count = customer_collection.count_documents(query)
    if count > 0:
        return render_template("message.html", message="Duplicate Phone Number")
    profile_pic = request.files.get('profile_pic')
    path = PROFILE_PATH1 + "/" + profile_pic.filename
    profile_pic.save(path)
    query = {"name": name, "email": email, "phone": phone, "password": password, "address": address, "profile_pic":profile_pic.filename}
    customer_collection.insert_one(query)
    return render_template("message.html", message="Registration Successful")


@app.route("/add_front_desk")
def add_front_desk():
    front_desks = front_desk_collection.find({})
    front_desks = list(front_desks)
    return render_template("add_front_desk.html",front_desks=front_desks)


@app.route("/add_front_desk1",methods=['post'])
def add_front_desk1():
    name = request.form.get("name")
    email = request.form.get("email")
    phone = request.form.get("phone")
    password = request.form.get("password")
    address = request.form.get("address")
    query = {"email":email}
    count = front_desk_collection.count_documents(query)
    if count > 0:
        return render_template("message.html",message="Duplicate Email Address")
    query = {"phone": phone}
    count = front_desk_collection.count_documents(query)
    if count > 0:
        return render_template("message.html", message="Duplicate Phone Number")
    profile_pic = request.files.get('profile_pic')
    path = PROFILE_PATH + "/" + profile_pic.filename
    profile_pic.save(path)
    query = {"name": name, "email":email, "phone":phone, "password":password, "address":address, "profile_pic": profile_pic.filename}
    front_desk_collection.insert_one(query)
    return redirect("/add_front_desk")


@app.route("/change_password")
def change_password():
    front_desk_id  = session['front_desk_id']
    return render_template("change_password.html",front_desk_id=front_desk_id)


@app.route("/change_password1",methods=['post'])
def change_password1():
    front_desk_id = request.form.get("front_desk_id")
    old_password = request.form.get("old_password")
    new_password = request.form.get("new_password")
    query1 = {"_id":ObjectId(front_desk_id)}
    query2 = {"$set":{"password":new_password}}
    front_desk_collection.update_one(query1,query2)
    return render_template("auth_message.html",message="Password Changed Successfully")


@app.route("/add_room_types")
def add_room_types():
    room_types = room_types_collection.find({})
    room_types = list(room_types)
    return render_template("add_room_types.html",room_types=room_types)


@app.route("/add_room_types1",methods=['post'])
def add_room_types1():
    room_type_name = request.form.get("room_type_name")
    benefits = request.form.get("benefits")
    query = {"room_type_name":room_type_name}
    count = room_types_collection.count_documents(query)
    if count > 0:
        return render_template("message.html",message="room type added already")
    query = {"room_type_name":room_type_name, "benefits": benefits}
    room_types_collection.insert_one(query)
    return redirect("/add_room_types")
@app.route("/add_rooms")
def add_rooms():
    room_type_id = request.args.get('room_type_id')
    if room_type_id == None:
        query = {}
    else:
        query = {"room_type_id": ObjectId(room_type_id)}
    rooms  = rooms_collection.find(query)
    rooms = list(rooms)
    room_types = room_types_collection.find({})
    room_types = list(room_types)
    return render_template("add_rooms.html",rooms=rooms,room_types=room_types,set_rating_by_rooms_id=set_rating_by_rooms_id,get_rome_type_by_room_type_id=get_rome_type_by_room_type_id)


@app.route("/add_rooms1",methods=['post'])
def add_rooms1():
    room_number = request.form.get("room_number")
    amount = request.form.get("amount")
    room_type_id = request.form.get('room_type_id')
    query = {"room_number":room_number}
    count= rooms_collection.count_documents(query)
    if count > 0:
        return render_template("message.html", message="Duplicate Room Number")
    query = {"room_number":room_number, "amount":amount, "room_type_id": ObjectId(room_type_id)}
    rooms_collection.insert_one(query)
    return redirect("/add_rooms")


@app.route("/admin_login_action", methods = ['post'])
def admin_login_action():
    username = request.form.get("username")
    password = request.form.get("password")
    query = {"username":username, "password": password}
    count = admin_collection.count_documents(query)
    if count > 0:
        admin = admin_collection.find_one(query)
        session['admin_id'] = str(admin['_id'])
        session['role'] = 'admin'
        return redirect("/admin_home")
    else:
        return render_template("message.html",message="Invalid Login Details")


@app.route("/admin_home")
def admin_home():
    return render_template("admin_home.html")


@app.route("/customer_login_action",methods=['post'])
def customer_login_action():
    email = request.form.get("email")
    password = request.form.get("password")
    query = {"email":email, "password":password}
    count = customer_collection.count_documents(query)
    if count > 0:
        customer = customer_collection.find_one(query)
        session['customer_id'] = str(customer['_id'])
        session['role'] = 'customer'
        return redirect("/customer_home")
    else:
        return render_template("message.html",message="Invalid Login Details")


@app.route("/customer_home")
def customer_home():
    return render_template("customer_home.html")


@app.route("/front_desk_login_action",methods=['post'])
def front_desk_login_action():
    email = request.form.get("email")
    password = request.form.get("password")
    query = {"email": email, "password": password}
    count = front_desk_collection.count_documents(query)
    if count > 0:
        front_desk = front_desk_collection.find_one(query)
        session['front_desk_id'] = str(front_desk['_id'])
        session['role'] = 'front_desk'
        return redirect("/front_desk_home")
    else:
        return render_template("message.html",message="Invalid Login Details")


@app.route("/front_desk_home")
def front_desk_home():
    return render_template("front_desk_home.html")


@app.route("/book_rooms")
def book_rooms():
    room_type_id = request.args.get("room_type_id")
    if room_type_id == None:
        query = {}
    else:
        query = {"room_type_id":ObjectId(room_type_id)}
    room_type_id = room_types_collection.find(query)
    room_type_id = list(room_type_id)
    room_types = room_types_collection.find({})
    room_types = list(room_types)
    return render_template("book_rooms.html",room_types=room_types,room_type_id=room_type_id)


@app.route("/book_rooms1")
def book_rooms1():
    check_in = request.args.get("check_in")
    check_out = request.args.get("check_out")
    room_type_id = request.args.get("room_type_id")
    check_in = check_in+" "+"15:00"
    check_out = check_out+" "+"11:00"

    if room_type_id == "":
       query = {}
    else:
        query = {"room_type_id": ObjectId(room_type_id)}
    print(query)
    rooms = rooms_collection.find(query)
    rooms = list(rooms)
    rooms2 = []
    check_in2 = datetime.datetime.strptime(check_in, '%Y-%m-%d %H:%M')
    check_out2 = datetime.datetime.strptime(check_out, '%Y-%m-%d %H:%M')
    for room in rooms:
        query = {"$or": [{"check_in": {"$gte": check_in2, "$lte": check_out2},"check_out": {"$gte": check_in2, "$gte": check_out2}, "room_id": room['_id'], "status": {"$ne": "booking canceled"} },
                 {"check_in": {"$lte": check_in2, "$lte": check_out2},"check_out": {"$gte": check_in2, "$lte": check_out2}, "room_id": room['_id'], "status": {"$ne": "booking canceled"} },
                 {"check_in": {"$lte": check_in2, "$lte": check_out2},"check_out": {"$gte": check_in2, "$gte": check_out2}, "room_id": room['_id'], "status": {"$ne": "booking canceled"}},
                 {"check_in": {"$gte": check_in2, "$lte": check_out2},"check_out": {"$gte": check_in2, "$lte": check_out2}, "room_id": room['_id'], "status": {"$ne": "booking canceled"} }]}
        count = booking_collection.count_documents(query)
        if count == 0:
            rooms2.append(room)
    return render_template("book_rooms1.html",rooms=rooms2, check_in=check_in, check_out=check_out,set_rating_by_rooms_id=set_rating_by_rooms_id, get_rome_type_by_room_type_id=get_rome_type_by_room_type_id)


@app.route("/book_rooms2")
def book_rooms2():
    rooms_id = request.args.get('rooms_id')
    customer_id = session['customer_id']
    query = {"_id": ObjectId(rooms_id)}
    room = rooms_collection.find_one(query)
    check_in = request.args.get('check_in')
    check_out = request.args.get('check_out')

    check_in = datetime.datetime.strptime(check_in, '%Y-%m-%d %H:%M')
    check_out = datetime.datetime.strptime(check_out, '%Y-%m-%d %H:%M')
    diff = check_out - check_in
    hours = diff.total_seconds() / 3600
    days = hours/24
    if hours % 24 > 0:
        days = days + 1
    days = int(days)
    total_amount = days * int(room['amount'])
    status = 'Payment Pending'
    date = datetime.datetime.now()
    booking_date = check_in.strftime("%Y-%m-%d")
    query = {"rooms_id" : ObjectId(rooms_id), "customer_id": ObjectId(customer_id), "amount":total_amount, "status":status, "check_in":check_in, "check_out":check_out, "date":date, "no_of_days":days, "booking_date": booking_date}
    result = booking_collection.insert_one(query)
    booking_id = result.inserted_id
    query = {"_id": booking_id}
    booking = booking_collection.find_one(query)
    return render_template("book_rooms2.html",booking=booking)


@app.route("/book_rooms3")
def book_rooms3():
    booking_id = request.args.get("booking_id")
    card_number = request.args.get("card_number")
    name_on_card = request.args.get("name_on_card")
    expiry_date = request.args.get("expiry_date")
    card_type = request.args.get("card_type")
    query1 = {"_id":ObjectId(booking_id)}
    query2 = {"$set":{"status": "booked"}}
    booking_collection.update_one(query1,query2)
    date = datetime.datetime.now()
    customer_id = session['customer_id']
    amount = request.args.get("amount")
    query  = {"card_type":card_type,"card_number":card_number,"card_holder_name":name_on_card,"expiry_date":expiry_date,"status":"success","date":date,"amount":amount,"customer_id":ObjectId(customer_id),"booking_id":ObjectId(booking_id), "payment_type": "extra_charges"}
    payment_collection.insert_one(query)
    return render_template("auth_message.html",message="Room Booked Successfully")


@app.route("/view_bookings")
def view_bookings():
    booking_date = request.args.get('booking_date')
    if booking_date == None:
        booking_date = datetime.datetime.now().strftime("%Y-%m-%d")
    if session['role'] == 'customer':
        customer_id = session['customer_id']
        query = {"customer_id":ObjectId(customer_id)}
    else:
        query = {"booking_date": booking_date}
    bookings = booking_collection.find(query)
    bookings = list(bookings)
    bookings.reverse()
    return render_template("view_bookings.html",bookings=bookings,get_customer_by_customer_id=get_customer_by_customer_id,get_rooms_by_rooms_id=get_rooms_by_rooms_id,get_room_type_by_room_type_id=get_room_type_by_room_type_id,get_payment_by_booking_id=get_payment_by_booking_id,booking_date=booking_date,is_reviewed_for_booking_id=is_reviewed_for_booking_id,get_rating_by_booking_id=get_rating_by_booking_id)


@app.route("/admin_logout")
def admin_logout():
    session.clear()
    return render_template("message.html",message="You Have Successfully Logged Out")


@app.route("/customer_logout")
def customer_logout():
    session.clear()
    return render_template("message.html",message="You Have Successfully Logged Out")


@app.route("/front_desk_logout")
def front_desk_logout():
    session.clear()
    return render_template("message.html",message="You Have Successfully Logged Out")


def get_customer_by_customer_id(customer_id):
    query={"_id":customer_id}
    customer = customer_collection.find_one(query)
    return customer


def get_rooms_by_rooms_id(rooms_id):
    query={"_id":rooms_id}
    rooms = rooms_collection.find_one(query)
    return rooms


def get_room_type_by_room_type_id(room_type_id):
    query = {"_id": room_type_id}
    room_type = room_types_collection.find_one(query)
    return room_type


def get_payment_by_booking_id(booking_id):
    query = {"booking_id":booking_id}
    payments = payment_collection.find(query)
    return payments


@app.route("/up_view_bookings")
def up_view_bookings():
    booking_id = request.args.get("booking_id")
    booking_id = ObjectId(booking_id)
    query1 = {"_id": booking_id}
    query2 = {"$set": {"status": "booking canceled"}}
    cancel = booking_collection.update_one(query1, query2)
    return render_template("auth_message.html",message="Booking Canceled Successfully")


@app.route("/up_view_bookings2")
def up_view_bookings2():
    booking_id = request.args.get("booking_id")
    booking_id = ObjectId(booking_id)
    query1 = {"_id": booking_id}
    query2 = {"$set": {"status": "booking canceled"}}
    cancel = booking_collection.update_one(query1, query2)
    return redirect("/book_rooms")


@app.route("/front_desk_view_bookings")
def front_desk_view_bookings():
    booking_id = request.args.get("booking_id")
    booking_id = ObjectId(booking_id)
    query1 = {"_id": booking_id}
    query2 = {"$set":{"status": "Checked In"}}
    cancel = booking_collection.update_one(query1,query2)
    return render_template("auth_message.html",message="Check In Successful")


@app.route("/front_desk_view_bookings1")
def front_desk_view_bookings1():
    booking_id = request.args.get("booking_id")
    extra_charges = request.args.get("extra_charges")
    booking_id = ObjectId(booking_id)
    query1 = {"_id": booking_id}
    query2 = {"$set": {"status": "Checked Out", "extra_charges": extra_charges}}
    cancel = booking_collection.update_one(query1, query2)
    if int(extra_charges) != 0:
        query33 = {"booking_id": booking_id}
        payment = payment_collection.find_one(query33)
        query = {"card_type": payment['card_type'], "card_number": payment['card_number'], "card_holder_name":  payment['card_holder_name'],
                 "expiry_date":  payment['expiry_date'], "status":  'success', "date": datetime.datetime.now(), "amount": extra_charges,
                 "customer_id":  payment['customer_id'], "booking_id": booking_id, "payment_type": "extra_charges"}
        payment_collection.insert_one(query)
    return render_template("auth_message.html", message="Check Out Successful")


@app.route("/give_review_rating")
def give_review_rating():
    booking_id = request.args.get("booking_id")
    booking_id = ObjectId(booking_id)
    return render_template("give_review_rating.html",booking_id=booking_id)


@app.route("/give_review_rating1", methods=['post'])
def give_review_rating1():
    booking_id = request.form.get("booking_id")
    booking_id = ObjectId(booking_id)
    customer_id = session['customer_id']
    customer_id =ObjectId(customer_id)
    review = request.form.get("review")
    rating = request.form.get("rating")
    date = datetime.datetime.now()
    query = {"booking_id":booking_id,"customer_id":customer_id, "review":review, "rating":rating, "date":date}
    review_rating_collection.insert_one(query)
    return render_template("auth_message.html",message="Review Submitted Successfully")


def is_reviewed_for_booking_id(booking_id):
    query = {"booking_id":ObjectId(booking_id)}
    count = review_rating_collection.count_documents(query)
    if count > 0:
        return True
    else:
        return False


def set_rating_by_rooms_id(rooms_id):
    query = {"rooms_id":ObjectId(rooms_id)}
    bookings = booking_collection.find(query)
    bookings = list(bookings)
    bookings_ids = []
    for booking in bookings:
        bookings_ids.append({"booking_id":booking['_id']})
    if len(bookings_ids) == 0:
        return None
    query = {"$or": bookings_ids}
    review_ratings = review_rating_collection.find(query)
    count = 0
    rating = 0
    for review_rating in review_ratings:
        count = count + 1
        rating = rating + int(review_rating['rating'])
    if count == 0:
        return 0
    rating = rating/count
    return rating


def get_rome_type_by_room_type_id(room_type_id):
    query={"_id":room_type_id}
    room_type = room_types_collection.find_one(query)
    return room_type


def get_rating_by_booking_id(booking_id):
    query = {"booking_id": ObjectId(booking_id)}
    ratings = review_rating_collection.find(query)
    total_rating = 0;
    count = 0
    for rating in ratings:
        total_rating = total_rating + int(rating['rating'])
        count = count + 1
    if count == 0:
        return 0
    return round(total_rating/count, 2)


@app.route("/view_reviews")
def view_reviews():
    rooms_id = request.args.get("rooms_id")
    query = {"rooms_id": ObjectId(rooms_id)}
    bookings = booking_collection.find(query)
    bookings = list(bookings)
    bookings_ids = []
    for booking in bookings:
        bookings_ids.append({"booking_id": booking['_id']})
    if len(bookings_ids) == 0:
        return None
    query = {"$or": bookings_ids}
    review_ratings = review_rating_collection.find(query)
    review_ratings = list(review_ratings)
    return render_template("view_reviews.html",review_ratings=review_ratings,get_customer_by_customer_id=get_customer_by_customer_id)


app.run(debug=True)
