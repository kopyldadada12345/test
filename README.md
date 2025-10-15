
Проект автотестов формы https://practice-automation.com/form-fields/  

## Структура
- pages/ — Page Objects
- tests/ — тесты PyTest
- utils/ — вспомогательные утилиты
- conftest.py — фикстуры драйвера, Allure вложения
- requirements.txt — зависимости
- pytest.ini — конфигурация PyTest


## Запуск тестов
- Запуск локально (в UI):
- Additional arguments: --alluredir=allure-results --headless
- 

## Реализованные сценарии (Часть 1)
1. Открыть браузер.
2. Перейти на https://practice-automation.com/form-fields/
3. Заполнить поле Name.
4. Заполнить поле Password.
5. В списке “What is your favorite drink?” выбрать Milk и Coffee.
6. В списке “What is your favorite color?” выбрать Yellow.
7. В “Do you like automation?” выбрать любой вариант.
8. Заполнить Email строкой формата `name@example.com`.
9. В поле Message автоматически записать:
 - Количество инструментов из секции “Automation tools”.
 - Инструмент с наибольшим количеством символов.
10. Нажать Submit.
Ожидаемый результат: появляется alert с текстом `Message received!`.

## (Часть 2)

### Успешная отправка формы
- Предусловия: страница формы доступна.
- Шаги:
1. Открыть страницу формы.
2. Заполнить Name валидным значением.
3. Заполнить Password валидным значением.
4. В “What is your favorite drink?” выбрать Milk и Coffee.
5. В “What is your favorite color?” выбрать Yellow.
6. В “Do you like automation?” выбрать любой вариант.
7. Заполнить Email корректным адресом формата name@example.com.
8. В Message записать количество инструментов и самый длинный инструмент из секции “Automation tools” (автоматически).
9. Нажать Submit.
- Ожидаемый результат:
- Появляется alert с текстом `Message received!`.

###  Неверный email
- Предусловия: страница формы доступна.
- Шаги:
1. Открыть страницу формы.
2. Заполнить все поля как в позитивном кейсе, кроме Email.
3. В Email ввести некорректное значение (например, `invalid.email`).
4. Нажать Submit.
- Ожидаемый результат:
- Нативная браузерная валидация не позволяет отправить форму.
- Валидационное сообщение у поля Email отображается (например, через `validationMessage`).
- Alert с `Message received!` не появляется.

