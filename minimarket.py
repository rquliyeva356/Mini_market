
import json
import os
import time
from datetime import datetime

USERS_FILE = "users.json"
PRODUCTS_FILE = "products.json"

def initial_setup():
    if not os.path.exists(USERS_FILE):
        default_users = [{
            "username": "student1",
            "password": "1234",
            "balance": 100.0,
            "failed_attempts": 0,
            "lock_until": 0
        }]
        with open(USERS_FILE, "w") as f:
            json.dump(default_users, f, indent=4)

    if not os.path.exists(PRODUCTS_FILE):
        default_products = {
            "Geyimlər": [
                {"id": 1, "name": "T-Shirt", "price": 12.50},
                {"id": 2, "name": "Hoodie", "price": 45.00},
                {"id": 3, "name": "Jeans", "price": 60.00}
            ],
            "Elektronika": [
                {"id": 4, "name": "Qulaqlıq", "price": 35.00},
                {"id": 5, "name": "Powerbank", "price": 25.00}
            ]
        }
        with open(PRODUCTS_FILE, "w") as f:
            json.dump(default_products, f, indent=4)

def load_data(filename):
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return [] if "user" in filename else {}

def save_data(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

def log_event(username, message):
    filename = f"history_{username}.log"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(filename, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")

def login():
    users = load_data(USERS_FILE)
    print("\n--- Mini Mağaza Giriş ---")
    uname = input("İstifadəçi adı: ")
    user = next((u for u in users if u['username'] == uname), None)
    
    if not user:
        print("İstifadəçi tapılmadı!"); return None

    while True:
        now = time.time()
        if user.get('lock_until', 0) > now:
            wait = int(user['lock_until'] - now)
            print(f"Hesab bloklanıb! {wait} saniyə gözləyin...")
            time.sleep(1); continue

        pw = input("Şifrə: ")
        if user['password'] == pw:
            user['failed_attempts'] = 0
            user['lock_until'] = 0
            save_data(USERS_FILE, users)
            log_event(uname, "LOGIN_SUCCESS")
            return user
        else:
            user['failed_attempts'] = user.get('failed_attempts', 0) + 1
            log_event(uname, f"LOGIN_FAIL (cəhd {user['failed_attempts']})")
            if user['failed_attempts'] >= 3:
                user['lock_until'] = time.time() + 10
                user['failed_attempts'] = 0
                save_data(USERS_FILE, users)
                print("3 dəfə səhv! 10 saniyə gözləmə tətbiq edildi.")
            else:
                print(f"Səhv şifrə! Qalan cəhd: {3 - user['failed_attempts']}")

def main():
    initial_setup()
    user = login()
    if not user: return

    username = user['username']
    
    while True:
        users_list = load_data(USERS_FILE)
        current_user = next(u for u in users_list if u['username'] == username)
        
        print(f"\n--- Ana Menyu | Balans: {current_user['balance']} AZN ---")
        print("1) Kateqoriyalar\n2) Səbətim\n3) Favoritlər\n4) Tarixçə\n5) Ayarlar (Şifrə dəyiş)\n0) Çıxış")
        choice = input("Seçim edin: ")

        if choice == "1":
            prods = load_data(PRODUCTS_FILE)
            cats = list(prods.keys())
            for i, cat in enumerate(cats, 1): print(f"{i}) {cat}")
            
            c_choice = input("Kateqoriya nömrəsi: ")
            if c_choice.isdigit() and 1 <= int(c_choice) <= len(cats):
                cat_name = cats[int(c_choice)-1]
                for p in prods[cat_name]:
                    print(f"[{p['id']}] {p['name']} - {p['price']} AZN")
                
                p_id = input("Məhsul ID daxil et: ")
                item = next((p for p in prods[cat_name] if str(p['id']) == p_id), None)
                
                if item:
                    qty = int(input("Miqdar: "))
                    if qty > 0:
                        opt = input("B (Səbət), F (Favorit), X (Ləğv): ").upper()
                        if opt == "B":
                            basket = load_data(f"basket_{username}.json")
                            basket.append({"name": item['name'], "price": item['price'], "qty": qty, "total": item['price']*qty})
                            save_data(f"basket_{username}.json", basket)
                            log_event(username, f"BASKET_ADD: {item['name']} x{qty}")
                        elif opt == "F":
                            favs = load_data(f"favs_{username}.json")
                            favs.append(item)
                            save_data(f"favs_{username}.json", favs)
                            print("Favoritlərə əlavə edildi.")
        
        elif choice == "2":
            basket_file = f"basket_{username}.json"
            basket = load_data(basket_file)
            total = sum(i['total'] for i in basket)
            print("\n--- Səbətiniz ---")
            for i, item in enumerate(basket):
                print(f"{i}) {item['name']} x{item['qty']} = {item['total']} AZN")
            print(f"Cəm: {total} AZN")
            
            cmd = input("Əmr (checkout/clear/back): ").lower()
            if cmd == "checkout":
                if current_user['balance'] >= total:
                    current_user['balance'] -= total
                    save_data(USERS_FILE, users_list)
                    save_data(basket_file, [])
                    log_event(username, f"CHECKOUT_SUCCESS: {total} AZN")
                    print("Alış uğurla başa çatdı!")
                else:
                    log_event(username, "CHECKOUT_FAIL (balans çatışmır)")
                    print("Balans kifayət deyil!")
            elif cmd == "clear":
                save_data(basket_file, [])

        elif choice == "4":
            if os.path.exists(f"history_{username}.log"):
                with open(f"history_{username}.log", "r") as f:
                    lines = f.readlines()
                    for l in lines[-20:]: print(l.strip())

        elif choice == "0":
            break

if __name__ == "__main__":
    main()