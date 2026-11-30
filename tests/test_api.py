"""Testes de integração: chamam a API como o front-end faria."""
from conftest import criar_tutor_e_pet, fazer_login, proximo_dia_util

from app.infrastructure.database import SessionLocal
from app.infrastructure.models import Usuario


def test_login_com_sucesso_e_com_senha_errada(client):  # RN01
    ok = client.post("/auth/login", data={"username": "admin@petagenda.com", "password": "admin123"})
    assert ok.status_code == 200
    assert "access_token" in ok.json()

    errado = client.post("/auth/login", data={"username": "admin@petagenda.com", "password": "errada"})
    assert errado.status_code == 401
    assert errado.json()["mensagem"] == "E-mail ou senha inválidos."


def test_rota_protegida_sem_token_retorna_401(client):  # RN01
    resposta = client.get("/tutores")
    assert resposta.status_code == 401
    assert resposta.json()["erro"] == "NaoAutenticado"


def test_senha_e_salva_como_hash(client, admin):  # RN01
    client.post("/usuarios", headers=admin, json={
        "nome": "Carla", "email": "carla@petagenda.com", "senha": "segredo1"})
    with SessionLocal() as db:
        carla = db.query(Usuario).filter_by(email="carla@petagenda.com").one()
    assert carla.senha_hash != "segredo1"
    assert carla.senha_hash.startswith("$2b$")  # prefixo do bcrypt


def test_crud_completo_de_tutor(client, admin):
    # Create
    criado = client.post("/tutores", headers=admin, json={
        "nome": "João", "cpf": "529.982.247-25", "telefone": "61988887777"})
    assert criado.status_code == 201
    tutor_id = criado.json()["id"]
    assert criado.json()["cpf"] == "52998224725"  # salvo só com números

    # Read
    assert client.get(f"/tutores/{tutor_id}", headers=admin).json()["nome"] == "João"

    # Update
    alterado = client.put(f"/tutores/{tutor_id}", headers=admin, json={
        "nome": "João Silva", "cpf": "52998224725", "telefone": "61988887777"})
    assert alterado.json()["nome"] == "João Silva"

    # Delete
    assert client.delete(f"/tutores/{tutor_id}", headers=admin).status_code == 204
    assert client.get(f"/tutores/{tutor_id}", headers=admin).status_code == 404


def test_cpf_duplicado_retorna_409(client, admin):  # RN04
    dados = {"nome": "Ana", "cpf": "529.982.247-25", "telefone": "61900000000"}
    client.post("/tutores", headers=admin, json=dados)
    repetido = client.post("/tutores", headers=admin, json=dados)
    assert repetido.status_code == 409
    assert "CPF" in repetido.json()["mensagem"]


def test_nao_permite_agendamentos_no_mesmo_horario(client, admin):  # RN09
    _, pet_id = criar_tutor_e_pet(client, admin)
    inicio = proximo_dia_util(10)

    primeiro = client.post("/agendamentos", headers=admin, json={
        "pet_id": pet_id, "servico_id": 1, "inicio": inicio.isoformat()})  # Banho: 60 min
    assert primeiro.status_code == 201

    meia_hora_depois = inicio.replace(minute=30)
    segundo = client.post("/agendamentos", headers=admin, json={
        "pet_id": pet_id, "servico_id": 1, "inicio": meia_hora_depois.isoformat()})
    assert segundo.status_code == 409
    assert "Horário já ocupado das 10:00 às 11:00" in segundo.json()["mensagem"]


def test_recepcionista_nao_pode_criar_servico(client, admin):  # RN03
    client.post("/usuarios", headers=admin, json={
        "nome": "Bia", "email": "bia@petagenda.com", "senha": "senha123"})
    recepcionista = fazer_login(client, "bia@petagenda.com", "senha123")

    resposta = client.post("/servicos", headers=recepcionista, json={
        "nome": "Hidratação", "preco": 40, "duracao_minutos": 30})
    assert resposta.status_code == 403


def test_nao_exclui_tutor_com_agendamento_futuro(client, admin):  # RN12
    tutor_id, pet_id = criar_tutor_e_pet(client, admin)
    client.post("/agendamentos", headers=admin, json={
        "pet_id": pet_id, "servico_id": 2, "inicio": proximo_dia_util(14).isoformat()})

    resposta = client.delete(f"/tutores/{tutor_id}", headers=admin)
    assert resposta.status_code == 409
    assert "agendamentos futuros" in resposta.json()["mensagem"]
