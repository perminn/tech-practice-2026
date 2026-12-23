import io
from datetime import datetime
import tkinter as tk
from PIL import Image, ImageTk
import matplotlib
from matplotlib.figure import Figure

import dataset

df = dataset.df
num_cols = dataset.num_cols
cat_cols = dataset.cat_cols
all_cols = [c for c in df.columns if c != 'Unnamed: 0']

# 29 цветовых схем из методички
cmaps = [
    'viridis', 'plasma', 'inferno', 'magma', 'cividis', 'Greys', 'Purples',
    'Blues', 'Greens', 'Oranges', 'Reds', 'YlOrBr', 'YlOrRd', 'OrRd',
    'PuRd', 'RdPu', 'BuPu', 'GnBu', 'PuBu', 'YlGnBu', 'PuBuGn', 'BuGn',
    'YlGn', 'binary', 'gist_yarg', 'spring', 'summer', 'autumn', 'winter'
]

# стартовые значения: первые две числовые колонки и схема 'RdPu' для буквы П
current_x = num_cols[0]
current_y = num_cols[1]
current_cmap = 'RdPu'

current_img = None
tk_img = None


def draw_graph():
    global current_img, tk_img

    fig = Figure(figsize=(8, 5), dpi=100)
    ax = fig.add_subplot(111)
    cmap = matplotlib.colormaps[current_cmap]

    x_is_num = current_x in num_cols
    y_is_num = current_y in num_cols

    if x_is_num and y_is_num and current_x == current_y:
        # 1. Одна и та же числовая колонка -> гистограмма на 10 отрезков
        data = df[current_x].dropna()
        counts, bins, patches = ax.hist(data, bins=10)
        max_c = max(counts) if len(counts) > 0 and max(counts) > 0 else 1
        for c, p in zip(counts, patches):
            p.set_facecolor(cmap(c / max_c))
        ax.bar_label(patches, fmt='%d')
        ax.set_xlabel(current_x)
        ax.set_ylabel(current_y)

    elif not x_is_num and not y_is_num and current_x == current_y:
        # 2. Одна и та же категориальная колонка -> круговая диаграмма
        vc = df[current_x].value_counts()
        n = max(len(vc) - 1, 1)
        colors = [cmap(i / n) for i in range(len(vc))]
        ax.pie(vc.values, labels=vc.index, colors=colors)
        ax.set_xlabel(current_x)
        ax.set_ylabel(current_y)

    elif not x_is_num:
        # 3. По оси X категориальная, по Y любая другая -> столбчатая диаграмма
        vc = df[current_x].value_counts()
        n = max(len(vc) - 1, 1)
        colors = [cmap(i / n) for i in range(len(vc))]
        ax.bar(vc.index.astype(str), vc.values, color=colors)
        ax.set_xlabel(current_x)
        ax.set_ylabel('N')

    elif x_is_num and not y_is_num:
        # 4. По оси X числовая, по Y категориальная -> коробочная диаграмма (boxplot)
        cats = df[current_y].dropna().unique()
        groups = [df.loc[df[current_y] == cat, current_x].dropna() for cat in cats]
        bp = ax.boxplot(groups, vert=False)
        ax.set_yticklabels(cats)

        # раскрашиваем элементы графика под выбранную цветовую схему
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
        # 5. Две разные числовые колонки -> точечная диаграмма с маркером 'o'
        ax.scatter(df[current_x], df[current_y], marker='o', c=df[current_x], cmap=cmap)
        ax.set_xlabel(current_x)
        ax.set_ylabel(current_y)

    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format='png')
    buf.seek(0)
    current_img = Image.open(buf).copy()
    buf.close()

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


def set_cmap(val):
    global current_cmap
    current_cmap = val
    draw_graph()


def save_graph():
    if current_img is not None:
        filename = datetime.now().strftime('graph%H_%M_%S.png')
        current_img.save(filename)


root = tk.Tk()
root.title('Визуализация данных')

# верхняя панель для выбора цветовой схемы
top_frame = tk.Frame(root)
top_frame.grid(row=0, column=1, sticky='w', padx=5, pady=5)

tk.Label(top_frame, text='cmap:').pack(side='left')
cmap_var = tk.StringVar(value=current_cmap)
cmap_menu = tk.OptionMenu(top_frame, cmap_var, *cmaps, command=set_cmap)
cmap_menu.pack(side='left', padx=5)

# левая панель с кнопками для оси Y
left_frame = tk.Frame(root)
left_frame.grid(row=1, column=0, sticky='ns', padx=5, pady=5)

for col in all_cols:
    btn = tk.Button(left_frame, text=col, width=26, command=lambda c=col: set_y(c))
    btn.pack(fill='x', pady=2)

# область для графика
canvas = tk.Canvas(root, width=800, height=500, bg='white')
canvas.grid(row=1, column=1, padx=5, pady=5)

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
