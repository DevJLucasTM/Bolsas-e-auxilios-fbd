import os
import datetime
from dotenv import load_dotenv
import pandas as pd
import psycopg2 as pg
import sqlalchemy
import panel as pn

# --- 1. CONFIGURAÇÕES GERAIS E BANCO DE DADOS ---
load_dotenv()
pn.extension()
pn.extension('tabulator')
pn.extension(notifications=True)

DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_NAME = os.getenv('DB_NAME', 'fbd-conexao')
DB_USER = os.getenv('DB_USER', 'postgres')
DB_PASS = os.getenv('DB_PASS', 'root')

# Engine global para leituras
str_conn = f'postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}'
engine = sqlalchemy.create_engine(str_conn)

# Conexão global para escritas
try:
    con = pg.connect(host=DB_HOST, dbname=DB_NAME, user=DB_USER, password=DB_PASS)
except Exception as e:
    print(f"Erro fatal de conexão: {e}")

# ==============================================================================
# MÓDULO 1: CRUD USUÁRIOS
# ==============================================================================
def criar_aba_usuarios():
    # Widgets Locais
    id_u = pn.widgets.IntInput(name='ID (Busca/Alt/Del)', value=0, width=100)
    cpf = pn.widgets.TextInput(name='CPF', placeholder='000.000.000-00')
    nome = pn.widgets.TextInput(name='Nome')
    email = pn.widgets.TextInput(name='Email')
    senha = pn.widgets.PasswordInput(name='Senha')
    endereco = pn.widgets.TextInput(name='Endereço')
    telefone = pn.widgets.TextInput(name='Telefone')
    
    btn_cons = pn.widgets.Button(name='🔍 Buscar', button_type='primary')
    btn_ins = pn.widgets.Button(name='➕ Inserir', button_type='success')
    btn_upd = pn.widgets.Button(name='✏️ Atualizar', button_type='warning')
    btn_del = pn.widgets.Button(name='🗑️ Excluir', button_type='danger')

    def logica(consultar, inserir, atualizar, excluir):
        # Reset ou Ação
        try:
            with con.cursor() as cursor:
                if inserir:
                    cursor.execute("INSERT INTO Usuario (CPF, Nome, Email, Senha, Endereco, Telefone) VALUES (%s,%s,%s,%s,%s,%s)",
                                   (cpf.value, nome.value, email.value, senha.value, endereco.value, telefone.value))
                    con.commit()
                    pn.state.notifications.success('Usuário inserido!')
                
                elif atualizar and id_u.value > 0:
                    cursor.execute("UPDATE Usuario SET CPF=%s, Nome=%s, Email=%s, Senha=%s, Endereco=%s, Telefone=%s WHERE Id_usuario=%s",
                                   (cpf.value, nome.value, email.value, senha.value, endereco.value, telefone.value, id_u.value))
                    con.commit()
                    pn.state.notifications.success('Usuário atualizado!')

                elif excluir and id_u.value > 0:
                    cursor.execute("DELETE FROM Usuario WHERE Id_usuario=%s", (id_u.value,))
                    con.commit()
                    pn.state.notifications.success('Usuário excluído!')
        except Exception as e:
            con.rollback()
            pn.state.notifications.error(f'Erro: {str(e)}')

        # Sempre retorna a consulta atualizada
        sql = "SELECT * FROM Usuario ORDER BY Id_usuario"
        if id_u.value > 0: sql = f"SELECT * FROM Usuario WHERE Id_usuario = {id_u.value}"
        df = pd.read_sql(sql, engine)
        return pn.widgets.Tabulator(df, pagination='remote', page_size=8, sizing_mode='stretch_width')

    # Bind
    resultado = pn.bind(logica, btn_cons, btn_ins, btn_upd, btn_del)
    
    # Layout da Aba
    return pn.Row(
        pn.Column(pn.pane.Markdown("### 👤 Usuários"), id_u, cpf, nome, email, senha, endereco, telefone, 
                  pn.Row(btn_cons, btn_ins), pn.Row(btn_upd, btn_del), width=350),
        pn.Column(resultado, sizing_mode='stretch_width')
    )

# ==============================================================================
# MÓDULO 2: CRUD PROGRAMAS
# ==============================================================================
def criar_aba_programas():
    id_p = pn.widgets.IntInput(name='ID Programa', value=0, width=100)
    nome_p = pn.widgets.TextInput(name='Nome Programa')
    desc = pn.widgets.TextAreaInput(name='Descrição', height=80)
    valor = pn.widgets.FloatInput(name='Valor', step=10)
    tipo = pn.widgets.Select(name='Tipo', options=['Assistência', 'Pesquisa', 'Outro'])
    vagas = pn.widgets.IntInput(name='Vagas')

    btn_cons = pn.widgets.Button(name='🔍', button_type='primary', width=80)
    btn_ins = pn.widgets.Button(name='➕', button_type='success', width=80)
    btn_upd = pn.widgets.Button(name='✏️', button_type='warning', width=80)
    btn_del = pn.widgets.Button(name='🗑️', button_type='danger', width=80)

    def logica(c, i, u, d):
        try:
            with con.cursor() as cursor:
                if i:
                    cursor.execute("INSERT INTO Programa_Auxilio (Nome_Programa, Descricao, Valor, Tipo, Vagas) VALUES (%s,%s,%s,%s,%s)",
                                   (nome_p.value, desc.value, valor.value, tipo.value, vagas.value))
                    con.commit()
                    pn.state.notifications.success('Programa criado!')
                elif u and id_p.value > 0:
                    cursor.execute("UPDATE Programa_Auxilio SET Nome_Programa=%s, Descricao=%s, Valor=%s, Tipo=%s, Vagas=%s WHERE Id_programa=%s",
                                   (nome_p.value, desc.value, valor.value, tipo.value, vagas.value, id_p.value))
                    con.commit()
                    pn.state.notifications.success('Programa atualizado!')
                elif d and id_p.value > 0:
                    cursor.execute("DELETE FROM Programa_Auxilio WHERE Id_programa=%s", (id_p.value,))
                    con.commit()
                    pn.state.notifications.success('Programa excluído!')
        except Exception as e:
            con.rollback()
            pn.state.notifications.error(f'Erro: {e}')

        return pn.widgets.Tabulator(pd.read_sql("SELECT * FROM Programa_Auxilio ORDER BY Id_programa", engine), pagination='remote', page_size=8)

    resultado = pn.bind(logica, btn_cons, btn_ins, btn_upd, btn_del)
    
    return pn.Row(
        pn.Column(pn.pane.Markdown("### 💰 Programas"), id_p, nome_p, desc, pn.Row(valor, vagas), tipo, 
                  pn.Row(btn_cons, btn_ins, btn_upd, btn_del), width=350),
        pn.Column(resultado, sizing_mode='stretch_width')
    )

# ==============================================================================
# MÓDULO 3: CRUD EDITAIS (Com Dropdown Dinâmico)
# ==============================================================================
def criar_aba_editais():
    def get_progs():
        try:
            df = pd.read_sql("SELECT Id_programa, Nome_Programa FROM Programa_Auxilio", engine)
            return {f"{r['nome_programa']} (ID:{r['id_programa']})": r['id_programa'] for _, r in df.iterrows()}
        except: return {}

    id_e = pn.widgets.IntInput(name='ID Edital', value=0, width=100)
    dt_ini = pn.widgets.DatePicker(name='Início', value=datetime.date.today())
    dt_fim = pn.widgets.DatePicker(name='Fim', value=datetime.date.today())
    status = pn.widgets.Select(name='Status', options=['Aberto', 'Fechado'])
    sel_prog = pn.widgets.Select(name='Programa', options=get_progs())
    
    # Botão para recarregar lista de programas
    btn_refresh = pn.widgets.Button(name='🔄', width=40)
    btn_refresh.on_click(lambda e: setattr(sel_prog, 'options', get_progs()))

    btn_cons = pn.widgets.Button(name='🔍', button_type='primary')
    btn_ins = pn.widgets.Button(name='➕', button_type='success')
    btn_upd = pn.widgets.Button(name='✏️', button_type='warning')
    btn_del = pn.widgets.Button(name='🗑️', button_type='danger')

    def logica(c, i, u, d):
        try:
            with con.cursor() as cursor:
                if i:
                    cursor.execute("INSERT INTO Edital (Data_inicio, Data_fim, Status, Id_programa) VALUES (%s,%s,%s,%s)",
                                   (dt_ini.value, dt_fim.value, status.value, sel_prog.value))
                    con.commit()
                    pn.state.notifications.success('Edital criado!')
                elif u and id_e.value > 0:
                    cursor.execute("UPDATE Edital SET Data_inicio=%s, Data_fim=%s, Status=%s, Id_programa=%s WHERE Id_edital=%s",
                                   (dt_ini.value, dt_fim.value, status.value, sel_prog.value, id_e.value))
                    con.commit()
                elif d and id_e.value > 0:
                    cursor.execute("DELETE FROM Edital WHERE Id_edital=%s", (id_e.value,))
                    con.commit()
        except Exception as e:
            con.rollback()
            pn.state.notifications.error(f'Erro: {e}')

        sql = "SELECT E.*, P.Nome_Programa FROM Edital E LEFT JOIN Programa_Auxilio P ON E.Id_programa = P.Id_programa ORDER BY E.Id_edital"
        return pn.widgets.Tabulator(pd.read_sql(sql, engine), pagination='remote', page_size=8)

    resultado = pn.bind(logica, btn_cons, btn_ins, btn_upd, btn_del)

    return pn.Row(
        pn.Column(pn.pane.Markdown("### 📅 Editais"), id_e, dt_ini, dt_fim, status, pn.Row(sel_prog, btn_refresh),
                  pn.Row(btn_cons, btn_ins, btn_upd, btn_del), width=350),
        pn.Column(resultado, sizing_mode='stretch_width')
    )

# ==============================================================================
# MÓDULO 4: CRUD BOLSISTAS (Vínculos Complexos)
# ==============================================================================
def criar_aba_bolsistas():
    # Helpers para carregar listas
    def get_insc():
        try:
            return {f"Insc #{r['id_inscricao']} - {r['nome']}": r['id_inscricao'] for _, r in 
                    pd.read_sql("SELECT I.Id_inscricao, U.Nome FROM Inscricao I JOIN Estudante E ON I.Id_Estudante=E.Id_Estudante JOIN Usuario U ON E.Id_Estudante=U.Id_usuario", engine).iterrows()}
        except: return {}
    def get_serv():
        try:
            return {f"{r['nome']}": r['id_servidor'] for _, r in pd.read_sql("SELECT S.Id_Servidor, U.Nome FROM Servidor S JOIN Usuario U ON S.Id_Servidor=U.Id_usuario", engine).iterrows()}
        except: return {}
    def get_est():
        try:
            return {f"{r['nome']}": r['id_estudante'] for _, r in pd.read_sql("SELECT E.Id_Estudante, U.Nome FROM Estudante E JOIN Usuario U ON E.Id_Estudante=U.Id_usuario", engine).iterrows()}
        except: return {}

    sel_insc = pn.widgets.Select(name='Inscrição (ID)', options=get_insc())
    sel_orient = pn.widgets.Select(name='Orientador', options=get_serv())
    sel_aluno = pn.widgets.Select(name='Estudante', options=get_est())
    
    dt_ini = pn.widgets.DatePicker(name='Início', value=datetime.date.today())
    dt_fim = pn.widgets.DatePicker(name='Fim', value=datetime.date.today())
    freq = pn.widgets.Select(name='Frequência', options=['Mensal', 'Semestral'])
    
    btn_refresh = pn.widgets.Button(name='🔄 Atualizar Listas')
    def refresh_all(e):
        sel_insc.options = get_insc()
        sel_orient.options = get_serv()
        sel_aluno.options = get_est()
    btn_refresh.on_click(refresh_all)

    btn_action = pn.widgets.Button(name='Executar Ação', button_type='primary')
    tipo_acao = pn.widgets.RadioButtonGroup(name='Ação', options=['Consultar', 'Inserir', 'Atualizar', 'Excluir'])

    def logica(action_click, tipo):
        if tipo != 'Consultar':
            try:
                with con.cursor() as cursor:
                    if tipo == 'Inserir':
                        cursor.execute("INSERT INTO Bolsista (Id_inscricao, Data_inicio, Data_fim, Frequencia, Id_Orientador, Id_Estudante) VALUES (%s,%s,%s,%s,%s,%s)",
                                       (sel_insc.value, dt_ini.value, dt_fim.value, freq.value, sel_orient.value, sel_aluno.value))
                        pn.state.notifications.success('Bolsista inserido!')
                    elif tipo == 'Atualizar':
                        cursor.execute("UPDATE Bolsista SET Data_inicio=%s, Data_fim=%s, Frequencia=%s, Id_Orientador=%s, Id_Estudante=%s WHERE Id_inscricao=%s",
                                       (dt_ini.value, dt_fim.value, freq.value, sel_orient.value, sel_aluno.value, sel_insc.value))
                        pn.state.notifications.success('Atualizado!')
                    elif tipo == 'Excluir':
                        cursor.execute("DELETE FROM Bolsista WHERE Id_inscricao=%s", (sel_insc.value,))
                        pn.state.notifications.success('Excluído!')
                    con.commit()
            except Exception as e:
                con.rollback()
                pn.state.notifications.error(f'Erro: {e}')

        sql = """SELECT B.Id_inscricao, Ua.Nome as Aluno, Up.Nome as Orientador, B.Frequencia 
                 FROM Bolsista B 
                 JOIN Usuario Ua ON B.Id_Estudante = Ua.Id_usuario 
                 JOIN Servidor S ON B.Id_Orientador = S.Id_Servidor 
                 JOIN Usuario Up ON S.Id_Servidor = Up.Id_usuario"""
        return pn.widgets.Tabulator(pd.read_sql(sql, engine), pagination='remote', page_size=8)

    resultado = pn.bind(logica, btn_action, tipo_acao)

    return pn.Row(
        pn.Column(pn.pane.Markdown("### 🎓 Bolsistas"), btn_refresh, sel_insc, sel_aluno, sel_orient, 
                  pn.Row(dt_ini, dt_fim), freq, pn.layout.Divider(), tipo_acao, btn_action, width=350),
        pn.Column(resultado, sizing_mode='stretch_width')
    )

# ==============================================================================
# MONTAGEM FINAL DO DASHBOARD
# ==============================================================================

# Criação das Abas
tabs = pn.Tabs(
    ('👤 Usuários', criar_aba_usuarios()),
    ('💰 Programas', criar_aba_programas()),
    ('📅 Editais', criar_aba_editais()),
    ('🎓 Bolsistas', criar_aba_bolsistas()),
    dynamic=True # Carrega apenas quando clica na aba (melhora performance)
)

# Template Profissional
template = pn.template.FastListTemplate(
    title='Sistema de Gestão Universitária - PostgreSQL',
    sidebar=[
        pn.pane.Markdown("## Painel de Controle"),
        pn.pane.Markdown("Utilize as abas superiores para navegar entre os módulos do sistema."),
        pn.pane.Markdown("---"),
        pn.pane.Markdown("**Status do Banco:** Conectado ✅"),
        pn.pane.PNG('https://upload.wikimedia.org/wikipedia/commons/2/29/Postgresql_elephant.svg', width=100)
    ],
    main=[tabs],
    accent_base_color="#1f77b4",
    header_background="#1f77b4",
)

template.servable()