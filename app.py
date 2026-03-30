from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Configuração do banco de dados via SQLAlchemy
# Antes: sqlite3.connect('biblioteca_jogos.db') era chamado manualmente em cada operação
# Agora: a conexão é gerenciada automaticamente pelo SQLAlchemy
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///biblioteca_jogos.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # Desativa avisos desnecessários

# Inicializa o SQLAlchemy vinculado ao app
db = SQLAlchemy(app)


# ---------------------------------------------------------------
# MODEL — Antes não existia uma representação da tabela em Python
# Agora a tabela 'jogos' é representada como uma classe (Model)
# Cada atributo da classe corresponde a uma coluna no banco
# ---------------------------------------------------------------
class Jogo(db.Model):
    __tablename__ = 'jogos'

    id         = db.Column(db.Integer, primary_key=True, autoincrement=True)
    titulo     = db.Column(db.String,  nullable=False)
    genero     = db.Column(db.String,  nullable=False)
    plataforma = db.Column(db.String,  nullable=False)
    preco      = db.Column(db.Float,   nullable=False, default=0.0)

    # Método auxiliar para converter o objeto em dicionário (facilita o jsonify)
    def to_dict(self):
        return {
            'id':         self.id,
            'titulo':     self.titulo,
            'genero':     self.genero,
            'plataforma': self.plataforma,
            'preco':      self.preco
        }


# ---------------------------------------------------------------
# Antes: as tabelas eram criadas manualmente pelo criar_banco.py
# Agora: o SQLAlchemy cria automaticamente as tabelas ao iniciar
# ---------------------------------------------------------------
with app.app_context():
    db.create_all()


# ---------------------------------------------------------------
# ROTAS — A lógica das rotas permanece a mesma
# Diferença: saímos das queries SQL brutas para o ORM do SQLAlchemy
# Ex: antes "SELECT * FROM jogos WHERE id = ?" 
#     agora  db.session.get(Jogo, id)
# ---------------------------------------------------------------

@app.route('/jogos', methods=['GET'])
@app.route('/jogos/<int:id>', methods=['GET'])
def gerenciar_jogos(id=None):
    if id:
        # Antes: executar_query("SELECT * FROM jogos WHERE id = ?", id, fetch=True)
        jogo = db.session.get(Jogo, id)
        if jogo:
            return jsonify(jogo.to_dict()), 200
        return jsonify({"erro": "Jogo não encontrado"}), 404

    # Antes: executar_query("SELECT id, titulo, genero, plataforma, preco FROM jogos", fetch=True)
    jogos = Jogo.query.all()
    return jsonify([jogo.to_dict() for jogo in jogos]), 200


@app.route('/jogos', methods=['POST'])
def criar_jogo():
    dados = request.get_json()

    # Antes: query INSERT manual com os valores passados como parâmetros
    # Agora: criamos um objeto Jogo e adicionamos na sessão
    novo_jogo = Jogo(
        titulo     = dados.get('titulo'),
        genero     = dados.get('genero'),
        plataforma = dados.get('plataforma'),
        preco      = dados.get('preco')
    )
    db.session.add(novo_jogo)
    db.session.commit()  # Antes: commit era feito dentro do executar_query

    return jsonify({"mensagem": "Jogo cadastrado com sucesso!"}), 201


@app.route('/jogos/<int:id>', methods=['PUT'])
def atualizar_jogo(id):
    dados = request.get_json()

    # Antes: executar_query("SELECT id FROM jogos WHERE id = ?", id, fetch=True)
    jogo = db.session.get(Jogo, id)
    if not jogo:
        return jsonify({"erro": "Jogo não encontrado"}), 404

    # Antes: query UPDATE manual com todos os campos
    # Agora: basta atribuir os novos valores ao objeto e commitar
    jogo.titulo     = dados.get('titulo',     jogo.titulo)
    jogo.genero     = dados.get('genero',     jogo.genero)
    jogo.plataforma = dados.get('plataforma', jogo.plataforma)
    jogo.preco      = dados.get('preco',      jogo.preco)
    db.session.commit()

    return jsonify({"mensagem": "Jogo atualizado com sucesso!"}), 200


@app.route('/jogos/<int:id>', methods=['DELETE'])
def deletar_jogo(id):
    # Antes: executar_query("SELECT titulo FROM jogos WHERE id = ?", id, fetch=True)
    jogo = db.session.get(Jogo, id)
    if not jogo:
        return jsonify({"erro": "Jogo não encontrado"}), 404

    # Antes: executar_query("DELETE FROM jogos WHERE id = ?", id, commit=True)
    titulo = jogo.titulo
    db.session.delete(jogo)
    db.session.commit()

    return jsonify({"mensagem": f"Jogo '{titulo}' removido!"}), 200


if __name__ == '__main__':
    app.run(debug=True)
