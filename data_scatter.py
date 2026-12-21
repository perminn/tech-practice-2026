import io
from datetime import datetime
import tkinter as tk
from PIL import Image, ImageTk
from matplotlib.figure import Figure

import dataset

df = dataset.df
num_cols = dataset.num_cols

# по умолчанию для X берем первую числовую колонку, для Y - вторую
current_x = num_cols[0]
current_y = num_cols[1]

# здесь будем хранить текущую картинку графика (для отображения и сохранения)
current_img = None
tk_img = None


def draw_graph():
    global current_img, tk_img

    # строим график через Figure, чтобы pyplot не вешал процесс после закрытия окна
    fig = Figure(figsize=(7, 5), dpi=100)
    ax = fig.add_subplot(111)

    # маркер 'o' (круг) выбран по рекурсивной сумме ID = 3
    ax.scatter(df[current_x], df[current_y], marker='o')
    ax.set_xlabel(current_x)
    ax.set_ylabel(current_y)
    fig.tight_layout()

    # сохраняем график в буфер памяти и открываем через Pillow
    buf = io.BytesIO()
    fig.savefig(buf, format='png')
    buf.seek(0)
    current_img = Image.open(buf).copy()
    buf.close()

    # выводим картинку на Canvas
    tk_img = ImageTk.PhotoImage(current_img)
    canvas.delete('all')
    canvas.create_image(0, 0, anchor='nw', image=tk_img)


def set_x(col):
    global current_x
    current_x = col
    draw_graph()


def set_y(col):
    global current_y
    current_y = col
    draw_graph()


def save_graph():
    if current_img is not None:
        now = datetime.now()
        filename = now.strftime('graph%H_%M_%S.png')
        current_img.save(filename)


root = tk.Tk()
root.title('Точечная диаграмма')

# левая панель с кнопками для оси Y
left_frame = tk.Frame(root)
left_frame.grid(row=0, column=0, sticky='ns', padx=5, pady=5)

for col in num_cols:
    btn = tk.Button(left_frame, text=col, width=26, command=lambda c=col: set_y(c))
    btn.pack(fill='x', pady=2)

# область для самого графика
canvas = tk.Canvas(root, width=700, height=500, bg='white')
canvas.grid(row=0, column=1, padx=5, pady=5)

# кнопка сохранения в левом нижнем углу
save_btn = tk.Button(root, text='Сохранить', command=save_graph)
save_btn.grid(row=1, column=0, sticky='ew', padx=5, pady=5)

# нижняя панель с кнопками для оси X
bottom_frame = tk.Frame(root)
bottom_frame.grid(row=1, column=1, sticky='ew', padx=5, pady=5)

for i, col in enumerate(num_cols):
    btn = tk.Button(bottom_frame, text=col, wraplength=95, command=lambda c=col: set_x(c))
    btn.grid(row=0, column=i, sticky='nsew', padx=1)
    bottom_frame.columnconfigure(i, weight=1)

# рисуем первый график при запуске
draw_graph()

root.mainloop()
