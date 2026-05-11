# 🛒 Avito Clone — маркетплейс объявлений

Полноценное веб-приложение на Vue 3 + FastAPI для размещения и просмотра объявлений.  
Проект создан в учебных целях для демонстрации навыков fullstack-разработки.

---

## 🧠 Основной функционал

- Регистрация и авторизация (JWT access + refresh токены)
- Личный кабинет пользователя
- Создание, редактирование и удаление объявлений
- Загрузка до 10 изображений к объявлению
- Просмотр всех объявлений с пагинацией
- Детальная страница объявления со слайдером фото
- Фильтрация (в разработке)
- Адаптивный дизайн (в процессе)

---

## 🛠️ Стек технологий

### Фронтенд
![Vue.js](https://img.shields.io/badge/Vue.js-3.3-%234FC08D?style=flat&logo=vue.js)
![Pinia](https://img.shields.io/badge/Pinia-2.1-%23ffd859?style=flat)
![Vue Router](https://img.shields.io/badge/Vue_Router-4.2-%234FC08D)
![Axios](https://img.shields.io/badge/Axios-1.4-%235E29FF)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6+-F7DF1E)

### Бэкенд
![FastAPI](https://img.shields.io/badge/FastAPI-0.95+-009688?style=flat&logo=fastapi)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-316192?style=flat&logo=postgresql)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-333333?style=flat)
![JWT](https://img.shields.io/badge/JWT-auth-000000?style=flat&logo=JSON%20web%20tokens)

### Инструменты
![Git](https://img.shields.io/badge/Git-F05032?style=flat&logo=git)
![Vite](https://img.shields.io/badge/Vite-4.4-646CFF?style=flat&logo=vite)

---


---

## 🚀 Запуск локально

### 1. Бэкенд (FastAPI + PostgreSQL)

**Требования:** Python 3.10+, PostgreSQL, pip.

```bash
# клонируем репозиторий
git clone https://github.com/lamborg482/avito-clone.git
cd avito-clone/backend

# создаём виртуальное окружение
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# устанавливаем зависимости
pip install -r requirements.txt
```
---


---

## Настройка базы данных:

### Создай базу PostgreSQL (например, avito_db).

В корне backend создай файл .env и пропиши:
```
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/avito_db
```

### Запусти сервер:
```
uvicorn main:app --host 0.0.0.0 --port 8000 --reloa
```

2. Фронтенд (Vue 3)
```
cd ../frontend
npm install
npm run dev
Приложение откроется на http://localhost:8080.
```

---


---

## 🖼️ Скриншоты

---

### Главная страница со списком объявлений
<img width="1440" height="900" alt="Снимок экрана 2026-05-11 в 11 35 47 PM" src="https://github.com/user-attachments/assets/0b9c69e5-9ea2-456e-b32b-e36982990682" />


---

### Страница регистрации
<img width="1440" height="900" alt="Снимок экрана 2026-05-11 в 11 35 58 PM" src="https://github.com/user-attachments/assets/c212fefc-9aa9-458e-acd1-4ae5b3c38bcd" />


<img width="1440" height="900" alt="Снимок экрана 2026-05-11 в 11 36 13 PM" src="https://github.com/user-attachments/assets/e236c07c-b1da-4c2a-a872-903f3f9522bd" />

---

### Просмотр объявления с галереей
<img width="1440" height="900" alt="Снимок экрана 2026-05-11 в 11 37 22 PM" src="https://github.com/user-attachments/assets/78edfc6c-b944-4027-94bb-b1d6b4b8e363" />


---


---


## ✨ Ключевые особенности реализации
### JWT-аутентификация с разделением access/refresh токенов и logout.

### Ролевая модель (основа для будущих ролей «пользователь / модератор»).

### Загрузка файлов с валидацией (тип, размер, количество) через FormData.

### Слайдер изображений на детальной странице объявления.

### Pinia store для управления состоянием авторизации.

### RESTful API с автоматической документацией (Swagger).

### Чистая архитектура с разделением на бэкенд и фронтенд.


---

---

## 🔜 План доработок (roadmap)
### Адаптивная вёрстка (мобильные устройства)

### Поиск и фильтрация объявлений

### Полный профиль пользователя (аватар, мои заказы)

### Категории товаров

### Избранное

### Чат между пользователями

### Деплой готового приложения

---

---

## 👤 Автор
### Тимур Морозов
### 📧 timurmorozov5@gmail.com
### 📞 +7 (949) 482-33-13
### 💬 Telegram: @Timur_Morozov_1
### 🐙 GitHub: lamborg482

---
