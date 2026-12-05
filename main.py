"""Точка входа симулятора нейроядра Scarlett."""
import tkinter as tk
from ui.start_menu import StartMenu

if __name__ == "__main__":
    root = tk.Tk()
    StartMenu(root)
    root.mainloop()
