import csv
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

# ==================== CLASS DEFINITIONS ====================

class Book:
    def __init__(self, book_author, title, book_id, copies):
        self.book_author = book_author
        self.title = title
        self.book_id = book_id
        self.copies = int(copies)

    def book_data(self):
        return [self.book_author, self.title, self.book_id, self.copies]


class Student_deets:
    def __init__(self, student_id, student_name):
        self.student_id = student_id
        self.student_name = student_name
        self.borrowed_books = []

    def add_borrowed_book(self, book_id):
        self.borrowed_books.append(book_id)

    def remove_borrow_book(self, book_id):
        if book_id in self.borrowed_books:
            self.borrowed_books.remove(book_id)

    def student_data(self):
        return [self.student_id, self.student_name, ",".join(self.borrowed_books)]

    def eligible_for_borrowing(self):
        return len(self.borrowed_books) < 3


class Librarian:
    def __init__(self):
        self.books = []
        self.students = []
        self.logs = []
        self.load_data()

    def load_data(self):
        # Load books
        try:
            with open('books.csv', mode='r') as file:
                reader = csv.reader(file)
                next(reader)
                for row in reader:
                    if row:
                        book = Book(row[0], row[1], row[2], row[3])
                        self.books.append(book)
        except FileNotFoundError:
            print("Warning: 'books.csv' not found.")

        # Load students
        try:
            with open('students.csv', mode='r') as file:
                reader = csv.reader(file)
                next(reader)
                for row in reader:
                    if row:
                        student = Student_deets(row[0], row[1])
                        if row[2]:
                            student.borrowed_books = row[2].split(',')
                        self.students.append(student)
        except FileNotFoundError:
            print("Warning: 'students.csv' not found.")

        # Load logs
        try:
            with open('logs.csv', mode='r') as file:
                reader = csv.reader(file)
                for row in reader:
                    if row:
                        self.logs.append(row)
        except FileNotFoundError:
            print("Warning: 'logs.csv' not found.")

    def save_data(self):
        # Save books
        with open('books.csv', mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['book_author', 'title', 'book_id', 'copies'])
            for book in self.books:
                writer.writerow(book.book_data())

        # Save students
        with open('students.csv', mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['student_id', 'student_name', 'borrowed_books'])
            for student in self.students:
                writer.writerow(student.student_data())

    def find_book(self, book_id):
        for book in self.books:
            if book.book_id == book_id:
                return book
        return None

    def find_student(self, student_id):
        for student in self.students:
            if student.student_id == student_id:
                return student
        return None

    def add_book(self, book_author, title, book_id, copies):
        # Check if book_id already exists
        if self.find_book(book_id):
            return False, f"Book ID '{book_id}' already exists."
        new_book = Book(book_author, title, book_id, copies)
        self.books.append(new_book)
        self.save_data()
        return True, f"Book '{title}' added successfully."

    def add_student(self, student_id, student_name):
        # Check if student_id already exists
        if self.find_student(student_id):
            return False, f"Student ID '{student_id}' already exists."
        new_student = Student_deets(student_id, student_name)
        self.students.append(new_student)
        self.save_data()
        return True, f"Student '{student_name}' added successfully."

    def log_action(self, student_id, book_id, action):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open('logs.csv', mode='a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([timestamp, student_id, book_id, action])

    def borrow_book(self, student_id, book_id):
        student = self.find_student(student_id)
        book = self.find_book(book_id)

        if not student:
            return False, f"Student ID {student_id} not found."
        if not book:
            return False, f"Book ID {book_id} not found."
        if not student.eligible_for_borrowing():
            return False, f"{student.student_name} has already borrowed 3 books."
        if book.copies <= 0:
            return False, f"No copies of '{book.title}' available."
        if book_id in student.borrowed_books:
            return False, f"{student.student_name} already has this book."

        book.copies -= 1
        student.add_borrowed_book(book_id)
        self.log_action(student_id, book_id, "BORROW")
        self.save_data()
        return True, f"{student.student_name} borrowed '{book.title}'."

    def return_book(self, student_id, book_id):
        student = self.find_student(student_id)
        book = self.find_book(book_id)

        if not student:
            return False, f"Student ID {student_id} not found."
        if not book:
            return False, f"Book ID {book_id} not found."
        if book_id not in student.borrowed_books:
            return False, f"{student.student_name} does not have this book."

        book.copies += 1
        student.remove_borrow_book(book_id)
        self.log_action(student_id, book_id, "RETURN")
        self.save_data()
        return True, f"{student.student_name} returned '{book.title}'."


# ==================== GUI APPLICATION ====================

class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System")
        self.root.geometry("900x700")
        self.root.resizable(True, True)

        self.librarian = Librarian()

        # Notebook (tabs)
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=5, pady=5)

        # Tabs
        self.books_tab = ttk.Frame(self.notebook)
        self.students_tab = ttk.Frame(self.notebook)
        self.borrow_tab = ttk.Frame(self.notebook)
        self.return_tab = ttk.Frame(self.notebook)
        self.logs_tab = ttk.Frame(self.notebook)
        self.add_book_tab = ttk.Frame(self.notebook)
        self.add_student_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.books_tab, text="Books")
        self.notebook.add(self.students_tab, text="Students")
        self.notebook.add(self.borrow_tab, text="Borrow")
        self.notebook.add(self.return_tab, text="Return")
        self.notebook.add(self.logs_tab, text="Logs")
        self.notebook.add(self.add_book_tab, text="Add Book")
        self.notebook.add(self.add_student_tab, text="Add Student")

        self.setup_books_tab()
        self.setup_students_tab()
        self.setup_borrow_tab()
        self.setup_return_tab()
        self.setup_logs_tab()
        self.setup_add_book_tab()
        self.setup_add_student_tab()

        self.refresh_books()
        self.refresh_students()
        self.refresh_logs()

    def setup_books_tab(self):
        columns = ('ID', 'Title', 'Author', 'Copies')
        self.books_tree = ttk.Treeview(self.books_tab, columns=columns, show='headings')
        for col in columns:
            self.books_tree.heading(col, text=col)
            self.books_tree.column(col, width=150)
        self.books_tree.pack(fill='both', expand=True, padx=5, pady=5)

        btn_refresh = ttk.Button(self.books_tab, text="Refresh", command=self.refresh_books)
        btn_refresh.pack(pady=5)

    def setup_students_tab(self):
        columns = ('ID', 'Name', 'Borrowed Books')
        self.students_tree = ttk.Treeview(self.students_tab, columns=columns, show='headings')
        for col in columns:
            self.students_tree.heading(col, text=col)
            self.students_tree.column(col, width=200)
        self.students_tree.pack(fill='both', expand=True, padx=5, pady=5)

        btn_refresh = ttk.Button(self.students_tab, text="Refresh", command=self.refresh_students)
        btn_refresh.pack(pady=5)

    def setup_borrow_tab(self):
        frame = ttk.Frame(self.borrow_tab, padding=20)
        frame.pack(fill='both', expand=True)

        ttk.Label(frame, text="Borrow a Book", font=('Arial', 14)).pack(pady=10)

        ttk.Label(frame, text="Student ID:").pack(anchor='w')
        self.borrow_student_id = ttk.Entry(frame, width=30)
        self.borrow_student_id.pack(pady=5)

        ttk.Label(frame, text="Book ID:").pack(anchor='w')
        self.borrow_book_id = ttk.Entry(frame, width=30)
        self.borrow_book_id.pack(pady=5)

        btn_borrow = ttk.Button(frame, text="Borrow", command=self.borrow_action)
        btn_borrow.pack(pady=10)

        self.borrow_status = ttk.Label(frame, text="", foreground="blue")
        self.borrow_status.pack()

    def setup_return_tab(self):
        frame = ttk.Frame(self.return_tab, padding=20)
        frame.pack(fill='both', expand=True)

        ttk.Label(frame, text="Return a Book", font=('Arial', 14)).pack(pady=10)

        ttk.Label(frame, text="Student ID:").pack(anchor='w')
        self.return_student_id = ttk.Entry(frame, width=30)
        self.return_student_id.pack(pady=5)

        ttk.Label(frame, text="Book ID:").pack(anchor='w')
        self.return_book_id = ttk.Entry(frame, width=30)
        self.return_book_id.pack(pady=5)

        btn_return = ttk.Button(frame, text="Return", command=self.return_action)
        btn_return.pack(pady=10)

        self.return_status = ttk.Label(frame, text="", foreground="blue")
        self.return_status.pack()

    def setup_logs_tab(self):
        columns = ('Timestamp', 'Student ID', 'Book ID', 'Action')
        self.logs_tree = ttk.Treeview(self.logs_tab, columns=columns, show='headings')
        for col in columns:
            self.logs_tree.heading(col, text=col)
            self.logs_tree.column(col, width=160)
        self.logs_tree.pack(fill='both', expand=True, padx=5, pady=5)

        btn_refresh = ttk.Button(self.logs_tab, text="Refresh", command=self.refresh_logs)
        btn_refresh.pack(pady=5)

    def setup_add_book_tab(self):
        frame = ttk.Frame(self.add_book_tab, padding=20)
        frame.pack(fill='both', expand=True)

        ttk.Label(frame, text="Add a New Book", font=('Arial', 14)).pack(pady=10)

        # Author
        ttk.Label(frame, text="Author:").pack(anchor='w')
        self.book_author_entry = ttk.Entry(frame, width=40)
        self.book_author_entry.pack(pady=5)

        # Title
        ttk.Label(frame, text="Title:").pack(anchor='w')
        self.book_title_entry = ttk.Entry(frame, width=40)
        self.book_title_entry.pack(pady=5)

        # Book ID
        ttk.Label(frame, text="Book ID (e.g., B006):").pack(anchor='w')
        self.new_book_id_entry = ttk.Entry(frame, width=20)
        self.new_book_id_entry.pack(pady=5)

        # Copies
        ttk.Label(frame, text="Number of Copies:").pack(anchor='w')
        self.book_copies_entry = ttk.Entry(frame, width=10)
        self.book_copies_entry.pack(pady=5)

        btn_add = ttk.Button(frame, text="Add Book", command=self.add_book_action)
        btn_add.pack(pady=15)

        self.add_book_status = ttk.Label(frame, text="", foreground="blue")
        self.add_book_status.pack()

    def setup_add_student_tab(self):
        frame = ttk.Frame(self.add_student_tab, padding=20)
        frame.pack(fill='both', expand=True)

        ttk.Label(frame, text="Add a New Student", font=('Arial', 14)).pack(pady=10)

        # Student ID
        ttk.Label(frame, text="Student ID (e.g., S004):").pack(anchor='w')
        self.new_student_id_entry = ttk.Entry(frame, width=20)
        self.new_student_id_entry.pack(pady=5)

        # Student Name
        ttk.Label(frame, text="Full Name:").pack(anchor='w')
        self.student_name_entry = ttk.Entry(frame, width=40)
        self.student_name_entry.pack(pady=5)

        btn_add = ttk.Button(frame, text="Add Student", command=self.add_student_action)
        btn_add.pack(pady=15)

        self.add_student_status = ttk.Label(frame, text="", foreground="blue")
        self.add_student_status.pack()

    def refresh_books(self):
        for item in self.books_tree.get_children():
            self.books_tree.delete(item)
        for book in self.librarian.books:
            self.books_tree.insert('', 'end', values=(book.book_id, book.title, book.book_author, book.copies))

    def refresh_students(self):
        for item in self.students_tree.get_children():
            self.students_tree.delete(item)
        for student in self.librarian.students:
            borrowed = ", ".join(student.borrowed_books) if student.borrowed_books else "None"
            self.students_tree.insert('', 'end', values=(student.student_id, student.student_name, borrowed))

    def refresh_logs(self):
        for item in self.logs_tree.get_children():
            self.logs_tree.delete(item)
        for log in self.librarian.logs:
            if len(log) >= 4:
                self.logs_tree.insert('', 'end', values=(log[0], log[1], log[2], log[3]))

    def add_book_action(self):
        author = self.book_author_entry.get().strip()
        title = self.book_title_entry.get().strip()
        book_id = self.new_book_id_entry.get().strip()
        copies_str = self.book_copies_entry.get().strip()

        if not all([author, title, book_id, copies_str]):
            messagebox.showerror("Error", "All fields are required.")
            return

        try:
            copies = int(copies_str)
            if copies < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Copies must be a non-negative integer.")
            return

        success, msg = self.librarian.add_book(author, title, book_id, copies)
        if success:
            self.add_book_status.config(text=msg, foreground="green")
            # Clear entries
            self.book_author_entry.delete(0, tk.END)
            self.book_title_entry.delete(0, tk.END)
            self.new_book_id_entry.delete(0, tk.END)
            self.book_copies_entry.delete(0, tk.END)
            self.refresh_books()
        else:
            self.add_book_status.config(text=msg, foreground="red")

    def add_student_action(self):
        student_id = self.new_student_id_entry.get().strip()
        name = self.student_name_entry.get().strip()

        if not student_id or not name:
            messagebox.showerror("Error", "Both fields are required.")
            return

        success, msg = self.librarian.add_student(student_id, name)
        if success:
            self.add_student_status.config(text=msg, foreground="green")
            # Clear entries
            self.new_student_id_entry.delete(0, tk.END)
            self.student_name_entry.delete(0, tk.END)
            self.refresh_students()
        else:
            self.add_student_status.config(text=msg, foreground="red")

    def borrow_action(self):
        student_id = self.borrow_student_id.get().strip()
        book_id = self.borrow_book_id.get().strip()
        if not student_id or not book_id:
            messagebox.showerror("Error", "Please enter both Student ID and Book ID.")
            return

        success, msg = self.librarian.borrow_book(student_id, book_id)
        if success:
            self.borrow_status.config(text=msg, foreground="green")
            self.refresh_books()
            self.refresh_students()
            self.refresh_logs()
        else:
            self.borrow_status.config(text=msg, foreground="red")

    def return_action(self):
        student_id = self.return_student_id.get().strip()
        book_id = self.return_book_id.get().strip()
        if not student_id or not book_id:
            messagebox.showerror("Error", "Please enter both Student ID and Book ID.")
            return

        success, msg = self.librarian.return_book(student_id, book_id)
        if success:
            self.return_status.config(text=msg, foreground="green")
            self.refresh_books()
            self.refresh_students()
            self.refresh_logs()
        else:
            self.return_status.config(text=msg, foreground="red")


# ==================== RUN APPLICATION ====================

if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryApp(root)
    root.mainloop()