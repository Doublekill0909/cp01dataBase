import os
import oracledb
from flask import Flask, request, render_template, redirect, url_for
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

def get_db_connection():
    user = os.environ.get("DB_USER")
    password = os.environ.get("DB_PASSWORD")
    dsn = os.environ.get("DB_DSN")
    try:
        return oracledb.connect(user=user, password=password, dsn=dsn)
    except oracledb.Error as e:
        print(f"Erro de conexão Oracle: {e}")
        return None

def ler_arquivo_sql(caminho):
    """Função utilitária para ler o bloco PL/SQL do arquivo externo."""
    # O encoding='utf-8' garante que caracteres especiais não quebrem a leitura
    with open(caminho, 'r', encoding='utf-8') as file:
        return file.read()

@app.route('/', methods=['GET'])
def index():
    conn = get_db_connection()
    if not conn:
        return "Erro de conexão com o banco de dados. Verifique as variáveis de ambiente.", 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id_ativo, nome, setor, preco_base, estoque FROM TB_ATIVOS_GALACTICOS ORDER BY id_ativo")
        ativos = cursor.fetchall()
        
        mensagem = request.args.get('mensagem')
        
        # O Flask automaticamente busca o index.html dentro da pasta /templates
        return render_template('index.html', ativos=ativos, mensagem=mensagem)
    except oracledb.Error as e:
        return f"Erro ao buscar ativos: {e}", 500
    finally:
        if 'cursor' in locals(): cursor.close()
        conn.close()

@app.route('/processar', methods=['POST'])
def processar_evento():
    evento = request.form.get('evento')
    setor = request.form.get('setor')

    conn = get_db_connection()
    if not conn: return "Falha de comunicação", 500

    try:
        cursor = conn.cursor()
        
        # Lê o conteúdo do arquivo .sql dinamicamente
        plsql_block = ler_arquivo_sql('sql/processar_evento.sql')
        
        # Executa o bloco passando as bind variables
        cursor.execute(plsql_block, evento=evento, setor=setor)
        
        mensagem_sucesso = f"Ordem processada! Evento '{evento}' aplicado em '{setor}'."
        return redirect(url_for('index', mensagem=mensagem_sucesso))

    except Exception as e:
        return f"Erro na execução da rotina: {e}", 500
    finally:
        if 'cursor' in locals(): cursor.close()
        conn.close()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)