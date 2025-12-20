*** my-fastapi-project

*** Создать тома
docker volume create todo_data

*** Построить образ для TODO
cd todo_app
docker build -t todo_service .

*** Запустить контейнер для TODO
docker run -d -p 8000:80 -v todo_data:/app/data --name todo_container todo_service
