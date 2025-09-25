import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import datetime
import os


class SoftwarePricingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Расчет ценообразования программного продукта")
        self.root.geometry("1200x800")

        # Переменные для хранения данных
        self.variables = {}
        self.results = {}
        self.calculation_performed = False  # Флаг выполнения расчета

        # Создание интерфейса
        self.create_interface()

    def create_interface(self):
        # Основной фрейм с прокруткой
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Фрейм для ввода данных
        input_frame = ttk.LabelFrame(main_frame, text="Исходные данные")
        input_frame.pack(fill=tk.X, padx=5, pady=5)

        # Поля для ввода данных
        fields = [
            ("Tразр (дни разработки)", "Tразр", 150),
            ("Отр (руб/день)", "Отр", 500),
            ("Кд (коэффициент доп. зарплаты)", "Кд", 1.12),
            ("П (% накладных расходов)", "П", 59),
            ("Мп (кВт потребляемой мощности)", "Мп", 0.6),
            ("Цэ (руб за кВт*ч)", "Цэ", 2.7),
            ("ЗПо (руб/месяц обслуживающего персонала)", "ЗПо", 11000),
            ("Эо (количество обслуживаемых компьютеров)", "Эо", 2),
            ("С (руб балансовая стоимость компьютера)", "С", 18000),
            ("Ткод (дни кодирования)", "Ткод", 70),
            ("Тотл (дни отладки)", "Тотл", 55),
            ("Р (% рентабельности)", "Р", 23),
            ("Н (% НДС)", "Н", 13),
            ("N (количество экземпляров)", "N", 34),
            ("Пд (% дополнительной прибыли)", "Пд", 15)
        ]

        # Создание полей ввода
        for i, (label, key, default) in enumerate(fields):
            row = i // 2
            col = (i % 2) * 2

            ttk.Label(input_frame, text=label).grid(row=row, column=col, sticky=tk.W, padx=5, pady=2)
            self.variables[key] = tk.StringVar(value=str(default))
            entry = ttk.Entry(input_frame, textvariable=self.variables[key], width=15)
            entry.grid(row=row, column=col + 1, sticky=tk.W, padx=5, pady=2)

        # Фрейм для кнопок
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(button_frame, text="Рассчитать", command=self.calculate).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Очистить", command=self.clear).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Сохранить", command=self.save).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Загрузить", command=self.load).pack(side=tk.LEFT, padx=5)

        # Фрейм для результатов
        results_frame = ttk.LabelFrame(main_frame, text="Результаты расчета")
        results_frame.pack(fill=tk.X, padx=5, pady=5)

        # Поля для отображения результатов
        result_fields = [
            ("Затраты на разработку (руб):", "Зрп"),
            ("Цена ПО (руб):", "Ц"),
            ("Нижний предел цены (руб):", "Цнп"),
            ("Договорная цена (руб):", "Цдог")
        ]

        for i, (label, key) in enumerate(result_fields):
            ttk.Label(results_frame, text=label).grid(row=i, column=0, sticky=tk.W, padx=5, pady=2)
            self.results[key] = tk.StringVar(value="0.00")
            ttk.Label(results_frame, textvariable=self.results[key]).grid(row=i, column=1, sticky=tk.W, padx=5, pady=2)

        # Фрейм для диаграмм
        charts_frame = ttk.Frame(main_frame)
        charts_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Создание области для диаграмм
        self.fig, (self.ax1, self.ax2) = plt.subplots(1, 2, figsize=(10, 4))
        self.canvas = FigureCanvasTkAgg(self.fig, charts_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def check_empty_fields(self):
        """Проверка наличия пустых полей ввода"""
        empty_fields = []
        for key, var in self.variables.items():
            if not var.get().strip():  # Проверяем, пустая ли строка
                empty_fields.append(key)

        return empty_fields

    def calculate(self):
        try:
            # Проверка на пустые поля перед расчетом
            empty_fields = self.check_empty_fields()
            if empty_fields:
                messagebox.showerror("Ошибка",
                                     f"Заполните следующие поля:\n{', '.join(empty_fields)}")
                return

            # Получение данных из полей ввода
            Tразр = float(self.variables["Tразр"].get())
            Отр = float(self.variables["Отр"].get())
            Кд = float(self.variables["Кд"].get())
            П = float(self.variables["П"].get())
            Мп = float(self.variables["Мп"].get())
            Цэ = float(self.variables["Цэ"].get())
            ЗПо = float(self.variables["ЗПо"].get())
            Эо = float(self.variables["Эо"].get())
            С = float(self.variables["С"].get())
            Ткод = float(self.variables["Ткод"].get())
            Тотл = float(self.variables["Тотл"].get())
            Р = float(self.variables["Р"].get())
            Н = float(self.variables["Н"].get())
            N = float(self.variables["N"].get())
            Пд = float(self.variables["Пд"].get())

            # Расчет затрат на разработку
            Зр = Tразр * Отр  # Основная зарплата
            Зд = Кд * Зр  # Дополнительная зарплата
            Зс = (Зр + Зд) * 0.356  # Социальные отчисления
            Зн = (Зр * П) / 100  # Накладные расходы

            # Расчет эксплуатационных расходов
            Фг = 8 * 288  # Годовой фонд времени (8 часов в день, 288 дней в году)

            # Стоимость электроэнергии
            Сэ = Мп * Фг * Цэ

            # Расходы на обслуживание
            Со = (ЗПо * 12) / Эо

            # Амортизационные отчисления (норма амортизации 50%)
            А = (50 * С) / 100

            # Расходы на текущий ремонт (5% от балансовой стоимости)
            Ср = 0.05 * С

            # Стоимость одного часа эксплуатации
            Рэкспл_час = (Сэ + Со + А + Ср) / Фг

            # Эксплуатационные расходы за время разработки
            Рэкспл = (Ткод + Тотл) * 8 * Рэкспл_час

            # Общие затраты на разработку ПО
            Зрп = Зр + Зд + Зс + Зн + Рэкспл

            # Расчет цены ПО
            Ц = Зрп * (1 + Р / 100)

            # Расчет нижнего предела цены
            Цнп = (Зрп * (1 + Р / 100) / N) * (1 + Н / 100)

            # Расчет договорной цены
            Цдог = Цнп * (1 + Пд / 100)

            # Обновление результатов
            self.results["Зрп"].set(f"{Зрп:.2f}")
            self.results["Ц"].set(f"{Ц:.2f}")
            self.results["Цнп"].set(f"{Цнп:.2f}")
            self.results["Цдог"].set(f"{Цдог:.2f}")

            # Построение диаграмм
            self.update_charts(Зр, Зд, Зс, Зн, Рэкспл, Зрп, Ц, Цнп, Цдог)

            # Установка флага выполнения расчета
            self.calculation_performed = True

            # Сохранение результатов в файл
            self.log_calculation(Зрп, Ц, Цнп, Цдог)

        except ValueError as e:
            messagebox.showerror("Ошибка", "Проверьте правильность введенных данных")

    def update_charts(self, Зр, Зд, Зс, Зн, Рэкспл, Зрп, Ц, Цнп, Цдог):
        # Очистка предыдущих диаграмм
        self.ax1.clear()
        self.ax2.clear()

        # Круговая диаграмма затрат с улучшенным отображением
        costs_labels = ['Основная зарплата', 'Дополнительная зарплата',
                        'Социальные отчисления', 'Накладные расходы',
                        'Эксплуатационные расходы']
        costs_values = [Зр, Зд, Зс, Зн, Рэкспл]

        # Форматирование числовых значений для отображения
        def format_value(value):
            if value >= 1_000_000:
                return f'{value:,.0f}'.replace(',', ' ')
            elif value >= 1_000:
                return f'{value:,.0f}'.replace(',', ' ')
            else:
                return f'{value:.0f}'

        # Функция для отображения процентов и числовых значений
        def make_autopct(values):
            def my_autopct(pct):
                total = sum(values)
                val = pct * total / 100.0
                return f'{pct:.1f}%\n({format_value(val)} руб)'

            return my_autopct

        # Автоматическое расположение выносок для избежания наложений
        self.ax1.pie(costs_values, labels=costs_labels, autopct=make_autopct(costs_values),
                     startangle=90, textprops={'fontsize': 8})
        self.ax1.set_title('Структура затрат на разработку ПО', fontsize=12, pad=15)

        # Гистограмма основных результатов с точными значениями
        results_labels = ['Затраты', 'Цена ПО', 'Нижний предел', 'Договорная цена']
        results_values = [Зрп, Ц, Цнп, Цдог]

        bars = self.ax2.bar(results_labels, results_values,
                            color=['#1f77b4', '#2ca02c', '#ff7f0e', '#d62728'])
        self.ax2.set_title('Основные результаты расчета', fontsize=12, pad=15)
        self.ax2.set_ylabel('Рубли', fontsize=11)

        # Увеличиваем размер шрифта подписей
        self.ax2.tick_params(axis='x', labelsize=10, rotation=0)
        self.ax2.tick_params(axis='y', labelsize=10)

        # Добавление точных значений на столбцы с оптимизацией позиционирования
        max_value = max(results_values)
        for bar, value in zip(bars, results_values):
            height = bar.get_height()

            # Определяем позицию текста в зависимости от высоты столбца
            if height < max_value * 0.1:  # Для маленьких столбцов
                y_pos = height + max_value * 0.02
                va = 'bottom'
            else:  # Для больших столбцов
                y_pos = height * 0.95
                va = 'top'

            # Форматируем число для отображения
            text = format_value(value)

            self.ax2.text(bar.get_x() + bar.get_width() / 2., y_pos,
                          text, ha='center', va=va, fontsize=9,
                          color='black', weight='bold',  # Черный текст
                          bbox=dict(boxstyle='round,pad=0.2', facecolor='white',  # Белый фон
                                    edgecolor='black', alpha=0.9))  # Черная рамка для контраста

        # Улучшаем layout с большими отступами
        self.fig.tight_layout(pad=4.0, w_pad=6.0, h_pad=4.0)
        self.canvas.draw()

    def log_calculation(self, Зрп, Ц, Цнп, Цдог):
        # Создание папки для логов, если ее нет
        if not os.path.exists('logs'):
            os.makedirs('logs')

        # Имя файла с текущей датой и временем
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"logs/calculation_{timestamp}.txt"

        # Запись данных в файл
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("РАСЧЕТ ЦЕНООБРАЗОВАНИЯ ПРОГРАММНОГО ПРОДУКТА\n")
            f.write("=" * 50 + "\n")
            f.write(f"Дата и время расчета: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

            f.write("ИСХОДНЫЕ ДАННЫЕ:\n")
            for key, var in self.variables.items():
                f.write(f"{key}: {var.get()}\n")

            f.write("\nРЕЗУЛЬТАТЫ РАСЧЕТА:\n")
            f.write(f"Затраты на разработку: {Зрп:.2f} руб.\n")
            f.write(f"Цена ПО: {Ц:.2f} руб.\n")
            f.write(f"Нижний предел цены: {Цнп:.2f} руб.\n")
            f.write(f"Договорная цена: {Цдог:.2f} руб.\n")

    def clear(self):
        # Очистка всех полей ввода
        for var in self.variables.values():
            var.set("")

        # Очистка результатов
        for var in self.results.values():
            var.set("0.00")

        # Очистка диаграмм
        self.ax1.clear()
        self.ax2.clear()
        self.canvas.draw()

        # Сброс флага расчета
        self.calculation_performed = False

    def save(self):
        # Проверка на пустые поля перед сохранением
        empty_fields = self.check_empty_fields()
        if empty_fields:
            messagebox.showerror("Ошибка сохранения",
                                 f"Нельзя сохранить с пустыми полями:\n{', '.join(empty_fields)}")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Сохранить данные и расчеты")

        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write("СОХРАНЕННЫЕ ДАННЫЕ И РАСЧЕТЫ ЦЕНООБРАЗОВАНИЯ ПП\n")
                    f.write("=" * 50 + "\n")
                    f.write(f"Дата сохранения: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

                    f.write("ИСХОДНЫЕ ДАННЫЕ:\n")
                    for key, var in self.variables.items():
                        f.write(f"{key}: {var.get()}\n")

                    # Сохраняем результаты только если был выполнен расчет
                    if self.calculation_performed:
                        f.write("\nРЕЗУЛЬТАТЫ РАСЧЕТА:\n")
                        for key, var in self.results.items():
                            f.write(f"{key}: {var.get()}\n")
                        f.write(f"\nРАСЧЕТ_ВЫПОЛНЕН: Да\n")
                    else:
                        f.write(f"\nРАСЧЕТ_ВЫПОЛНЕН: Нет\n")

                messagebox.showinfo("Сохранение", "Данные успешно сохранены")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при сохранении: {str(e)}")

    def load(self):
        filename = filedialog.askopenfilename(
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Загрузить данные и расчеты")

        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    lines = f.readlines()

                # Загрузка данных из файла
                data_section = False
                results_section = False
                calculation_done = False

                for line in lines:
                    line = line.strip()

                    if line == "ИСХОДНЫЕ ДАННЫЕ:":
                        data_section = True
                        results_section = False
                        continue
                    elif line == "РЕЗУЛЬТАТЫ РАСЧЕТА:":
                        data_section = False
                        results_section = True
                        continue
                    elif line.startswith("РАСЧЕТ_ВЫПОЛНЕН:"):
                        calculation_done = "Да" in line
                        continue
                    elif line.startswith("ДЕТАЛИ РАСЧЕТОВ:") or line.startswith("Формулы"):
                        break

                    if ':' in line and (data_section or results_section):
                        key, value = line.split(':', 1)
                        key = key.strip()
                        value = value.strip()

                        if data_section and key in self.variables:
                            self.variables[key].set(value)

                # ВАЖНО: После загрузки данных ВСЕГДА выполняем перерасчет
                if calculation_done:
                    # Выполняем расчет с загруженными данными
                    self.calculate()
                else:
                    # Если расчет не был выполнен при сохранении, очищаем результаты
                    self.calculation_performed = False
                    for var in self.results.values():
                        var.set("0.00")
                    # Очищаем диаграммы
                    self.ax1.clear()
                    self.ax2.clear()
                    self.canvas.draw()

                messagebox.showinfo("Загрузка", "Данные успешно загружены")

            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при загрузке данных: {str(e)}")

    def save_results(self):
        self.save()

    def load_data(self):
        self.load()


def main():
    root = tk.Tk()
    app = SoftwarePricingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()