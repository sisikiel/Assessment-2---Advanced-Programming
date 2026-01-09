import requests
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk, ImageOps
import io


# -------- Data model --------
class Meal:
    def __init__(self, name, category, area, instructions, ingredients, image_url):
        self.name = name
        self.category = category
        self.area = area
        self.instructions = instructions
        self.ingredients = ingredients
        self.image_url = image_url

# -------- API helpers (functions) --------
def build_meal_object(meal_data):
    ingredients = []
    for i in range(1, 21):
        ing = meal_data.get(f"strIngredient{i}")
        meas = meal_data.get(f"strMeasure{i}")
        if ing and ing.strip():
            meas = (meas or "").strip()
            ingredients.append(f"{ing.strip()} - {meas}")
    return Meal(
        name=meal_data.get("strMeal", "Unknown meal"),
        category=meal_data.get("strCategory", ""),
        area=meal_data.get("strArea", ""),
        instructions=meal_data.get("strInstructions", ""),
        ingredients=ingredients,
        image_url=meal_data.get("strMealThumb", "")
    )

def fetch_meal_by_name(name):
    url = f"https://www.themealdb.com/api/json/v1/1/search.php?s={name}"
    try:
        data = requests.get(url, timeout=10).json()
    except Exception:
        return None
    meals = data.get("meals")
    if not meals:
        return None
    return build_meal_object(meals[0])

def fetch_meal_by_id(meal_id):
    url = f"https://www.themealdb.com/api/json/v1/1/lookup.php?i={meal_id}"
    try:
        data = requests.get(url, timeout=10).json()
    except Exception:
        return None
    meals = data.get("meals")
    if not meals:
        return None
    return build_meal_object(meals[0])

def fetch_random_meal():
    url = "https://www.themealdb.com/api/json/v1/1/random.php"
    try:
        data = requests.get(url, timeout=10).json()
    except Exception:
        return None
    meals = data.get("meals")
    if not meals:
        return None
    return build_meal_object(meals[0])

# New: fetch a *list* of meals (basic info) by ingredient or category
def fetch_meals_list_by_ingredient(ing):
    url = f"https://www.themealdb.com/api/json/v1/1/filter.php?i={ing}"
    try:
        data = requests.get(url, timeout=10).json()
    except Exception:
        return None
    return data.get("meals")  # list of {idMeal, strMeal, strMealThumb}

def fetch_meals_list_by_category(cat):
    url = f"https://www.themealdb.com/api/json/v1/1/filter.php?c={cat}"
    try:
        data = requests.get(url, timeout=10).json()
    except Exception:
        return None
    return data.get("meals")

# Fetch available categories (list)
_category_cache = None
def fetch_categories():
    global _category_cache
    if _category_cache is not None:
        return _category_cache
    url = "https://www.themealdb.com/api/json/v1/1/list.php?c=list"
    try:
        data = requests.get(url, timeout=10).json()
    except Exception:
        return []
    cats = data.get("meals") or []
    categories = [c.get("strCategory") for c in cats if c.get("strCategory")]
    _category_cache = categories
    return categories

# Fetch available countries (areas)
_country_cache = None
def fetch_countries():
    global _country_cache
    if _country_cache is not None:
        return _country_cache
    url = "https://www.themealdb.com/api/json/v1/1/list.php?a=list"
    try:
        data = requests.get(url, timeout=10).json()
    except Exception:
        return []
    areas = data.get("meals") or []
    countries = [a.get("strArea") for a in areas if a.get("strArea")]
    _country_cache = countries
    return countries



# -------- FOR LOGIC/UTILITY FUNCTIONS -------
# Estimating servings per meal!
def estimate_servings(ingredients):
    count = len(ingredients)

    if count <= 5:
        return "1–2 people"
    elif count <= 9:
        return "2–3 people"
    elif count <= 14:
        return "3–4 people"
    else:
        return "4–6 people"

#for allergen & diet detections! 
ALLERGEN_KEYWORDS = {
    "Dairy": ["milk", "cheese", "butter", "cream", "yogurt"],
    "Nuts": ["peanut", "almond", "cashew", "walnut", "hazelnut"],
    "Gluten": ["wheat", "bread", "pasta", "flour"],
    "Seafood": ["fish", "shrimp", "prawn", "salmon", "tuna"],
    "Eggs": ["egg"],
    "Soy": ["soy", "tofu"]
}

NON_VEG_KEYWORDS = [
    "chicken", "beef", "pork", "lamb", "fish",
    "shrimp", "prawn", "bacon"
]

DAIRY_KEYWORDS = ["milk", "cheese", "butter", "cream", "yogurt", "egg"]

# for search history!
search_history = []  # stores last 5–10 searches
MAX_HISTORY = 5

def update_search_history_display():
    # Clear previous buttons
    for widget in history_frame.winfo_children():
        widget.destroy()

    if search_history:
        # Pack the history frame above the buttons row
        history_frame.pack(fill="x", pady=(0, 10), before=btn_row)
        
        # Create a button for each recent search
        for s in reversed(search_history):
            btn = tk.Button(
                history_frame,
                text=s,
                font=("Georgia", 12),
                bg=current_theme["BOX"],
                fg=current_theme["BOX_TEXT"],
                bd=0,
                relief="flat",
                anchor="w",
                cursor="hand2",
                highlightthickness=0
            )
            btn.pack(fill="x", pady=2, padx=5)

            # Clickable to perform search
            btn.config(command=lambda term=s: perform_search_from_history(term))
    else:
        # Hide the history frame when empty
        history_frame.pack_forget()



def perform_search_from_history(term):
    entry.delete(0, tk.END)
    entry.insert(0, term)
    perform_search()


# -------- UI animation --------
def fade_in_widgets(widgets, index=0):
    if index >= len(widgets):
        return

    widget = widgets[index]

    # SAFETY CHECK
    if not widget.winfo_exists():
        return

    widget.pack(fill="x", pady=8, anchor="center")
    root.after(80, lambda: fade_in_widgets(widgets, index + 1))


CREAM = "#F8EDE3"
BOX   = "#F5E2D4"
RED   = "#7A2E2E"

LIGHT_THEME = {
    "CREAM": "#F8EDE3",
    "BOX": "#F5E2D4",
    "RED": "#7A2E2E",
    "ACCENT": "#7A2E2E",
    "TEXT": "#2B2B2B",
    "BOX_TEXT": "#2B2B2B",
    "SIDEBAR_TEXT": "#FFFFFF",
    "CONTENT_BG": "#F6E6D8",
    "CONTENT_TEXT": "#2B2B2B",
    "CONTENT_TITLE": "#8B2E2E"
}

DARK_THEME = {
    "CREAM": "#1E1E1E",
    "BOX": "#2A2A2A",
    "RED": "#252525",
    "ACCENT": "#C97A7A",
    "TEXT": "#EAEAEA",
    "BOX_TEXT": "#F8EDE3",
    "SIDEBAR_TEXT": "#FFFFFF",
    "CONTENT_BG": "#2F2F2F",
    "CONTENT_TEXT": "#F6E6D8",
    "CONTENT_TITLE": "#C98B8B"
}


# Track content widgets for theme re-apply
def apply_theme(theme):
    global CREAM, BOX, RED, current_theme

    current_theme = theme
    CREAM = theme["CREAM"]
    BOX = theme["BOX"]
    RED = theme["RED"]

    # --- Main containers ---
    root.configure(bg=CREAM)
    sidebar.configure(bg=RED)
    right_sidebar.configure(bg=RED)
    outer_border.configure(bg=RED)
    container.configure(bg=CREAM)
    canvas.configure(bg=CREAM)
    result_frame.configure(bg=CREAM)

    # --- Buttons background frame ---
    # This is the background behind the Search / Random Meal buttons
    if theme == LIGHT_THEME:
        btn_row.config(bg=RED)
    else:  # DARK_THEME
        btn_row.config(bg="#2A2A2A")  # dark frame behind buttons

    # --- Sidebar labels ---
    for widget in sidebar.winfo_children():
        if isinstance(widget, tk.Label):
            widget.configure(bg=RED, fg=theme["SIDEBAR_TEXT"])

    # --- Right sidebar labels ---
    for widget in right_sidebar.winfo_children():
        if isinstance(widget, tk.Label):
            widget.configure(bg=RED, fg=theme["SIDEBAR_TEXT"])

    # --- Recipe listbox ---
    recipe_listbox.configure(
        bg=RED if theme == LIGHT_THEME else "#2A2A2A",
        fg=theme["SIDEBAR_TEXT"],
        selectbackground=BOX,
        selectforeground=theme["TEXT"]
    )

    # --- Update ttk button style ---
    style = ttk.Style()
    style.configure(
        "Sidebar.TButton",
        font=("Georgia", 12, "bold"),
        foreground=theme["SIDEBAR_TEXT"],
        background=theme["RED"] if theme == LIGHT_THEME else "#2A2A2A",
        padding=6
    )

    # --- Welcome screen ---
    if welcome_frame.winfo_exists():
        welcome_frame.config(bg=theme["CREAM"])
        welcome_label.config(bg=theme["CREAM"], fg=theme["ACCENT"])

    # --- Update all content widgets ---
    for w_type, widget in content_widgets:
        if widget.winfo_exists():
            if w_type == "box":
                widget.config(bg=theme["CONTENT_BG"])
            elif w_type == "title":
                widget.config(bg=theme["CONTENT_BG"], fg=theme["CONTENT_TITLE"])
            elif w_type == "text":
                widget.config(bg=theme["CONTENT_BG"], fg=theme["CONTENT_TEXT"])


current_theme = LIGHT_THEME
content_widgets = []
current_meal = None
search_history = []
MAX_HISTORY = 5

# -------- App shell --------
root = tk.Tk()

style = ttk.Style()
style.theme_use('clam')  # allows background changes
style.configure(
    "Sidebar.TButton",
    font=("Georgia", 12),
    foreground=current_theme["TEXT"],
    background=current_theme["BOX"],
    padding=5
)

root.title("Seasavory: Recipe Finder")
root.geometry("1300x660")
root.configure(bg=CREAM)

# Sidebar (left)
sidebar = tk.Frame(root, bg=RED, width=260)
sidebar.pack(side="left", fill="y")

tk.Label(sidebar, text="Seasavory: Recipe Finder", font=("Georgia", 15, "bold"), bg=RED, fg="white").pack(pady=(30, 20))
tk.Label(sidebar, text="Search Type:", bg=RED, fg="white", font=("Georgia", 14)).pack(pady=(10, 4))

search_type = ttk.Combobox(
    sidebar, 
    values=["Name", "Ingredient", "Category", "Country"], 
    state="readonly", 
    width=20, 
    font=("Georgia", 12)
)
search_type.set("Name")
search_type.pack(pady=5)

# Search bar widget
tk.Label(sidebar, text="Enter keyword:", bg=RED, fg="white", font=("Georgia", 14)).pack(pady=(15, 4))
entry = ttk.Entry(sidebar, width=22, font=("Georgia", 14))
entry.pack(pady=5)

# History widgets
tk.Label(sidebar, text="Recent Searches:", bg=RED, fg="white", font=("Georgia", 14)).pack(pady=(15, 4))
history_frame = tk.Frame(sidebar, bg=RED)
history_frame.pack(fill="x", pady=(0, 10))


# Category widgets
category_label = tk.Label(sidebar, text="Select Category:", bg=RED, fg="white", font=("Georgia", 14))
category_combobox = ttk.Combobox(sidebar, values=[], state="readonly", width=20, font=("Georgia", 12))

# Country widgets
country_label = tk.Label(sidebar, text="Select Country:", bg=RED, fg="white", font=("Georgia", 14))
country_combobox = ttk.Combobox(sidebar, values=[], state="readonly", width=20, font=("Georgia", 12))

def on_search_type_change(event=None):
    mode = search_type.get()

    if mode == "Category":
        cats = fetch_categories()
        category_combobox['values'] = cats
        category_combobox.set(cats[0] if cats else "")
        category_label.pack(pady=(10, 2))
        category_combobox.pack(pady=5)
        country_label.pack_forget()
        country_combobox.pack_forget()
    elif mode == "Country":
        countries = fetch_countries()
        country_combobox['values'] = countries
        country_combobox.set(countries[0] if countries else "")
        country_label.pack(pady=(10, 2))
        country_combobox.pack(pady=5)
        category_label.pack_forget()
        category_combobox.pack_forget()
    else:
        category_label.pack_forget()
        category_combobox.pack_forget()
        country_label.pack_forget()
        country_combobox.pack_forget()

search_type.bind("<<ComboboxSelected>>", on_search_type_change)


def toggle_theme():
    global current_theme
    current_theme = DARK_THEME if current_theme == LIGHT_THEME else LIGHT_THEME
    apply_theme(current_theme)
    
    # Update welcome screen colors
    if 'welcome_frame' in globals() and welcome_frame.winfo_exists():
        welcome_frame.config(bg=current_theme["CREAM"])
        welcome_label.config(bg=current_theme["CREAM"], fg=current_theme["ACCENT"])
        
    # Update search buttons to match theme
    style.configure(
        "Sidebar.TButton",
        foreground=current_theme["TEXT"],
        background=current_theme["BOX"]
    )
    # Update category/country labels & combobox background (optional)
    category_label.config(bg=RED, fg="white")
    country_label.config(bg=RED, fg="white")
    
    if current_meal:
        display_meal(current_meal)
    # Update Clear History button colors
    clear_history_btn.config(
        bg=RED if current_theme == LIGHT_THEME else "#2A2A2A",
        fg="white"
    )

    update_search_history_display()

# -------- Right sidebar for recipe list --------
right_sidebar = tk.Frame(root, bg=RED, width=260)
right_sidebar.pack(side="right", fill="y")
right_sidebar.pack_propagate(False) 

tk.Label(right_sidebar, text="Recipes", font=("Georgia", 15, "bold"), bg=RED, fg="white").pack(pady=(30, 8))

right_list_container = tk.Frame(right_sidebar, bg=RED)
right_list_container.pack(fill="both", expand=True, padx=10, pady=(0, 10))

recipe_listbox = tk.Listbox(
    right_list_container,
    font=("Garamond", 12),
    activestyle="none",
    highlightthickness=0,
    bd=0,
    relief="flat",
    selectbackground=BOX,   
    selectforeground="black"
)
recipe_scroll = ttk.Scrollbar(right_list_container, orient="vertical", command=recipe_listbox.yview)
recipe_listbox.configure(yscrollcommand=recipe_scroll.set)
recipe_listbox.config(bg=RED, fg="white")
recipe_listbox.pack(side="left", fill="both", expand=True)
recipe_scroll.pack(side="right", fill="y")

right_index_to_id = {}

def on_right_select(event):
    sel = recipe_listbox.curselection()
    if not sel:
        return
    
    show_skeleton_loading()
    root.update_idletasks()

    idx = sel[0]
    meal_id = right_index_to_id.get(idx)
    if meal_id:
        meal = fetch_meal_by_id(meal_id)
        display_meal(meal)

recipe_listbox.bind("<Double-Button-1>", on_right_select)
recipe_listbox.bind("<<ListboxSelect>>", on_right_select)

# -------- Result panel (center) --------
outer_border = tk.Frame(root, bg=RED, bd=4, relief="ridge")
outer_border.pack(fill="both", expand=True, padx=10, pady=10)

container = tk.Frame(outer_border, bg=CREAM)
container.pack(fill="both", expand=True)

canvas = tk.Canvas(container, bg=CREAM, highlightthickness=0)
canvas.pack(side="left", fill="both", expand=True, padx=(0, 6))

scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
scrollbar.pack(side="right", fill="y")

result_frame = tk.Frame(canvas, bg=CREAM)
window_id = canvas.create_window((0, 0), window=result_frame, anchor="nw")

# -------- Welcome screen when app opens --------
welcome_frame = tk.Frame(result_frame, bg=current_theme["CREAM"])
welcome_label = tk.Label(
    welcome_frame,
    text="👋😃 Welcome to Seasavory!\n\nSearch for meals using the left panel or try a random meal.",
    font=("Georgia", 18, "bold"),
    bg=current_theme["CREAM"],
    fg=current_theme["ACCENT"],
    justify="center",
    wraplength=600
)
welcome_label.pack(expand=True, pady=200)
welcome_frame.pack(fill="both", expand=True)


def _sync_window_width(event=None):
    available = container.winfo_width()
    if available <= 0:
        return
    canvas.itemconfig(window_id, width=available - scrollbar.winfo_width() - 10)
container.bind("<Configure>", _sync_window_width)

def _update_scroll_region(event=None):
    canvas.configure(scrollregion=canvas.bbox("all"))
result_frame.bind("<Configure>", _update_scroll_region)

def _on_mouse_wheel(event):
    delta = int(-1 * (event.delta / 120)) if event.delta else -1
    canvas.yview_scroll(delta, "units")
canvas.bind_all("<MouseWheel>", _on_mouse_wheel)
canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))

def calculate_difficulty(meal):
    score = 0

    # Ingredient complexity
    score += len(meal.ingredients)

    # Instruction complexity
    score += len(meal.instructions.split())

    if score < 120:
        return "Easy", "⭐"
    elif score < 220:
        return "Medium", "⭐⭐"
    else:
        return "Hard", "⭐⭐⭐"

def estimate_time(meal):
    base_time = 10
    ingredient_time = len(meal.ingredients) * 2
    instruction_time = len(meal.instructions.split()) // 30

    total = base_time + ingredient_time + instruction_time
    return f"{total}–{total + 5} mins"

def generate_cooking_tip(meal):
    tips = []

    ingredient_count = len(meal.ingredients)
    instruction_length = len(meal.instructions.split())
    difficulty, _ = calculate_difficulty(meal)

    if ingredient_count > 10:
        tips.append("Prep all ingredients before cooking to stay organized.")

    if instruction_length > 120:
        tips.append("Read the full instructions first before starting.")

    if difficulty == "Hard":
        tips.append("Take your time and cook step-by-step to avoid mistakes.")

    if not tips:
        tips.append("This recipe is straightforward—enjoy the cooking process!")

    return tips[0]  # choose the most relevant tip

def show_skeleton_loading():
    for widget in result_frame.winfo_children():
        widget.destroy()

    skeleton_color = current_theme["CONTENT_BG"]  # always theme-based

    def skeleton_block(width, height, pady=8):
        block = tk.Frame(result_frame, bg=skeleton_color, width=width, height=height)
        block.pack(pady=pady)
        block.pack_propagate(False)

    # Title
    skeleton_block(420, 30, pady=15)

    # Difficulty & time
    skeleton_block(300, 20)
    skeleton_block(250, 18)

    # Image + ingredients row
    row = tk.Frame(result_frame, bg=skeleton_color)  # theme applied
    row.pack(pady=15)

    img = tk.Frame(row, bg=skeleton_color, width=300, height=300)
    img.pack(side="left", padx=20)
    img.pack_propagate(False)

    ing = tk.Frame(row, bg=skeleton_color, width=330, height=300)
    ing.pack(side="left", padx=20)
    ing.pack_propagate(False)

    # Instructions
    skeleton_block(650, 140, pady=20)


def detect_allergens(ingredients):
    found = set()
    lower_ings = " ".join(ingredients).lower()

    for allergen, keywords in ALLERGEN_KEYWORDS.items():
        for word in keywords:
            if word in lower_ings:
                found.add(allergen)
                break

    return sorted(found)


def detect_diet(ingredients):
    lower_ings = " ".join(ingredients).lower()

    for word in NON_VEG_KEYWORDS:
        if word in lower_ings:
            return "Non-Vegetarian"

    for dairy in DAIRY_KEYWORDS:
        if dairy in lower_ings:
            return "Vegetarian"

    return "Vegan"


# -------- Meal rendering --------
def display_meal(meal):
    global content_widgets, current_meal
    current_meal = meal
    content_widgets.clear()

    for widget in result_frame.winfo_children():
        widget.destroy()

    if meal is None:
        not_found_label = tk.Label(
            result_frame,
            text="Meal not found.",
            bg=current_theme["CONTENT_BG"],
            fg=current_theme["CONTENT_TITLE"],  # pink-ish shade in dark mode
            font=("Georgia", 16, "bold")
        )
        not_found_label.pack(anchor="center", pady=20)
        
        # Track for theme updates
        content_widgets.append(("title", not_found_label))
        return


    fade_group = []

    title = tk.Label(
        result_frame,
        text=meal.name,
        font=("Georgia", 22, "bold"),
        bg=current_theme["CREAM"],
        fg=current_theme["ACCENT"]
    )
    fade_group.append(title)

    divider = tk.Label(
        result_frame,
        text="——— ✦ ———",
        font=("Georgia", 14),
        bg=current_theme["CREAM"],
        fg=current_theme["ACCENT"]
    )
    fade_group.append(divider)

    difficulty, stars = calculate_difficulty(meal)

    difficulty_label = tk.Label(
        result_frame,
        text=f"Difficulty: {difficulty}   {stars}",
        font=("Georgia", 14, "bold"),
        bg=current_theme["CREAM"],
        fg=current_theme["ACCENT"]
    )

    fade_group.append(difficulty_label)

    time_label = tk.Label(
        result_frame,
        text=f"Estimated Time: ⏱ {estimate_time(meal)}",
        font=("Georgia", 13),
        bg=current_theme["CREAM"],
        fg=current_theme["TEXT"]
    )

    fade_group.append(time_label)


    allergens = detect_allergens(meal.ingredients)
    diet = detect_diet(meal.ingredients)

    info_box = tk.Frame(
        result_frame,
        bg=current_theme["CONTENT_BG"],
        bd=2,
        relief="ridge"
    )
    info_box.pack(fill="x", padx=20, pady=(10, 5))
    content_widgets.append(("box", info_box))

    diet_label = tk.Label(
        info_box,
        text=f"🥗 Diet Type: {diet}",
        font=("Georgia", 13, "bold"),
        bg=current_theme["CONTENT_BG"],
        fg=current_theme["CONTENT_TITLE"]
    )
    diet_label.pack(anchor="w", padx=12, pady=(8, 4))
    content_widgets.append(("title", diet_label))

    if allergens:
        allergen_text = "⚠ Allergens: " + ", ".join(allergens)
    else:
        allergen_text = "✔ No common allergens detected"

    allergen_label = tk.Label(
        info_box,
        text=allergen_text,
        font=("Garamond", 13),
        bg=current_theme["CONTENT_BG"],
        fg=current_theme["CONTENT_TEXT"]
    )
    allergen_label.pack(anchor="w", padx=12, pady=(0, 10))
    content_widgets.append(("text", allergen_label))

    servings_label = tk.Label(
        result_frame,
        text="🍽 Servings: —",
        font=("Georgia", 12),
        bg=current_theme["CREAM"],
        fg=current_theme["TEXT"]
    )
    servings_label.pack(anchor="w", padx=20, pady=(2, 6))

    servings = estimate_servings(meal.ingredients)
    servings_label.config(text=f"🍽 Servings: {servings}")

    tip_text = generate_cooking_tip(meal)

    tip_label = tk.Label(
        result_frame,
        text=f"💡 Tip: {tip_text}",
        font=("Georgia", 12, "italic"),
        wraplength=700,
        justify="left",
        bg=current_theme["CREAM"],
        fg=current_theme["TEXT"]
    )
    tip_label.pack(anchor="w", padx=20, pady=(0, 15))

    img_ing_frame = tk.Frame(
        result_frame,
        bg=current_theme["CREAM"]
    )
    fade_group.append(img_ing_frame)

    # Image
    try:
        response = requests.get(meal.image_url, timeout=10)
        image = Image.open(io.BytesIO(response.content))
        image = ImageOps.fit(image, (300, 300), Image.LANCZOS)
        photo = ImageTk.PhotoImage(image)
    except Exception:
        image = Image.new("RGB", (300, 300), color=(248, 237, 227))
        photo = ImageTk.PhotoImage(image)

    img_label = tk.Label(
        img_ing_frame,
        image=photo,
        bg=current_theme["CREAM"],
        width=300,
        height=300
    )
    img_label.image = photo
    img_label.pack(side="left", padx=20, pady=15)

    # INGREDIENTS BOX
    ingredients_box = tk.Frame(
        img_ing_frame,
        bg=current_theme["CONTENT_BG"],
        bd=2,
        relief="ridge",
        width=330,
        height=300
    )
    ingredients_box.pack_propagate(False)
    ingredients_box.pack(side="left", padx=20, pady=15)
    content_widgets.append(("box", ingredients_box))

    ing_title = tk.Label(
        ingredients_box,
        text="Ingredients",
        font=("Georgia", 16, "bold"),
        bg=current_theme["CONTENT_BG"],
        fg=current_theme["CONTENT_TITLE"]
    )
    ing_title.pack(pady=(10, 6))
    content_widgets.append(("title", ing_title))

    ingredients_canvas = tk.Canvas(
        ingredients_box,
        bg=current_theme["CONTENT_BG"],
        highlightthickness=0
    )
    ing_scrollbar = ttk.Scrollbar(
        ingredients_box,
        orient="vertical",
        command=ingredients_canvas.yview
    )
    scrollable_frame = tk.Frame(
        ingredients_canvas,
        bg=current_theme["CONTENT_BG"]
    )

    scrollable_frame.bind(
        "<Configure>",
        lambda e: ingredients_canvas.configure(
            scrollregion=ingredients_canvas.bbox("all")
        )
    )

    ingredients_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    ingredients_canvas.configure(yscrollcommand=ing_scrollbar.set)
    ingredients_canvas.pack(side="left", fill="both", expand=True)
    ing_scrollbar.pack(side="right", fill="y")

    for item in meal.ingredients:
        lbl = tk.Label(
            scrollable_frame,
            text="• " + item,
            font=("Garamond", 13),
            bg=current_theme["CONTENT_BG"],
            fg=current_theme["CONTENT_TEXT"]
        )
        lbl.pack(anchor="w", padx=10, pady=1)
        content_widgets.append(("text", lbl))

    img_ing_frame.pack(fill="x", padx=10, pady=(10, 20))

    instr_divider = tk.Label(
        result_frame,
        text="····························",
        font=("Georgia", 12),
        bg=current_theme["CREAM"],
        fg=current_theme["ACCENT"]
    )
    fade_group.append(instr_divider)

    # INSTRUCTIONS BOX
    instructions_box = tk.Frame(
        result_frame,
        bg=current_theme["CONTENT_BG"],
        bd=2,
        relief="ridge"
    )
    fade_group.append(instructions_box)
    content_widgets.append(("box", instructions_box))

    instr_title = tk.Label(
        instructions_box,
        text="Instructions",
        font=("Georgia", 16, "bold"),
        bg=current_theme["CONTENT_BG"],
        fg=current_theme["CONTENT_TITLE"]
    )
    instr_title.pack(pady=(10, 6))
    content_widgets.append(("title", instr_title))

    instr_text = tk.Label(
        instructions_box,
        text=meal.instructions,
        font=("Garamond", 13),
        wraplength=630,
        justify="left",
        bg=current_theme["CONTENT_BG"],
        fg=current_theme["CONTENT_TEXT"]
    )
    instr_text.pack(anchor="w", padx=15, pady=(0, 15))
    content_widgets.append(("text", instr_text))

    fade_in_widgets(fade_group)

# -------- Right sidebar theme --------
# Default colors (light theme)
right_bg = "white"
right_fg = "black"
right_select_bg = "#cce6ff"
right_select_fg = "black"

def update_right_sidebar_theme(dark_mode=False):
    """Update the Listbox colors based on dark_mode toggle."""
    global right_bg, right_fg, right_select_bg, right_select_fg
    if dark_mode:
        right_bg = "#2b2b2b"
        right_fg = "white"
        right_select_bg = "#4a90e2"
        right_select_fg = "white"
    else:
        right_bg = "white"
        right_fg = "black"
        right_select_bg = "#cce6ff"
        right_select_fg = "black"

    recipe_listbox.config(
        bg=right_bg,
        fg=right_fg,
        selectbackground=right_select_bg,
        selectforeground=right_select_fg,
    )

# -------- Clear right sidebar helper --------
def clear_right_sidebar():
    """Clears all entries from the right sidebar Listbox."""
    recipe_listbox.delete(0, tk.END)
    right_index_to_id.clear()

# -------- Populate right sidebar helper --------
def populate_right_sidebar(meals_list, auto_display=True):
    """
    Populate the right sidebar Listbox with meals.
    If auto_display=True, the first meal will be shown automatically.
    """
    clear_right_sidebar()
    if not meals_list:
        recipe_listbox.insert(tk.END, "No recipes found.")
        return

    for idx, m in enumerate(meals_list):
        name = m.get("strMeal", "Unknown")
        meal_id = m.get("idMeal")
        recipe_listbox.insert(tk.END, name)
        right_index_to_id[idx] = meal_id

    if auto_display and right_index_to_id:
        # Select first item only on initial load
        recipe_listbox.selection_clear(0, tk.END)
        recipe_listbox.selection_set(0)
        first_id = right_index_to_id.get(0)
        if first_id:
            meal = fetch_meal_by_id(first_id)
            display_meal(meal)

# -------- Search actions --------
def perform_search():
    text = entry.get().strip()
    mode = search_type.get()
    
    # Show skeleton first
    show_skeleton_loading()
    root.update_idletasks()

    if not text and mode not in ["Category", "Country"]:
        display_meal(None)
        clear_right_sidebar()
        return

    if mode == "Name":
        clear_right_sidebar()
        display_meal(fetch_meal_by_name(text))

    elif mode == "Ingredient":
        meals_list = fetch_meals_list_by_ingredient(text)
        if meals_list:
            populate_right_sidebar(meals_list, auto_display=True)
        else:
            display_meal(None)
            populate_right_sidebar([])

    elif mode == "Category":
        cat = category_combobox.get().strip() if category_combobox.get() else text
        if not cat:
            display_meal(None)
            clear_right_sidebar()
            return
        meals_list = fetch_meals_list_by_category(cat)
        if meals_list:
            populate_right_sidebar(meals_list, auto_display=True)
        else:
            display_meal(None)
            populate_right_sidebar([])

    elif mode == "Country":
        country = country_combobox.get().strip()
        if not country:
            display_meal(None)
            clear_right_sidebar()
            return
        url = f"https://www.themealdb.com/api/json/v1/1/filter.php?a={country}"
        try:
            data = requests.get(url, timeout=10).json()
            meals_list = data.get("meals")
        except Exception:
            meals_list = None
        if meals_list:
            populate_right_sidebar(meals_list, auto_display=True)
        else:
            display_meal(None)
            populate_right_sidebar([])

    else:
        meals_list = fetch_meals_list_by_ingredient(text)
        if meals_list:
            populate_right_sidebar(meals_list, auto_display=True)
        else:
            display_meal(None)
            clear_right_sidebar()

    # Update search history
    if mode in ["Name", "Ingredient", "Category", "Country"]:
        term = entry.get().strip() if mode in ["Name", "Ingredient"] else \
            category_combobox.get().strip() if mode == "Category" else \
            country_combobox.get().strip()
        if term:
            if term in search_history:
                search_history.remove(term)  # move to front
            search_history.append(term)
            if len(search_history) > MAX_HISTORY:
                search_history.pop(0)
            update_search_history_display()


def random_search():
    clear_right_sidebar()

    # Show skeleton with correct theme
    show_skeleton_loading()
    root.update_idletasks()

    meal = fetch_random_meal()
    display_meal(meal)

# ----------------- Buttons row -----------------
btn_row = tk.Frame(sidebar, bg=RED)  # initial light mode bg behind buttons
btn_row.pack(pady=25)

search_btn = ttk.Button(
    btn_row,
    text="Search",
    command=perform_search,
    style="Sidebar.TButton"
)
search_btn.pack(side="left", padx=6)

random_btn = ttk.Button(
    btn_row,
    text="Random Meal",
    command=random_search,
    style="Sidebar.TButton"
)
random_btn.pack(side="left", padx=6)

tk.Button(
    sidebar,
    text="🌙 Toggle Dark / Light",
    command=toggle_theme
).pack(pady=(10, 0))

def clear_search_history():
    search_history.clear()
    update_search_history_display()


clear_history_btn = tk.Button(
    sidebar,
    text="🗑 Clear History",
    command=clear_search_history,
    bg=RED,
    fg="white",
    font=("Georgia", 12),
    bd=0,
    relief="flat",
    cursor="hand2"
)
clear_history_btn.pack(pady=(2, 10))


# Start app
if __name__ == "__main__":
    root.mainloop()
