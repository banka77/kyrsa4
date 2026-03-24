"""
Тестовый скрипт для проверки подключения к БД и входа
"""
from database import Database

print("=" * 60)
print("🧪 ТЕСТ ПОДКЛЮЧЕНИЯ К БД И ВХОДА")
print("=" * 60)

# Создаем подключение к БД
print("\n1. Подключение к БД...")
db = Database(
    dbname='autosalon_db',  # ТВОЁ ИМЯ БД
    user='postgres',
    password='1234',  # ТВОЙ ПАРОЛЬ
    host='localhost',
    port=5432
)

if db.conn:
    print("✅ Подключение успешно!")
else:
    print("❌ Ошибка подключения!")
    exit()

# Проверяем что в БД
print("\n2. Проверка пользователей в БД...")
users = db.get_all_users()
print(f"Найдено пользователей: {len(users)}")
for user in users:
    print(f"  - {user['username']}: роль={user['role']}")

# Проверяем пароли напрямую в БД
print("\n3. Проверка паролей в БД...")
cursor = db.conn.cursor()
cursor.execute("SELECT username, password_hash FROM users")
results = cursor.fetchall()
for row in results:
    print(f"  {row['username']}: '{row['password_hash']}'")
cursor.close()

# Тестируем вход
print("\n4. Тест входа для admin...")
print("Пытаемся войти: admin / password")

user = db.authenticate_user('admin', 'password')

if user:
    print(f"✅ ВХОД УСПЕШЕН!")
    print(f"   ID: {user['id']}")
    print(f"   ФИО: {user['full_name']}")
    print(f"   Роль: {user['role']}")
else:
    print("❌ ВХОД НЕ УДАЛСЯ!")
    print("\nДебаг информация:")
    print(f"   hash_password('password') = '{db.hash_password('password')}'")

    # Пробуем найти пользователя
    cursor = db.conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    admin = cursor.fetchone()
    if admin:
        print(f"   Пользователь admin найден")
        print(f"   Его password_hash в БД: '{admin['password_hash']}'")
        print(f"   Длина: {len(admin['password_hash'])}")
        print(f"   Совпадает? {admin['password_hash'] == 'password'}")
    cursor.close()

print("\n" + "=" * 60)
print("Тест завершен!")
print("=" * 60)