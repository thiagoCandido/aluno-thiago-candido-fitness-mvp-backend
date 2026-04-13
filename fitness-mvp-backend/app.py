from datetime import datetime

from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flasgger import Swagger

app = Flask(__name__)
CORS(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///fitness.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": "apispec",
            "route": "/apispec.json",
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/apidocs/",
}

swagger_template = {
    "info": {
        "title": "FitTrack API",
        "description": "API para gerenciamento de treinos do MVP FitTrack.",
        "version": "1.0.0",
    }
}

Swagger(app, config=swagger_config, template=swagger_template)


class Treino(db.Model):
    __tablename__ = "treinos"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    categoria = db.Column(db.String(50), nullable=False)
    duracao = db.Column(db.Integer, nullable=False)
    nivel = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(50), nullable=False, default="pendente")
    data_criacao = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "nome": self.nome,
            "categoria": self.categoria,
            "duracao": self.duracao,
            "nivel": self.nivel,
            "status": self.status,
            "data_criacao": self.data_criacao.strftime("%Y-%m-%d %H:%M:%S"),
        }


def validar_dados_treino(data, atualizacao=False):
    campos_obrigatorios = ["nome", "categoria", "duracao", "nivel"]

    if not isinstance(data, dict):
        return "O corpo da requisição deve ser um JSON válido."

    if not atualizacao:
        for campo in campos_obrigatorios:
            if campo not in data or str(data[campo]).strip() == "":
                return f"O campo '{campo}' é obrigatório."

    if "duracao" in data:
        try:
            duracao = int(data["duracao"])
            if duracao <= 0:
                return "O campo 'duracao' deve ser maior que zero."
        except (ValueError, TypeError):
            return "O campo 'duracao' deve ser um número inteiro."

    return None


@app.route("/")
def home():
    """
    Rota inicial da API.
    ---
    tags:
      - Geral
    responses:
      200:
        description: API em funcionamento
    """
    return jsonify(
        {
            "mensagem": "FitTrack API em funcionamento.",
            "swagger": "Acesse /apidocs para ver a documentação.",
        }
    ), 200


@app.route("/treinos", methods=["POST"])
def criar_treino():
    """
    Cadastra um novo treino.
    ---
    tags:
      - Treinos
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - nome
            - categoria
            - duracao
            - nivel
          properties:
            nome:
              type: string
              example: Supino reto
            categoria:
              type: string
              example: Peito
            duracao:
              type: integer
              example: 45
            nivel:
              type: string
              example: Intermediário
            status:
              type: string
              example: pendente
    responses:
      201:
        description: Treino criado com sucesso
      400:
        description: Dados inválidos
    """
    data = request.get_json()

    erro = validar_dados_treino(data)
    if erro:
        return jsonify({"erro": erro}), 400

    treino = Treino(
        nome=data["nome"].strip(),
        categoria=data["categoria"].strip(),
        duracao=int(data["duracao"]),
        nivel=data["nivel"].strip(),
        status=data.get("status", "pendente").strip(),
    )

    db.session.add(treino)
    db.session.commit()

    return jsonify(
        {
            "mensagem": "Treino criado com sucesso.",
            "treino": treino.to_dict(),
        }
    ), 201


@app.route("/treinos", methods=["GET"])
def listar_treinos():
    """
    Lista todos os treinos.
    ---
    tags:
      - Treinos
    responses:
      200:
        description: Lista de treinos retornada com sucesso
    """
    treinos = Treino.query.order_by(Treino.id.desc()).all()
    return jsonify([treino.to_dict() for treino in treinos]), 200


@app.route("/treinos/<int:treino_id>", methods=["GET"])
def buscar_treino(treino_id):
    """
    Busca um treino pelo ID.
    ---
    tags:
      - Treinos
    parameters:
      - in: path
        name: treino_id
        required: true
        type: integer
        example: 1
    responses:
      200:
        description: Treino encontrado
      404:
        description: Treino não encontrado
    """
    treino = Treino.query.get(treino_id)

    if not treino:
        return jsonify({"erro": "Treino não encontrado."}), 404

    return jsonify(treino.to_dict()), 200


@app.route("/treinos/<int:treino_id>", methods=["PUT"])
def atualizar_treino(treino_id):
    """
    Atualiza um treino existente.
    ---
    tags:
      - Treinos
    consumes:
      - application/json
    parameters:
      - in: path
        name: treino_id
        required: true
        type: integer
        example: 1
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            nome:
              type: string
              example: Agachamento livre
            categoria:
              type: string
              example: Pernas
            duracao:
              type: integer
              example: 50
            nivel:
              type: string
              example: Avançado
            status:
              type: string
              example: pendente
    responses:
      200:
        description: Treino atualizado com sucesso
      400:
        description: Dados inválidos
      404:
        description: Treino não encontrado
    """
    treino = Treino.query.get(treino_id)

    if not treino:
        return jsonify({"erro": "Treino não encontrado."}), 404

    data = request.get_json()

    erro = validar_dados_treino(data, atualizacao=True)
    if erro:
        return jsonify({"erro": erro}), 400

    if "nome" in data and str(data["nome"]).strip():
        treino.nome = data["nome"].strip()

    if "categoria" in data and str(data["categoria"]).strip():
        treino.categoria = data["categoria"].strip()

    if "duracao" in data:
        treino.duracao = int(data["duracao"])

    if "nivel" in data and str(data["nivel"]).strip():
        treino.nivel = data["nivel"].strip()

    if "status" in data and str(data["status"]).strip():
        treino.status = data["status"].strip()

    db.session.commit()

    return jsonify(
        {
            "mensagem": "Treino atualizado com sucesso.",
            "treino": treino.to_dict(),
        }
    ), 200


@app.route("/treinos/<int:treino_id>/concluir", methods=["PATCH"])
def concluir_treino(treino_id):
    """
    Marca um treino como concluído.
    ---
    tags:
      - Treinos
    parameters:
      - in: path
        name: treino_id
        required: true
        type: integer
        example: 1
    responses:
      200:
        description: Treino concluído com sucesso
      404:
        description: Treino não encontrado
    """
    treino = Treino.query.get(treino_id)

    if not treino:
        return jsonify({"erro": "Treino não encontrado."}), 404

    treino.status = "Concluído"
    db.session.commit()

    return jsonify(
        {
            "mensagem": "Treino concluído com sucesso.",
            "treino": treino.to_dict(),
        }
    ), 200


@app.route("/treinos/<int:treino_id>", methods=["DELETE"])
def deletar_treino(treino_id):
    """
    Remove um treino pelo ID.
    ---
    tags:
      - Treinos
    parameters:
      - in: path
        name: treino_id
        required: true
        type: integer
        example: 1
    responses:
      200:
        description: Treino removido com sucesso
      404:
        description: Treino não encontrado
    """
    treino = Treino.query.get(treino_id)

    if not treino:
        return jsonify({"erro": "Treino não encontrado."}), 404

    db.session.delete(treino)
    db.session.commit()

    return jsonify({"mensagem": "Treino removido com sucesso."}), 200


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)