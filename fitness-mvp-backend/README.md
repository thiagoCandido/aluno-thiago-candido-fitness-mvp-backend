# 🧠 FitTrack API

API REST desenvolvida em Python com Flask para gerenciamento de treinos de um MVP fitness.

---

## 🚀 Funcionalidades

- Criar treino
- Listar treinos
- Buscar treino por ID
- Atualizar treino
- Marcar treino como concluído
- Excluir treino

---

## 🛠️ Tecnologias utilizadas

- Python
- Flask
- SQLite
- SQLAlchemy
- Flasgger (Swagger)
- Flask-CORS

---

## 📦 Estrutura do projeto

fitness-mvp-backend/
	app.py
	requirements.txt
	fitness.db
	README.md

---

## ⚙️ Instalação e execução

py -m pip install -r requirements.txt
py app.py

---

## 🌐 Acessos

API: http://127.0.0.1:5000  
Swagger: http://127.0.0.1:5000/apidocs/

---

## 🔗 Rotas da API

POST   /treinos  
GET    /treinos  
GET    /treinos/{id}  
PUT    /treinos/{id}  
PATCH  /treinos/{id}/concluir  
DELETE /treinos/{id}

---

## 🗄️ Banco de dados

SQLite com criação automática do arquivo fitness.db
