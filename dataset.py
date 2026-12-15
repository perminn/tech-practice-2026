import io
import pandas as pd

# загружаем датасет сразу при импорте модуля
df = pd.read_csv('dataset.csv')

# разделяем колонки на числовые и категориальные (Unnamed: 0 пропускаем, это просто индекс)
num_cols = [
    'inter_api_access_duration(sec)',
    'api_access_uniqueness',
    'sequence_length(count)',
    'vsession_duration(min)',
    'num_sessions',
    'num_users',
    'num_unique_apis'
]

cat_cols = ['ip_type', 'source', 'classification']


def make_report():
    # собираем весь вывод в буфер, чтобы потом и в консоль, и в файл записать
    buf = io.StringIO()

    buf.write(str(df.shape) + '\n')
    df.info(buf=buf)
    buf.write('\n')
    buf.write(df.isnull().sum().to_string() + '\n\n')

    # статистика по счётным колонкам
    buf.write('Колонка\tсреднее\tмедиана\tотклонение\n')
    for col in num_cols:
        m = df[col].mean()
        med = df[col].median()
        s = df[col].std()
        buf.write(f'{col}\t{m:.2f};\t{med:.2f};\t{s:.2f}\n')
    buf.write('\n')

    # частоты по категориальным
    for col in cat_cols:
        buf.write(str(df[col].value_counts()) + '\n\n')

    return buf.getvalue()


# при импорте в другие модули ничего не выводим
if __name__ == '__main__':
    res = make_report()
    print(res)
    with open('report.txt', 'w', encoding='utf-8') as f:
        f.write(res)