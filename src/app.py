from flask import render_template, request
from models import app, User, Item, Purchase, Purchase_detail, db
import sqlalchemy 
from sqlalchemy  import func
from datetime import datetime 


#ページの遷移
@app.route("/")
def index():
    users = User.query.all()
    return render_template("1_index.html", users=users)

@app.route("/item")
def item():
    items = Item.query.all()
    return render_template("2_item.html", items=items)

@app.route("/purchase")
def purchase():
    users = User.query.all()
    items = Item.query.all()
    return render_template("3_purchase.html", items=items, users=users) 

@app.route("/purchase_data_statistics")
def purchase_data_statistics():
    joined_purchase_details = db.session.query(Purchase, Purchase_detail).join(Purchase_detail, Purchase.purchase_id==Purchase_detail.purchase_id).all()
    joined_purchase_details = db.session.query(Purchase, Purchase_detail, User).join(Purchase_detail, Purchase.purchase_id==Purchase_detail.purchase_id).join(User, Purchase.user_id==User.user_id).all()
    joined_purchase_details = db.session.query(Purchase, Purchase_detail, User, Item).join(Purchase_detail, Purchase.purchase_id==Purchase_detail.purchase_id).join(User, Purchase.user_id==User.user_id).join(Item, Purchase_detail.item_id==Item.item_id).all()
    users = User.query.all()
    return render_template("4_purchase_data_statistics.html", joined_purchase_details=joined_purchase_details, users=users) 
    
    
#機能系
#1-1 ユーザー登録
@app.route("/add_user",methods=["POST"])
def add_user():
    user_id =  request.form["input-user-id"]
    user_name =  request.form["input-user-name"]
    age =  request.form["input-age"]
    gender =  request.form["input-gender"]
    user = User(user_id, user_name, age, gender)
    try:
        db.session.add(user)
        db.session.commit()
    except sqlalchemy.exc.IntegrityError:
        return render_template("error.html")
    return render_template("1-1_confirm_added_user.html", user=user)

#1-2 性別で抽出
@app.route("/select_gender",methods=["POST"])
def select_gender():
    gender = request.form["input-gender2"]
    users = User.query.filter(User.gender==gender).all()
    return render_template("1-2_result_select_gender.html", users=users)


#2-1 商品登録
@app.route("/add_item",methods=["POST"])
def add_item():
    item_id =  request.form["input-item-id"]
    item_name =  request.form["input-item-name"]
    price =  request.form["input-price"]
    item = Item(item_id, item_name, price)
    try:
        db.session.add(item)
        db.session.commit()
    except sqlalchemy.exc.IntegrityError:
        return render_template("error.html")
    return render_template("2-1_confirm_added_item.html", item=item)

#2-2 商品削除
@app.route("/delete_item",methods=["POST"])
def delete_item():
    item_id =  request.form["delete-item-id"]
    item = Item.query.filter_by(item_id=item_id).first()
    try:
        db.session.delete(item)
        db.session.commit()
    except sqlalchemy.exc.IntegrityError:
        return render_template("error.html")
    return render_template("2-2_confirm_deleted_item.html", item=item)

#2-3 商品の更新
@app.route("/update_item", methods=["POST"])
def update_item():
    item_id =  request.form["update-item-id"]
    updated_item_name = request.form["update-item-name"]
    update_price = request.form["update-item-price"]
    item = Item.query.filter_by(item_id=item_id).first()
    try:
        item.item_name = updated_item_name
        item.price = update_price
        db.session.add(item)
        db.session.commit()
    except sqlalchemy.exc.IntegrityError:
        return render_template("error.html")
    return render_template("2-3_confirm_updated_item.html", item=item)

#2-4 商品名で抽出   
@app.route("/select_item_name", methods=["POST"])
def select_item_name():
    item_name =  request.form["select-item-name"]
    select_target = "%{}%".format(item_name)
    items = Item.query.filter(Item.item_name.like(select_target)).all()
    result_type = "抽出"
    return render_template("2-4_result_items.html", items=items, result_type=result_type)

#2-5 単価で並び替え   
@app.route("/sorting_item", methods=["POST"])
def sorting_item():
    order_type =  request.form["order_type"]
    if order_type == "ascending":
        items = Item.query.order_by(Item.price)
    else:
        items = Item.query.order_by(Item.price.desc())
    result_type = "並び替え"
    return render_template("2-4_result_items.html", items=items, result_type=result_type)

#3-1 購入情報登録   
@app.route("/add_purchase", methods=["POST"])
def add_purchase():
    user_name =  request.form["input-user-name"]
    item_name1 = request.form["input-item-name1"]
    quantity1 = request.form["input-quantity1"]
    item_name2 = request.form["input-item-name2"]
    quantity2 = request.form["input-quantity2"]
    date = request.form["input-date"]
    date = datetime.strptime(date, "%Y-%m-%d")
    user = User.query.filter_by(user_name=user_name).first()
    purchase = Purchase(user.user_id, date)
    try:
        db.session.add(purchase)
        db.session.commit()
    except sqlalchemy.exc.IntegrityError:
        return render_template("error.html")
    
    item1 = Item.query.filter_by(item_name=item_name1).first()
    purchase_detail = Purchase_detail(purchase.purchase_id, item1.item_id, quantity1)
    try:
        db.session.add(purchase_detail)
        db.session.commit()
    except sqlalchemy.exc.IntegrityError:
        return render_template("error.html")
    
    if item_name2:
        item2 = Item.query.filter_by(item_name=item_name2).first()
        purchase_detail = Purchase_detail(purchase.purchase_id, item2.item_id, quantity2)
        try:
            db.session.add(purchase_detail)
            db.session.commit()
        except sqlalchemy.exc.IntegrityError:
            return render_template("error.html")
    
    return render_template("3-1_confirm_purchase.html", purchase=purchase)

#3-2 購入情報削除
@app.route("/delete_purchase", methods=["POST"])
def delete_purchase():
    purchase_id =  request.form["delete-purchase-id"]
    purchase = Purchase.query.filter_by(purchase_id=purchase_id).first()
    try:
        db.session.delete(purchase)
        db.session.commit()
    except sqlalchemy.exc.IntegrityError:
        return render_template("error.html")
    return render_template("3-2_confirm_deleted_purchase.html", purchase=purchase)

#4-1 購入情報検索    
@app.route("/serch_purchase", methods=["POST"])
def serch_purchase():
    item_name = request.form["serch-item-name"]
    user_name = request.form["serch-user-name"]
    date = request.form["serch-date"]
    
    if item_name:
        serch_target = "%{}%".format(item_name)
        items = Item.query.filter(Item.item_name.like(serch_target)).all()
        # item_id_list = []
        # for item in items:
        #     item_id_list.append(item.item_id)
        item_id_list = [item.item_id for item in items]
               
    if user_name:
        user = User.query.filter_by(user_name=user_name).first()
        user_id = user.user_id
    else:
        user = None
    if date:
        date = datetime.strptime(date, "%Y-%m-%d")
        
    is_user_or_date = True
    if user and date:
        purchases = Purchase.query.filter(Purchase.user_id==user_id, Purchase.date==date).all()
    elif user:
        purchases = Purchase.query.filter(Purchase.user_id==user_id).all()
    elif date:
        purchases = Purchase.query.filter(Purchase.date==date).all()
    else:
        is_user_or_date = False
        
    if is_user_or_date:
        # purchase_id_list = []
        # for purchase in purchases:
        #     purchase_id_list.append(purchase.purchase_id)
        purchase_id_list = [purchase.purchase_id for purchase in purchases]    
        
    if is_user_or_date and item_name:
        Purchase_details = Purchase_detail.query.filter(Purchase_detail.item_id.in_(item_id_list), Purchase_detail.purchase_id.in_(purchase_id_list)).all()
        return render_template("4-1_result_serch_purchase.html", purchase_details=Purchase_details)
    elif is_user_or_date:
        Purchase_details = Purchase_detail.query.filter(Purchase_detail.purchase_id.in_(purchase_id_list)).all()
        return render_template("4-1_result_serch_purchase.html", purchase_details=Purchase_details)
    elif item_name:
        Purchase_details = Purchase_detail.query.filter(Purchase_detail.item_id.in_(item_id_list)).all()
        return render_template("4-1_result_serch_purchase.html", purchase_details=Purchase_details)
    else:
        return render_template("error.html") 

#4-2 総ユーザー数算出    
@app.route("/count_users", methods=["POST"])
def count_users(): 
    statistics_type = "総ユーザー数"   
    number_of_users = db.session.query(User).count()
    result = str(number_of_users) + "人"
    return render_template("4-2_result_statistics.html", statistics_type=statistics_type, result=result)

#4-3 総販売商品数量算出    
@app.route("/count_quantity", methods=["POST"])
def count_quantity(): 
    statistics_type = "総販売商品数量"   
    total_quantity = db.session.query(func.sum(Purchase_detail.quantity)).first()
    for row in total_quantity:
        result = row
    result = str(int(result)) + "個"
    return render_template("4-2_result_statistics.html", statistics_type=statistics_type, result=result)

#4-4 総売上算出    
@app.route("/total_sales", methods=["POST"])
def total_sales(): 
    statistics_type = "総売上"   
    joined_table = db.session.query(Purchase_detail.purchase_id, Item.price, Item.item_id, Purchase_detail.quantity).join(Item, Purchase_detail.item_id==Item.item_id).all()
    total_sales = 0
    for row in joined_table:
        if row.quantity:
            sale = row.price * row.quantity
            total_sales += sale
    result = str(total_sales) + "円"
    return render_template("4-2_result_statistics.html", statistics_type=statistics_type, result=result)

#4-5 販売数量別ランキング    
@app.route("/ranking_items", methods=["POST"])
def ranking_items(): 
    statistics_type = "販売数量別ランキング"   
    purchase_details = Purchase_detail.query.all()
    item_count_dict = {}
    #{item_id_A:総数量,}
    for purchase_detail in purchase_details:
        item_id = purchase_detail.item_id
        quantity = purchase_detail.quantity
        if quantity:
            if item_count_dict.get(item_id) is None:
                item_count_dict[item_id] = quantity
            else:
                item_count_dict[item_id] = item_count_dict[item_id] + quantity
    item_count_dict = sorted(item_count_dict.items(), key=lambda x:x[1], reverse=True)
    items = []
    for index, item_tuple in enumerate(item_count_dict):
        item = list(item_tuple)
        item_name = Item.query.filter_by(item_id=item[0]).first().item_name
        item.append(item_name)
        item.append(str(index+1)+ "位")
        items.append(item)
        
    return render_template("4-3_result_ranking.html", statistics_type=statistics_type, items=items)
    
if __name__ == "__main__":
    app.run(debug=True)
    