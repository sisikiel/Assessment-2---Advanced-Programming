import requests
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk, ImageOps, Image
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

# -------- UI animation --------
def fade_in_widgets(widgets, index=0):
    if index < len(widgets):
        widgets[index].pack(fill="x", pady=8, anchor="center")
        root.after(80, lambda: fade_in_widgets(widgets, index + 1))

# -------- Theme colors --------
CREAM = "#F8EDE3"
BOX   = "#F5E2D4"
RED   = "#7A2E2E"

# -------- App shell --------
root = tk.Tk()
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

tk.Label(sidebar, text="Enter keyword:", bg=RED, fg="white", font=("Georgia", 14)).pack(pady=(15, 4))
entry = ttk.Entry(sidebar, width=22, font=("Georgia", 14))
entry.pack(pady=5)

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

btn_row = tk.Frame(sidebar, bg=RED)
btn_row.pack(pady=25)
ttk.Button(btn_row, text="Search", command=lambda: perform_search()).pack(side="left", padx=6)
ttk.Button(btn_row, text="Random Meal", command=lambda: random_search()).pack(side="left", padx=6)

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

# -------- Meal rendering --------
def display_meal(meal):
    for widget in result_frame.winfo_children():
        widget.destroy()

    if meal is None:
        tk.Label(
            result_frame,
            text="Meal not found.",
            bg=CREAM,
            fg=RED,
            font=("Georgia", 16, "bold")
        ).pack(anchor="center", pady=20)
        return

    fade_group = []
    title = tk.Label(result_frame, text=meal.name, font=("Georgia", 24, "bold"), bg=CREAM, fg=RED)
    fade_group.append(title)
    divider = tk.Label(result_frame, text="——— ✦ ———", font=("Georgia", 14), bg=CREAM, fg=RED)
    fade_group.append(divider)

    img_ing_frame = tk.Frame(result_frame, bg=CREAM)
    fade_group.append(img_ing_frame)

    photo = None
    try:
        if meal.image_url:
            response = requests.get(meal.image_url, timeout=10)
            image = Image.open(io.BytesIO(response.content))
            image = ImageOps.fit(image, (300, 300), Image.LANCZOS)
            photo = ImageTk.PhotoImage(image)
    except Exception:
        photo = None
    if photo is None:
        placeholder = Image.new("RGB", (300, 300), color=(248, 237, 227))
        photo = ImageTk.PhotoImage(placeholder)

    img_label = tk.Label(img_ing_frame, image=photo, bg=CREAM, width=300, height=300)
    img_label.image = photo
    img_label.pack(side="left", padx=20, pady=15)

    ingredients_box = tk.Frame(img_ing_frame, bg=BOX, bd=2, relief="ridge", width=330, height=300)
    ingredients_box.pack_propagate(False)
    ingredients_box.pack(side="left", padx=20, pady=15)

    tk.Label(ingredients_box, text="Ingredients", font=("Georgia", 16, "bold"), bg=BOX, fg=RED).pack(pady=(10, 6))
    ingredients_canvas = tk.Canvas(ingredients_box, bg=BOX, highlightthickness=0)
    ing_scrollbar = ttk.Scrollbar(ingredients_box, orient="vertical", command=ingredients_canvas.yview)
    scrollable_frame = tk.Frame(ingredients_canvas, bg=BOX)
    scrollable_frame.bind("<Configure>", lambda e: ingredients_canvas.configure(scrollregion=ingredients_canvas.bbox("all")))
    ingredients_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    ingredients_canvas.configure(yscrollcommand=ing_scrollbar.set)
    ingredients_canvas.pack(side="left", fill="both", expand=True)
    ing_scrollbar.pack(side="right", fill="y")

    for item in meal.ingredients:
        tk.Label(scrollable_frame, text="• " + item, font=("Garamond", 13), bg=BOX).pack(anchor="w", padx=10, pady=1)

    img_ing_frame.pack(fill="x", padx=10, pady=(10, 20))

    instr_divider = tk.Label(result_frame, text="····························", font=("Georgia", 12), bg=CREAM, fg=RED)
    fade_group.append(instr_divider)

    instructions_box = tk.Frame(result_frame, bg=BOX, bd=2, relief="ridge")
    fade_group.append(instructions_box)

    tk.Label(instructions_box, text="Instructions", font=("Georgia", 16, "bold"), bg=BOX, fg=RED).pack(pady=(10, 6))
    tk.Label(
        instructions_box,
        text=meal.instructions,
        font=("Garamond", 13),
        wraplength=630,
        justify="left",
        bg=BOX
    ).pack(anchor="w", padx=15, pady=(0, 15))

    fade_in_widgets(fade_group)

# -------- Populate right sidebar helper (the lists) --------
def populate_right_sidebar(meals_list):
    recipe_listbox.delete(0, tk.END)
    right_index_to_id.clear()
    if not meals_list:
        recipe_listbox.insert(tk.END, "No recipes found.")
        return
    for idx, m in enumerate(meals_list):
        name = m.get("strMeal", "Unknown")
        meal_id = m.get("idMeal")
        recipe_listbox.insert(tk.END, name)
        right_index_to_id[idx] = meal_id
    recipe_listbox.selection_set(0)
    first_id = right_index_to_id.get(0)
    if first_id:
        meal = fetch_meal_by_id(first_id)
        display_meal(meal)

def clear_right_sidebar():
    recipe_listbox.delete(0, tk.END)
    right_index_to_id.clear()

# -------- Search actions --------
def perform_search():
    text = entry.get().strip()
    mode = search_type.get()

    if not text and mode not in ["Category", "Country"]:
        display_meal(None)
        clear_right_sidebar()
        return

    if mode == "Name":
        clear_right_sidebar()
        display_meal(fetch_meal_by_name(text))
    elif mode == "Ingredient":
        meals_list = fetch_meals_list_by_ingredient(text)
        if meals_list is None:
            display_meal(None)
            populate_right_sidebar([])
            return
        populate_right_sidebar(meals_list)
    elif mode == "Category":
        cat = category_combobox.get().strip() if category_combobox.get() else text
        if not cat:
            display_meal(None)
            clear_right_sidebar()
            return
        meals_list = fetch_meals_list_by_category(cat)
        if meals_list is None:
            display_meal(None)
            populate_right_sidebar([])
            return
        populate_right_sidebar(meals_list)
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
        if meals_list is None:
            display_meal(None)
            populate_right_sidebar([])
            return
        populate_right_sidebar(meals_list)
    else:
        meals_list = fetch_meals_list_by_ingredient(text)
        if meals_list:
            populate_right_sidebar(meals_list)
        else:
            display_meal(None)
            clear_right_sidebar()

def random_search():
    clear_right_sidebar()
    display_meal(fetch_random_meal())

# Start app
root.mainloop()