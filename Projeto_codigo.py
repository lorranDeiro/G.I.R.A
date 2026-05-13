from flask import Flask, jsonify, request
import psycopg2
import logging
import jwt
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

# Configuração para geração de tokens
app.config['SECRET_KEY'] = 'sua_chave_secreta_aqui'

# Função para conectar ao banco de dados
def db_connection():
    conn = psycopg2.connect(
        user="postgres",
        password="postgres",
        host="localhost",
        port="5432",
        database="GIRA"
    )
    return conn

# Funções de token
def gerar_token(usuario, role):
    payload = {
        "username": usuario,
        "role": role,
        "exp": datetime.utcnow() + timedelta(hours=1)  # Expira em 1 hora
    }
    return jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')

def autenticar_token(token):
    try:
        decoded = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        return decoded  # Retorna os dados do token se válido
    except jwt.ExpiredSignatureError:
        return "Token expirado"
    except jwt.InvalidTokenError:
        return "Token inválido"

# Endpoints para usuários
@app.route('/sgdproj/user', methods=['POST'])
def register_user():
    data = request.get_json()
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role")  # Pode ser "admin" ou "passageiro"

    if not all([username, email, password, role]):
        return jsonify({"status": 400, "errors": "Todos os campos são obrigatórios"}), 400

    if role not in ["admin", "passageiro"]:
        return jsonify({"status": 400, "errors": "Papel inválido (use 'admin' ou 'passageiro')"}), 400

    hashed_password = generate_password_hash(password)
    conn = db_connection()
    cur = conn.cursor()

    try:
        cur.execute("SELECT user_id FROM usuario WHERE username = %s OR email = %s", (username, email))
        if cur.fetchone():
            return jsonify({"status": 400, "errors": "Usuário ou e-mail já está em uso"}), 400

        cur.execute(
            "INSERT INTO usuario (username, email, password) VALUES (%s, %s, %s) RETURNING user_id",
            (username, email, hashed_password),
        )
        user_id = cur.fetchone()[0]

        if role == "admin":
            cur.execute("INSERT INTO admin (usuario_user_id) VALUES (%s)", (user_id,))
        elif role == "passageiro":
            cur.execute("INSERT INTO passageiro (usuario_user_id) VALUES (%s)", (user_id,))

        conn.commit()
        return jsonify({"status": 201, "errors": None, "results": f"Usuário {username} registrado com sucesso!"}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"status": 500, "errors": f"Erro ao registrar usuário: {str(e)}"}), 500
    finally:
        cur.close()
        conn.close()

@app.route('/sgdproj/user/login', methods=['POST'])
def login_user():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    conn = db_connection()
    cur = conn.cursor()

    try:
        cur.execute("SELECT username, password, role FROM usuario WHERE username = %s", (username,))
        user = cur.fetchone()

        if not user or not check_password_hash(user[1], password):
            return jsonify({"status": 401, "errors": "Credenciais inválidas"}), 401

        token = gerar_token(username, user[2])
        return jsonify({"status": 200, "errors": None, "results": token}), 200
    finally:
        cur.close()
        conn.close()

# Endpoints de administração
@app.route('/sgdproj/airport', methods=['POST'])
def add_airport():
    data = request.get_json()
    required_fields = ["airport_code", "name", "city", "country"]
    if not all(field in data for field in required_fields):
        return jsonify({"status": 400, "errors": "Todos os campos são obrigatórios"}), 400

    conn = db_connection()
    cur = conn.cursor()

    try:
        cur.execute(
            "INSERT INTO aeroporto (codigo, nome, cidade, pais) VALUES (%s, %s, %s, %s)",
            (data["airport_code"], data["name"], data["city"], data["country"]),
        )
        conn.commit()
        return jsonify({"status": 201, "errors": None, "results": data["airport_code"]}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"status": 500, "errors": f"Erro ao adicionar aeroporto: {str(e)}"}), 500
    finally:
        cur.close()
        conn.close()

@app.route('/sgdproj/flight', methods=['POST'])
def create_flight():
    data = request.get_json()
    required_fields = [
        "flight_code", "origin_airport", "destination_airport",
        "departure_time", "landing_time", "available_seats"
    ]
    if not all(field in data for field in required_fields):
        return jsonify({"status": 400, "errors": "Todos os campos são obrigatórios"}), 400

    conn = db_connection()
    cur = conn.cursor()

    try:
        cur.execute(
            """
            INSERT INTO voo (codigo_voo, aeroporto_origem, aeroporto_destino, horario_saida, horario_chegada, assentos_disponiveis)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                data["flight_code"], data["origin_airport"], data["destination_airport"],
                data["departure_time"], data["landing_time"], data["available_seats"]
            )
        )
        conn.commit()
        return jsonify({"status": 201, "errors": None, "results": data["flight_code"]}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"status": 500, "errors": f"Erro ao criar voo: {str(e)}"}), 500
    finally:
        cur.close()
        conn.close()

# Relatórios e outras funções
@app.route('/sgdproj/report/topDestinations/<int:N>', methods=['GET'])
def top_destinations(N):
    conn = db_connection()
    cur = conn.cursor()

    try:
        cur.execute(
            """
            SELECT aeroporto_destino, COUNT(*) as num_voos
            FROM voo
            WHERE horario_saida >= NOW() - INTERVAL '12 months'
            GROUP BY aeroporto_destino
            ORDER BY num_voos DESC
            LIMIT %s
            """,
            (N,)
        )
        results = [{"destination_airport": row[0], "number_flights": row[1]} for row in cur.fetchall()]
        return jsonify({"status": 200, "errors": None, "results": results}), 200
    except Exception as e:
        return jsonify({"status": 500, "errors": f"Erro ao gerar relatório: {str(e)}"}), 500
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    app.run(debug=True, port=8080)
