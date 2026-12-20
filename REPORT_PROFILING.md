# Отчёт о профилировании

Проект: weather-cli (вариант Closure_4). Профилировался исправленный проект.
Данные: "data/big.txt", 200 000 вещественных чисел. Параметры запуска: "--min-rainfall 5 --to-fahrenheit".
Среда: <Python версия>, <Wi>.

## 1. cProfile: топ-5 функций (режим process)

Команда:
python -m cProfile -o profile_process.prof main.py -i data/big.txt --mode process --min-rainfall 5 --to-fahrenheit

        1    0.078    0.078    0.123    0.123 main.py:57(load_data)
        1    0.054    0.054    0.078    0.078 processor.py:10(process)
   166327    0.051    0.000    0.051    0.000 main.py:85(<genexpr>)
     1088    0.020    0.000    0.071    0.000 {method 'join' of 'str' objects}
   203045    0.019    0.000    0.019    0.000 {method 'append' of 'list' objects}
       34    0.017    0.000    0.017    0.000 {built-in method _io.open_code}

Вывод: Самой тяжёлой функцией является load_data() (0,078 сек.) - она занимает больше всего времени из-за загрузки и чтения большого файла. 
Также значительное время занимает process() (0,054 сек.) и обработка строк (join, append). Основная нагрузка приходится на чтение и обработку большого объёма данных.

## 2. timeit

rainfall_filter          x100: 0.3738 сек
celsius_to_fahrenheit    x100: 0.6173 сек
pressure_normalizer      x100: 0.3761 сек
create_pipeline          x100: 0.9240 сек
WeatherPipeline.process  x100: 2.8989 сек
calculate_stats          x100: 0.3248 сек

## 3. Сравнение режимов

| Режим | Время, с (лучшее из 3) |
|---|---|
| process | 0.515s |
| analyze | 0.420s |
| stats | 0.373s |

Вывод: Режим stats самый быстрый, потому что не записывает файл результата.

## 4. Рекомендации по оптимизации

Не включать весь список данных в сообщение DEBUG в WeatherPipeline.process, 
а логировать только его размер: тогда строка не строится на каждый шаг для больших данных, и журнал не разрастается
