# Imports all necessary libraries
import tkinter as tk
from tkinter import ttk, messagebox
import requests
from PIL import Image, ImageTk
from io import BytesIO

# Url for TheMealDB API
BASE_URL = "https://www.themealdb.com/api/json/v1/1/"

# The main application class for the Meal App
class MealApp:
    # This sets up the main window and initializes variables
    def __init__(self, root):
        self.root = root
        self.root.title("Meal Application")
        self.root.geometry("1100x700")
        self.root.configure(bg="#121212")

        self.meals = []
        self.favorites = []
        self.current_meal = None

        self.UI()
        self.Load_categories()

    # This function builds the user interface
    def UI(self):
        self.Title()
        self.Features()
        self.Main_Content()

    # This function displays the Title of the UI
    def Title(self):
        Title = tk.Label(self.root, text="🍽 Meal Application", font=("Segoe UI", 22, "bold"), bg="#121212", fg="#ff9800")
        Title.pack(pady=10)
    
    # This function builds the Bar section of the UI
    def Features(self):
        frame = tk.Frame(self.root, bg="#121212")
        frame.pack(pady=10, padx=15)

        # Configure grid columns for equal spacing
        for i in range(5):
            frame.grid_columnconfigure(i, weight=1)

        # This is the search entry box
        self.search_entry = tk.Entry(frame, width=20, bg="#1e1e1e", fg="white", insertbackground="white", font=("Segoe UI", 11))
        self.search_entry.grid(row=0, column=0, padx=5, pady=2, ipady=5)

        # This binds Enter key to search
        self.search_entry.bind("<Return>", lambda event: self.Search_meal())

        # This is the search button
        self.Button(frame, "Search", self.Search_meal, column=1)

        # This is the Category Dropdown box
        self.catergories = ttk.Combobox(frame, width=20, state="readonly", font=("Segoe UI", 11))
        self.catergories.grid(row=0, column=2, padx=5, pady=2, ipady=3)
        self.catergories.bind("<<ComboboxSelected>>", self.Selected_category)

        # This is the Favorites button and Random Meal button
        self.Button(frame, "Favorites", self.Show_favorites, column=3)
        self.Button(frame, "Random Meal", self.Random_meal, column=4)

    # This function builds the main content area of the UI
    def Main_Content(self):
        Main = tk.Frame(self.root, bg="#121212")
        Main.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # This is the left frame for meal list
        Meals_List = tk.Frame(Main, bg="#121212", bd=2, relief=tk.GROOVE)
        Meals_List.pack(side=tk.LEFT, fill=tk.Y, padx=(0,10), pady=5)

        # This is the Meals label
        Meals_Label = tk.Label(Meals_List,text="Meals",font=("Segoe UI", 14, "bold"),bg="#121212",fg="white")
        Meals_Label.pack(pady=5)

        # This is the Sort Dropdown box
        self.sorter = ttk.Combobox(Meals_List, width=20, state="readonly", font=("Segoe UI", 10), values=["Alphabetical", "Category", "Area"])
        self.sorter.pack(pady=(0,5))
        self.sorter.bind("<<ComboboxSelected>>", self.Meal_sorter)

        # This is the List for displaying meals
        self.meal_list = tk.Listbox(Meals_List, width=32, height=25, font=("Segoe UI", 11), bg="#1e1e1e", fg="white", selectbackground="#ff9800")
        self.meal_list.pack(pady=5)
        self.meal_list.bind("<<ListboxSelect>>", self.Show_meal)

        # This is the right frame for meal details
        Meals_Details = tk.Frame(Main, bg="#121212", bd=2, relief=tk.GROOVE)
        Meals_Details.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10,0), pady=5)

        # This is the label for meal image
        self.meal_image = tk.Label(Meals_Details, bg="#121212", cursor="hand2")
        self.meal_image.pack(pady=(10,5))

        # This is the Add to Favorites button
        self.fav_button = tk.Button(Meals_Details, text="Add to Favorites", command=self.Add_favorites, font=("Segoe UI", 11, "bold"), bg="#ff9800", fg="black", activebackground="#ffb347", padx=10,pady=5, relief=tk.FLAT)
        self.fav_button.pack(pady=(0,10))

        # This is the Text widget for meal details
        self.meal_content = tk.Text(Meals_Details, font=("Segoe UI", 12), bg="#1e1e1e", fg="white", wrap=tk.WORD, padx=10, pady=10)
        self.meal_content.pack(fill=tk.BOTH, expand=True, pady=(0,10), padx=5)

    # This function creates a button with the same style
    def Button(self, parent, text, command, column=None):
        button = tk.Button( parent, text=text, command=command, font=("Segoe UI", 11, "bold"), bg="#ff9800", fg="black", activebackground="#ffb347", padx=10, pady=5, relief=tk.FLAT)
        
        # This places the button in either a grid or pack layout
        if column is not None:
            button.grid(row=0, column=column, padx=6)
        else:
            button.pack(side=tk.LEFT, padx=6)

    # This function gets data from the MealDB API 
    def Gets_data(self, endpoint):
        r = requests.get(BASE_URL + endpoint)
        return r.json() if r.status_code == 200 else None

    # This function loads meal categories into the category dropdown box
    def Load_categories(self):
        data = self.Gets_data("categories.php")
        if data:
            self.catergories["values"] = [c["strCategory"] for c in data["categories"]]

    # This function searches for meals starting with a specific letter
    def Search_meal(self):
        query = self.search_entry.get().strip()

        # Check if input is empty
        if not query:
            messagebox.showinfo("Info", "Please enter a letter or meal name to search.")
            return

        # Search by first letter if input length is 1
        if len(query) == 1:
            letter = query.upper()
            data = self.Gets_data(f"search.php?f={letter}")

            # Handle no results
            if not data or not data.get("meals"):
                messagebox.showinfo(
                    "No Results",
                    "No meals found starting with that letter."
                )
                self.meal_list.delete(0, tk.END)
                self.meals.clear()
                return

        # Search by meal name if input length is more than 1
        else:
            data = self.Gets_data(f"search.php?s={query}")

            # Handle no results
            if not data or not data.get("meals"):
                messagebox.showinfo(
                    "No Results",
                    "No meals found matching that name."
                )
                self.meal_list.delete(0, tk.END)
                self.meals.clear()
                return

       # This sorts meals alphabetically before importing
        sorted_meals = sorted(data["meals"], key=lambda x: x["strMeal"])
        self.Import_meals({"meals": sorted_meals})

    # This function gets and displays a random meal
    def Random_meal(self):
        data = self.Gets_data("random.php")
        self.Import_meals(data)

    # This function handles category selection from the dropdown
    def Selected_category(self, event):
        data = self.Gets_data(f"filter.php?c={self.catergories.get()}")
        self.Import_meals(data, filtered=True)

    # This function imports meals into the meal list
    def Import_meals(self, data, filtered=False):
        self.meal_list.delete(0, tk.END)
        self.meals.clear()

        # Handle no results
        if not data or not data.get("meals"):
            messagebox.showinfo("No Results", "No meals found.")
            return

        # Insert meals into the list
        for meal in data["meals"]:
            self.meal_list.insert(tk.END, meal["strMeal"])
            self.meals.append(meal)

        # Select the first meal by default
        self.meal_list.selection_set(0)
        self.Show_meal()
    
    # This function displays the details of the selected meal
    def Show_meal(self, event=None):

        # Check if a meal is selected
        if not self.meal_list.curselection():
            return

        # Get meal details
        meal_id = self.meals[self.meal_list.curselection()[0]]["idMeal"]
        meal = self.Gets_data(f"lookup.php?i={meal_id}")["meals"][0]
        self.current_meal = meal

        # Check if the meal is already in favorites
        if self.current_meal in self.favorites:
            self.fav_button.config(state=tk.DISABLED, text="Already in Favorites")
        
        # If not in favorites, enable the button
        else:
            self.fav_button.config(state=tk.NORMAL, text="Add to Favorites")

        # Display meal details
        self.meal_content.delete("1.0", tk.END)
        self.meal_content.insert( tk.END, f"{meal['strMeal']}\n" f"Category: {meal['strCategory']} | Area: {meal['strArea']}\n\n" f"Ingredients:\n{self.Ingredients(meal)}" f"Instructions:\n{meal['strInstructions']}\n")

        # Loads and displays meal image
        self.Image(meal["strMealThumb"])

    # This function formats the ingredients for display
    def Ingredients(self, meal):
        
        # Returns a formatted string of ingredients and their measures
        return "\n".join(
            f"- {meal[f'strIngredient{i}']} ({meal[f'strMeasure{i}']})"
            for i in range(1, 21)
            if meal.get(f"strIngredient{i}") and meal[f"strIngredient{i}"].strip()
        ) + "\n\n"

    # This function loads and resizes the meal image
    def Image(self, url):
        img = Image.open(BytesIO(requests.get(url).content))
        img = img.resize((200, 200))
        self.photo = ImageTk.PhotoImage(img)
        self.meal_image.config(image=self.photo)
        self.large_image = img

    # This function shows the favorite meals
    def Show_favorites(self):
        self.meal_list.delete(0, tk.END)
        self.meals = self.favorites.copy()

        # Insert favorite meals into the list
        for meal in self.meals:
            self.meal_list.insert(tk.END, meal["strMeal"])

    # This function adds the current meal to favorites
    def Add_favorites(self):

        # Adds the current meal to favorites if not already present
        if self.current_meal and self.current_meal not in self.favorites:
            self.favorites.append(self.current_meal)
            self.fav_button.config(state=tk.DISABLED, text="Already in Favorites")
            messagebox.showinfo("Saved", "Meal added to favorites!")

    # This function sorts the meals based on the selected option
    def Meal_sorter(self, event=None):
        option = self.sorter.get()

        # This sorts alphabetically
        if option == "Alphabetical":
            self.meals.sort(key=lambda x: x["strMeal"])

        # This sorts by Category
        elif option == "Category":
            self.meals.sort(key=lambda x: x.get("strCategory",""))

        # This sorts by Area/Cuisine
        elif option == "Area":
            self.meals.sort(key=lambda x: x.get("strArea",""))
        self.meal_list.delete(0, tk.END)

        # Re-insert sorted meals into the list
        for meal in self.meals:
            self.meal_list.insert(tk.END, meal["strMeal"])

# This runs the application
if __name__ == "__main__":
    root = tk.Tk()
    MealApp(root)
    root.mainloop()
