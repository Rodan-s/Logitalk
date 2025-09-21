import customtkinter as ctk
import tkinter as tk
from tkinter import simpledialog, messagebox
import json
import os

SAVE_FILE = "chats.json"

class ChatApp:
    def __init__(self, root):
        # ===================== НАЛАШТУВАННЯ ВІКНА =====================
        self.root = root
        self.root.title("Чати і групи")
        self.root.geometry("900x480")  # ширше для панелі учасників

        # ===================== ЗАВАНТАЖЕННЯ ДАНИХ =====================
        self.chats = self.load_chats()
        self.current_chat = None

        # ===================== ГОЛОВНИЙ КОНТЕЙНЕР =====================
        self.main_frame = ctk.CTkFrame(self.root)
        self.main_frame.pack(fill="both", expand=True)

        # Ліва панель – список чатів
        self.left_frame = ctk.CTkFrame(self.main_frame, width=250)
        self.left_frame.pack(side="left", fill="y")

        # Права панель – активний чат
        self.right_frame = ctk.CTkFrame(self.main_frame)
        self.right_frame.pack(side="right", fill="both", expand=True)

        # Показ списку чатів
        self.show_chat_list()

        # ===================== ПОДІЯ ЗАКРИТТЯ =====================
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # ===================== ЗАВАНТАЖЕННЯ/ЗБЕРЕЖЕННЯ =====================
    def load_chats(self):
        if os.path.exists(SAVE_FILE):
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def save_chats(self):
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(self.chats, f, ensure_ascii=False, indent=2)

    # ===================== СПИСОК ЧАТІВ З КНОПКАМИ =====================
    def show_chat_list(self):
        for widget in self.left_frame.winfo_children():
            widget.destroy()

        for chat_name in self.chats.keys():
            chat_frame = ctk.CTkFrame(self.left_frame)
            chat_frame.pack(fill="x", pady=2, padx=2)

            btn_open = ctk.CTkButton(chat_frame, text=chat_name, anchor="w",
                                     command=lambda c=chat_name: self.open_chat_by_name(c),
                                     fg_color="transparent", hover_color="#1E90FF")
            btn_open.pack(side="left", fill="x", expand=True)

            btn_edit = ctk.CTkButton(chat_frame, text="✏", width=30,
                                     command=lambda c=chat_name: self.edit_chat_by_name(c))
            btn_edit.pack(side="left", padx=2)

            btn_delete = ctk.CTkButton(chat_frame, text="❌", width=30,
                                       command=lambda c=chat_name: self.delete_chat_by_name(c))
            btn_delete.pack(side="left", padx=2)

        btn_frame = ctk.CTkFrame(self.left_frame)
        btn_frame.pack(side="bottom", pady=5)
        ctk.CTkButton(btn_frame, text="➕ Чат", command=self.create_chat, corner_radius=10).pack(side="left", padx=2)
        ctk.CTkButton(btn_frame, text="➕ Група", command=self.create_group, corner_radius=10).pack(side="left", padx=2)

    # ===================== СТВОРЕННЯ ЧАТУ/ГРУПИ =====================
    def create_chat(self):
        name = simpledialog.askstring("Новий чат", "Назва чату:")
        if name:
            chat_name = f"📙 {name}"
            self.chats[chat_name] = {"messages": []}
            self.show_chat_list()
            self.save_chats()

    def create_group(self):
        name = simpledialog.askstring("Нова група", "Назва групи:")
        if name:
            group_name = f"📚 {name}"
            self.chats[group_name] = {"messages": [], "members": []}
            self.show_chat_list()
            self.save_chats()

    # ===================== ВІДКРИТТЯ ЧАТУ =====================
    def open_chat_by_name(self, chat_name):
        self.current_chat = chat_name
        self.show_chat_window()

    # ===================== РЕДАГУВАННЯ ТА ВИДАЛЕННЯ =====================
    def edit_chat_by_name(self, chat_name):
        new_name = simpledialog.askstring("Редагувати чат", "Нова назва:", initialvalue=chat_name)
        if new_name:
            prefix = "📙" if chat_name.startswith("📙") else "📚"
            new_name = f"{prefix} {new_name}"
            self.chats[new_name] = self.chats.pop(chat_name)
            if self.current_chat == chat_name:
                self.current_chat = new_name
            self.show_chat_list()
            self.save_chats()

    def delete_chat_by_name(self, chat_name):
        if messagebox.askyesno("Видалити", f"Видалити {chat_name}?"):
            self.chats.pop(chat_name)
            if self.current_chat == chat_name:
                self.clear_chat_window()
            self.show_chat_list()
            self.save_chats()

    # ===================== ПРАВА ПАНЕЛЬ – ЧАТ =====================
    def show_chat_window(self):
        for widget in self.right_frame.winfo_children():
            widget.destroy()
        if self.current_chat is None:
            return

        chat_data = self.chats[self.current_chat]

        # Якщо старий формат – перетворюємо
        if isinstance(chat_data, list):
            self.chats[self.current_chat] = {"messages": chat_data, "members": []}
            chat_data = self.chats[self.current_chat]

        # ===================== ВЕРХНІЙ ЗАГОЛОВОК =====================
        title_frame = ctk.CTkFrame(self.right_frame)
        title_frame.pack(fill="x")
        ctk.CTkLabel(title_frame, text=self.current_chat, font=("Arial", 14)).pack(side="left", padx=10, pady=5)

        # ===================== ЦЕНТРАЛЬНА ПАНЕЛЬ =====================
        center_frame = ctk.CTkFrame(self.right_frame)
        center_frame.pack(fill="both", expand=True)

        # Панель повідомлень
        msg_frame = ctk.CTkScrollableFrame(center_frame, width=500, height=300)
        msg_frame.pack(side="left", pady=10, padx=5, fill="both", expand=True)

        # ===================== Панель учасників (спочатку прихована) =====================
        self.members_frame = ctk.CTkFrame(center_frame, width=150)
        # панель не показана на старті

        def toggle_members():
            if self.members_frame.winfo_ismapped():
                self.members_frame.pack_forget()  # ховаємо
            else:
                self.members_frame.pack(side="right", fill="y", padx=5)
                # очищаємо, щоб не дублювати елементи
                for w in self.members_frame.winfo_children():
                    w.destroy()
                ctk.CTkLabel(self.members_frame, text="Учасники", font=("Arial", 12)).pack(pady=5)

                self.members_listbox = tk.Listbox(self.members_frame, bg="#2b2b2b", fg="white")
                self.members_listbox.pack(fill="both", expand=True, padx=5, pady=5)

                for member in chat_data.get("members", []):
                    self.members_listbox.insert("end", member)

                # кнопки додати/видалити учасника
                def add_member():
                    name = simpledialog.askstring("Додати учасника", "Ім'я користувача:")
                    if name:
                        chat_data["members"].append(name)
                        self.members_listbox.insert("end", name)
                        self.save_chats()

                def remove_member():
                    selection = self.members_listbox.curselection()
                    if not selection:
                        return
                    member = self.members_listbox.get(selection[0])
                    chat_data["members"].remove(member)
                    self.members_listbox.delete(selection[0])
                    self.save_chats()

                ctk.CTkButton(self.members_frame, text="➕", width=30, command=add_member).pack(pady=2)
                ctk.CTkButton(self.members_frame, text="❌", width=30, command=remove_member).pack(pady=2)

        # Кнопка для показу/сховання панелі учасників
        if self.current_chat.startswith("📚"):
            ctk.CTkButton(title_frame, text="👥 Учасники", command=toggle_members).pack(side="right", padx=5)

        # ===================== ВІДОБРАЖЕННЯ ПОВІДОМЛЕНЬ =====================
        for sender, msg in chat_data.get("messages", []):
            self.add_message_bubble(msg_frame, sender, msg)

        # ===================== ПАНЕЛЬ ВВОДУ =====================
        bottom_frame = ctk.CTkFrame(self.right_frame)
        bottom_frame.pack(side="bottom", fill="x", pady=5)
        entry = ctk.CTkEntry(bottom_frame)
        entry.pack(side="left", padx=5, expand=True, fill="x")

        def send_message():
            msg = entry.get().strip()
            if msg:
                sender_name = "Ви"
                chat_data["messages"].append((sender_name, msg))
                self.add_message_bubble(msg_frame, sender_name, msg)
                entry.delete(0, "end")
                self.save_chats()

        ctk.CTkButton(bottom_frame, text="Відправити", command=send_message).pack(side="right", padx=5)

    # ===================== ДОДАВАННЯ ПОВІДОМЛЕНЬ =====================
    def add_message_bubble(self, frame, sender, msg):
        color = "#228B22" if sender == "Ви" else "#1E90FF"
        anchor = "e" if sender == "Ви" else "w"
        tk.Label(frame, text=sender, fg="lightgray", bg="#2b2b2b", anchor="w").pack(anchor=anchor, padx=10)
        tk.Label(frame, text=msg, bg=color, fg="white",
                 padx=10, pady=5, wraplength=250,
                 justify="left", font=("Arial", 12)).pack(anchor=anchor, pady=2, padx=10)

    # ===================== ОЧИСТКА ПРАВОЇ ПАНЕЛІ =====================
    def clear_chat_window(self):
        for widget in self.right_frame.winfo_children():
            widget.destroy()
        self.current_chat = None

    # ===================== ЗАКРИТТЯ =====================
    def on_close(self):
        self.save_chats()
        self.root.destroy()


# ===================== ТЕМА =====================
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ===================== ЗАПУСК =====================
root = ctk.CTk()
app = ChatApp(root)
root.mainloop()






