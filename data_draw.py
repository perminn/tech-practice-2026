import io
from datetime import datetime
import tkinter as tk
from tkinter import colorchooser
from PIL import Image, ImageTk, ImageDraw
import matplotlib
from matplotlib.figure import Figure

import dataset

df = dataset.df
num_cols = dataset.num_cols
cat_cols = dataset.cat_cols
all_cols = [c for c in df.columns if c != 'Unnamed: 0']

cmaps = [
    'viridis', 'plasma', 'inferno', 'magma', 'cividis', 'Greys', 'Purples',
    'Blues', 'Greens', 'Oranges', 'Reds', 'YlOrBr', 'YlOrRd', 'OrRd',
    'PuRd', 'RdPu', 'BuPu', 'GnBu', 'PuBu', 'YlGnBu', 'PuBuGn', 'BuGn',
    'YlGn', 'binary', 'gist_yarg', 'spring', 'summer', 'autumn', 'winter'
]

current_x = num_cols[0]
current_y = num_cols[1]
current_cmap = 'RdPu'

current_img = None
prev_img = None
tk_img = None

# настройки рисования по умолчанию для ID 70229595: толщина 6, цвет RGB(22, 95, 95)
draw_mode = False
is_mouse_down = False
brush_color = '#165f5f'


def update_canvas():
    global tk_img
    tk_img = ImageTk.PhotoImage(current_img)
    canvas.delete('all')
    canvas.create_image(0, 0, anchor='nw', image=tk_img)


def draw_graph():
    global current_img, prev_img

    fig = Figure(figsize=(8, 5), dpi=100)
    ax = fig.add_subplot(111)
    cmap = matplotlib.colormaps[current_cmap]

    x_is_num = current_x in num_cols
    y_is_num = current_y in num_cols

    if x_is_num and y_is_num and current_x == current_y:
        data = df[current_x].dropna()
        counts, bins, patches = ax.hist(data, bins=10)
        max_c = max(counts) if len(counts) > 0 and max(counts) > 0 else 1
        for c, p in zip(counts, patches):
            p.set_facecolor(cmap(c / max_c))
        ax.bar_label(patches, fmt='%d')
        ax.set_xlabel(current_x)
        ax.set_ylabel(current_y)

    elif not x_is_num and not y_is_num and current_x == current_y:
        vc = df[current_x].value_counts()
        n = max(len(vc) - 1, 1)
        colors = [cmap(i / n) for i in range(len(vc))]
        ax.pie(vc.values, labels=vc.index, colors=colors)
        ax.set_xlabel(current_x)
        ax.set_ylabel(current_y)

    elif not x_is_num:
        vc = df[current_x].value_counts()
        n = max(len(vc) - 1, 1)
        colors = [cmap(i / n) for i in range(len(vc))]
        ax.bar(vc.index.astype(str), vc.values, color=colors)
        ax.set_xlabel(current_x)
        ax.set_ylabel('N')

    elif x_is_num and not y_is_num:
        cats = df[current_y].dropna().unique()
        groups = [df.loc[df[current_y] == cat, current_x].dropna() for cat in cats]
        bp = ax.boxplot(groups, vert=False)
        ax.set_yticklabels(cats)

        for box in bp['boxes']:
            box.set_color(cmap(0.25))
        for median in bp['medians']:
            median.set_color(cmap(0.75))
        for whisker in bp['whiskers']:
            whisker.set_color(cmap(0.25))
        for flier in bp['fliers']:
            flier.set_markerfacecolor(cmap(0.5))
            flier.set_markeredgecolor(cmap(0.5))

        ax.set_xlabel(current_x)
        ax.set_ylabel(current_y)

    else:
        ax.scatter(df[current_x], df[current_y], marker='o', c=df[current_x], cmap=cmap)
        ax.set_xlabel(current_x)
        ax.set_ylabel(current_y)

    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format='png')
    buf.seek(0)
    current_img = Image.open(buf).convert('RGB')
    buf.close()

    # при перерисовке графика историю отмены сбрасываем
    prev_img = None
    update_canvas()


def turn_off_draw():
    global draw_mode, is_mouse_down
    draw_mode = False
    is_mouse_down = False
    draw_btn.config(relief='raised')
    canvas.config(cursor='')


def toggle_draw():
    global draw_mode
    if draw_mode:
        turn_off_draw()
    else:
        draw_mode = True
        draw_btn.config(relief='sunken')
        canvas.config(cursor='pencil')


def choose_color():
    global brush_color
    res = colorchooser.askcolor(color=brush_color)
    if res[1]:
        brush_color = res[1]
        color_btn.config(bg=brush_color)


def paint_square(x, y):
    try:
        size = int(size_var.get())
        if size < 1:
            size = 1
    except ValueError:
        size = 6

    half = size // 2
    draw = ImageDraw.Draw(current_img)
    draw.rectangle([x - half, y - half, x - half + size - 1, y - half + size - 1], fill=brush_color)
    update_canvas()


def on_mouse_down(event):
    global is_mouse_down, prev_img
    if draw_mode and current_img is not None:
        is_mouse_down = True
        # запоминаем картинку до начала новой линии, чтобы сработал Ctrl+Z
        prev_img = current_img.copy()
        paint_square(event.x, event.y)


def on_mouse_move(event):
    if draw_mode and is_mouse_down and current_img is not None:
        paint_square(event.x, event.y)


def on_mouse_up(event):
    global is_mouse_down
    is_mouse_down = False


def on_right_click(event):
    if draw_mode:
        turn_off_draw()


def on_ctrl_key(event):
    global current_img, prev_img
    # keycode 90 нужен, чтобы Ctrl+Z работал и при русской раскладке
    if event.keysym.lower() == 'z' or event.keycode == 90:
        if not is_mouse_down and prev_img is not None:
            current_img = prev_img
            prev_img = None
            update_canvas()


def set_x(col):
    global current_x
    turn_off_draw()
    current_x = col
    draw_graph()


def set_y(col):
    global current_y
    turn_off_draw()
    current_y = col
    draw_graph()


def set_cmap(val):
    global current_cmap
    current_cmap = val
    draw_graph()


def save_graph():
    if current_img is not None:
        filename = datetime.now().strftime('graph%H_%M_%S.png')
        current_img.save(filename)


root = tk.Tk()
root.title('Визуализация и рисование')

# верхняя панель: цветовая схема и инструменты рисования
top_frame = tk.Frame(root)
top_frame.grid(row=0, column=1, sticky='w', padx=5, pady=5)

tk.Label(top_frame, text='cmap:').pack(side='left')
cmap_var = tk.StringVar(value=current_cmap)
cmap_menu = tk.OptionMenu(top_frame, cmap_var, *cmaps, command=set_cmap)
cmap_menu.pack(side='left', padx=(2, 15))

draw_btn = tk.Button(top_frame, text='Рисование', relief='raised', command=toggle_draw)
draw_btn.pack(side='left', padx=5)

tk.Label(top_frame, text='Толщина:').pack(side='left', padx=(10, 2))
size_var = tk.StringVar(value='6')
size_spin = tk.Spinbox(top_frame, from_=1, to=50, width=4, textvariable=size_var)
size_spin.pack(side='left')

tk.Label(top_frame, text='Цвет:').pack(side='left', padx=(10, 2))
color_btn = tk.Button(top_frame, bg=brush_color, width=3, command=choose_color)
color_btn.pack(side='left')

# левая панель с кнопками для оси Y
left_frame = tk.Frame(root)
left_frame.grid(row=1, column=0, sticky='ns', padx=5, pady=5)

for col in all_cols:
    btn = tk.Button(left_frame, text=col, width=26, command=lambda c=col: set_y(c))
    btn.pack(fill='x', pady=2)

# область для графика и рисования
canvas = tk.Canvas(root, width=800, height=500, bg='white')
canvas.grid(row=1, column=1, padx=5, pady=5)

canvas.bind('<ButtonPress-1>', on_mouse_down)
canvas.bind('<B1-Motion>', on_mouse_move)
canvas.bind('<ButtonRelease-1>', on_mouse_up)
root.bind('<Button-3>', on_right_click)
root.bind('<Control-KeyPress>', on_ctrl_key)

# кнопка сохранения
save_btn = tk.Button(root, text='Сохранить', command=save_graph)
save_btn.grid(row=2, column=0, sticky='ew', padx=5, pady=5)

# нижняя панель с кнопками для оси X
bottom_frame = tk.Frame(root)
bottom_frame.grid(row=2, column=1, sticky='ew', padx=5, pady=5)

for i, col in enumerate(all_cols):
    btn = tk.Button(
        bottom_frame,
        text=col,
        wraplength=72,
        font=('Arial', 8),
        command=lambda c=col: set_x(c)
    )
    btn.grid(row=0, column=i, sticky='nsew', padx=1)
    bottom_frame.columnconfigure(i, weight=1)

draw_graph()

root.mainloop()
