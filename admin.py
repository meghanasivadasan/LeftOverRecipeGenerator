import sqlite3

conn = sqlite3.connect('leftover_recipes.db')
cur = conn.cursor()


cur.execute('''
CREATE TABLE IF NOT EXISTS admins (
    admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
''')

cur.execute('''
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    email TEXT,
    phone TEXT,
    password TEXT
)
''')

cur.execute('''
CREATE TABLE IF NOT EXISTS recipes (
    recipe_id INTEGER PRIMARY KEY AUTOINCREMENT,
    recipe_name TEXT,
    ingredients TEXT,
    instructions TEXT
)
''')

cur.execute('''
CREATE TABLE IF NOT EXISTS reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    recipe_id INTEGER,
    username TEXT,
    review_text TEXT,
    rating INTEGER,
    FOREIGN KEY(recipe_id) REFERENCES recipes(recipe_id)
)
''')

conn.commit()

cur.execute("SELECT COUNT(*) FROM admins")
if cur.fetchone()[0] == 0:
    cur.execute("INSERT INTO admins (username, password) VALUES (?, ?)", ("admin", "2255"))
    conn.commit()


default_recipes = {
    "Fried Rice": {
        "ingredients": ["rice", "egg", "carrot", "capsicum", "soy sauce"],
        "instructions": """1. Heat oil in a pan.
2. Add chopped vegetables and fry for 3–4 minutes.
3. Add cooked rice, soy sauce, and scrambled egg.
4. Mix well and cook for another 2 minutes.
5. Serve hot with sauce."""
    },
    "Lemon Rice": {
        "ingredients": ["rice", "lemon", "salt", "turmeric"],
        "instructions": """1. Heat oil and add mustard seeds and curry leaves.
2. Add turmeric and mix with cooked rice.
3. Add lemon juice and salt.
4. Mix well and serve."""
    },
    "Vegetable Soup": {
        "ingredients": ["carrot", "onion", "tomato", "beans"],
        "instructions": """1. Chop all vegetables finely.
2. Boil them in water for 10–15 minutes.
3. Add salt and pepper.
4. Serve hot."""
    }
}

cur.execute("SELECT COUNT(*) FROM recipes")
if cur.fetchone()[0] == 0:
    for name, data in default_recipes.items():
        cur.execute("INSERT INTO recipes (recipe_name, ingredients, instructions) VALUES (?, ?, ?)",
                    (name, ", ".join(data["ingredients"]), data["instructions"]))
    conn.commit()


def register():
    print("\n--- User Registration ---")
    username = input("Enter your name: ").strip()
    while True:
        email = input("Enter your email: ")
        if len(email) >= 10 and "@gmail.com" in email:
            break
        else:
            print("Enter a valid Email Address")
    while True:
        phone = input("Enter your phone number: ")
        if len(phone) == 10:
            break
        else:
            print("Enter a valid phone number")
    password = input("Enter your password: ")
    confirm = input("Confirm your password: ")
    if password != confirm:
        print("Passwords do not match. Registration failed.")
        return
    try:
        cur.execute("INSERT INTO users (username, email, phone, password) VALUES (?, ?, ?, ?)",
                    (username, email, phone, password))
        conn.commit()
        print(f"Registration successful! Welcome, {username}")
        login()
    except sqlite3.IntegrityError:
        print("Username already exists. Try another.")


def login():
    print("\n--- Login as ---")
    print("1. Admin")
    print("2. User")
    role_choice = input("Select your choice: ").strip()

    if role_choice == "1":
        username = input("Admin Username: ")
        password = input("Admin Password: ")
        cur.execute("SELECT * FROM admins WHERE username=? AND password=?", (username, password))
        if cur.fetchone():
            print("Admin login successful!")
            admin_menu()
        else:
            print("Invalid admin credentials!")
    elif role_choice == "2":
        username = input("Username: ")
        password = input("Password: ")
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        if cur.fetchone():
            print(f"Login successful! Welcome, {username}")
            user_menu(username)
        else:
            print("Invalid user credentials!")
    else:
        print("Invalid choice!")


def user_menu(username):
    while True:
        print(f"\n--- {username}'s Dashboard ---")
        print("1. Get Recipe Suggestions")
        print("2. Add Recipe")
        print("3. Add Review for a Recipe")
        print("4. View All Recipes with Reviews")
        print("5. Logout")
        choice = input("Enter your choice: ")

        if choice == "1":
            recipe_suggestion()
        elif choice == "2":
            add_recipe()
        elif choice == "3":
            add_review(username)
        elif choice == "4":
            view_all_recipes_with_reviews()
        elif choice == "5":
            print("Logged out successfully.")
            break
        else:
            print("Invalid choice!")

def add_recipe():
    name = input("Recipe Name: ")
    ingredients = input("Ingredients (comma separated): ")
    instructions = input("Enter detailed recipe instructions: ")
    cur.execute("INSERT INTO recipes (recipe_name, ingredients, instructions) VALUES (?, ?, ?)",
                (name, ingredients, instructions))
    conn.commit()
    print(f"Recipe '{name}' added successfully!")


def add_review(username):
    print("\n--- Add Review ---")
    cur.execute("SELECT recipe_id, recipe_name FROM recipes")
    recipes = cur.fetchall()
    for r in recipes:
        print(f"{r[0]}. {r[1]}")

    try:
        recipe_id = int(input("Enter Recipe ID to review: "))
        cur.execute("SELECT recipe_name FROM recipes WHERE recipe_id=?", (recipe_id,))
        recipe = cur.fetchone()
        if not recipe:
            print("Invalid Recipe ID.")
            return
        review_text = input("Enter your review: ")
        while True:
            rating = input("Enter your rating (1–5): ")
            if rating.isdigit() and 1 <= int(rating) <= 5:
                rating = int(rating)
                break
            else:
                print("Enter a valid rating between 1–5.")
        cur.execute("INSERT INTO reviews (recipe_id, username, review_text, rating) VALUES (?, ?, ?, ?)",
                    (recipe_id, username, review_text, rating))
        conn.commit()
        print(f"Thank you {username}! Your review for '{recipe[0]}' has been added.")
    except ValueError:
        print("Invalid Recipe ID.")


def view_all_recipes_with_reviews():
    print("\n--- All Recipes with Reviews ---")
    cur.execute("SELECT recipe_id, recipe_name, ingredients, instructions FROM recipes")
    recipes = cur.fetchall()
    if not recipes:
        print("No recipes found.")
        return
    for recipe_id, name, ingredients, instructions in recipes:
        print(f"\n🍴 Recipe: {name}")
        print(f"   Ingredients: {ingredients}")
        print(f"   Instructions: {instructions}")
        cur.execute("SELECT AVG(rating) FROM reviews WHERE recipe_id=?", (recipe_id,))
        avg_rating = cur.fetchone()[0]
        if avg_rating:
            print(f"   ⭐ Average Rating: {round(avg_rating, 1)}/5")
        else:
            print("   ⭐ No ratings yet")
        cur.execute("SELECT username, review_text, rating FROM reviews WHERE recipe_id=?", (recipe_id,))
        reviews = cur.fetchall()
        if reviews:
            print("   💬 Reviews:")
            for user, text, rating in reviews:
                print(f"      - {user} ({rating}/5): {text}")
        else:
            print("   No reviews yet.")


def recipe_suggestion():
    print("\n--- Recipe Suggestion ---")
    user_ingredients = input("Enter your leftover ingredients (comma separated): ").lower().split(",")
    user_ingredients = [i.strip() for i in user_ingredients]
    cur.execute("SELECT recipe_id, recipe_name, ingredients, instructions FROM recipes")
    recipes_db = cur.fetchall()
    suggested = []
    for rid, recipe, ingredients, instructions in recipes_db:
        ingredients_list = [i.strip() for i in ingredients.split(",")]
        matches = [item for item in user_ingredients if item in ingredients_list]
        if matches:
            suggested.append((rid, recipe, matches, instructions))
    if suggested:
        print("\nBased on your leftovers, you can try these recipes:")
        for idx, (rid, recipe, matches, _) in enumerate(suggested, 1):
            print(f"{idx}. {recipe} (using: {', '.join(matches)})")
    else:
        print("No matching recipes found.")


def admin_menu():
    while True:
        print("\n--- Admin Dashboard ---")
        print("1. View Recipes")
        print("2. Delete Recipe")
        print("3. Manage Reviews")
        print("4. Logout")
        choice = input("Enter your choice: ")

        if choice == "1":
            cur.execute("SELECT * FROM recipes")
            for r in cur.fetchall():
                print(f"{r[0]}. {r[1]} -> {r[2]}")
        elif choice == "2":
            recipe_id = input("Enter Recipe ID to delete: ")
            cur.execute("DELETE FROM recipes WHERE recipe_id=?", (recipe_id,))
            conn.commit()
            print("Recipe deleted successfully.")
        elif choice == "3":
            manage_reviews()
        elif choice == "4":
            print("Admin logged out.")
            break
        else:
            print("Invalid choice!")


def manage_reviews():
    while True:
        print("\n--- Review Management ---")
        print("1. View All Reviews")
        print("2. Delete a Specific Review")
        print("3. Delete All Reviews for a Recipe")
        print("4. Clear All Reviews")
        print("5. Back to Dashboard")
        choice = input("Enter your choice: ")

        if choice == "1":
            cur.execute('''
                SELECT r.review_id, rc.recipe_name, r.username, r.rating, r.review_text
                FROM reviews r
                JOIN recipes rc ON r.recipe_id = rc.recipe_id
            ''')
            reviews = cur.fetchall()
            if reviews:
                print("\nAll Reviews:")
                for r in reviews:
                    print(f"[{r[0]}] {r[1]} - {r[2]} ({r[3]}/5): {r[4]}")
            else:
                print("No reviews found.")
        elif choice == "2":
            rid = input("Enter Review ID to delete: ")
            cur.execute("DELETE FROM reviews WHERE review_id=?", (rid,))
            conn.commit()
            print("Review deleted successfully.")
        elif choice == "3":
            recipe_id = input("Enter Recipe ID to delete all its reviews: ")
            cur.execute("DELETE FROM reviews WHERE recipe_id=?", (recipe_id,))
            conn.commit()
            print("All reviews for the recipe deleted.")
        elif choice == "4":
            confirm = input("Are you sure you want to clear ALL reviews? (y/n): ").lower()
            if confirm == "y":
                cur.execute("DELETE FROM reviews")
                conn.commit()
                print("All reviews cleared!")
        elif choice == "5":
            break
        else:
            print("Invalid choice!")


while True:
    print("\n===== LeftOver Recipe Generator =====")
    print("1. Register")
    print("2. Login")
    print("3. Exit")
    main_choice = input("Select an option: ")

    if main_choice == "1":
        register()
    elif main_choice == "2":
        login()
    elif main_choice == "3":
        print("Thank you for using LeftOver Recipe Generator!")
        break
    else:
        print("Invalid choice!")
