// Tela de Agendamentos: CRUD + botões de Concluir e Cancelar (RN10).

protegerPagina();

let agendamentos = [];
let pets = [];
let servicos = [];
let editandoId = null;

// Preenche os selects de pet e serviço
async function carregarOpcoes() {
  pets = await api("GET", "/pets");
  servicos = await api("GET", "/servicos");

  const selectPet = document.getElementById("pet");
  selectPet.innerHTML = '<option value="">Selecione...</option>';
  for (const pet of pets) {
    selectPet.innerHTML += `<option value="${pet.id}">${esc(pet.nome)}</option>`;
  }

  const selectServico = document.getElementById("servico");
  selectServico.innerHTML = '<option value="">Selecione...</option>';
  for (const servico of servicos) {
    selectServico.innerHTML += `<option value="${servico.id}">${esc(servico.nome)} (${servico.duracao_minutos} min)</option>`;
  }
}

function nomeDoPet(id) {
  const pet = pets.find((p) => p.id === id);
  return pet ? pet.nome : "-";
}

function nomeDoServico(id) {
  const servico = servicos.find((s) => s.id === id);
  return servico ? servico.nome : "-";
}

// READ
async function carregar() {
  agendamentos = await api("GET", "/agendamentos");

  const linhas = document.getElementById("linhas");
  linhas.innerHTML = "";
  for (const ag of agendamentos) {
    // Só agendamentos ainda abertos podem ser concluídos, cancelados ou editados (RN10)
    let botoes = "";
    if (ag.status === "AGENDADO") {
      botoes = `
        <button class="pequeno" onclick="mudarStatus(${ag.id}, 'concluir')">Concluir</button>
        <button class="pequeno secundario" onclick="mudarStatus(${ag.id}, 'cancelar')">Cancelar</button>
        <button class="pequeno secundario" onclick="editar(${ag.id})">Editar</button>`;
    }

    linhas.innerHTML += `
      <tr>
        <td>${formatarData(ag.inicio)}</td>
        <td>${formatarData(ag.fim)}</td>
        <td>${esc(nomeDoPet(ag.pet_id))}</td>
        <td>${esc(nomeDoServico(ag.servico_id))}</td>
        <td><span class="status status-${ag.status}">${ag.status}</span></td>
        <td class="acoes">
          ${botoes}
          <button class="pequeno perigo" onclick="excluir(${ag.id})">Excluir</button>
        </td>
      </tr>`;
  }
}

// CREATE e UPDATE
async function salvar(evento) {
  evento.preventDefault();

  const dados = {
    pet_id: Number(document.getElementById("pet").value),
    servico_id: Number(document.getElementById("servico").value),
    inicio: document.getElementById("inicio").value,  // formato 2026-12-05T10:00
    observacao: document.getElementById("observacao").value || null,
  };

  try {
    if (editandoId === null) {
      await api("POST", "/agendamentos", dados);
      mostrarMensagem("Agendamento criado.", true);
    } else {
      await api("PUT", "/agendamentos/" + editandoId, dados);
      mostrarMensagem("Agendamento remarcado.", true);
    }
    limparFormulario();
    carregar();
  } catch (erro) {
    mostrarMensagem(erro.message);  // ex.: "Horário já ocupado das 10:00 às 11:00." (RN09)
  }
}

function editar(id) {
  const ag = agendamentos.find((a) => a.id === id);
  document.getElementById("pet").value = ag.pet_id;
  document.getElementById("servico").value = ag.servico_id;
  document.getElementById("inicio").value = ag.inicio.slice(0, 16);  // corta os segundos
  document.getElementById("observacao").value = ag.observacao || "";
  editandoId = id;
  document.getElementById("botao-salvar").textContent = "Salvar alterações";
}

// acao = "concluir" ou "cancelar"
async function mudarStatus(id, acao) {
  try {
    await api("PATCH", `/agendamentos/${id}/${acao}`);
    mostrarMensagem(acao === "concluir" ? "Agendamento concluído." : "Agendamento cancelado.", true);
    carregar();
  } catch (erro) {
    mostrarMensagem(erro.message);  // ex.: cancelar com menos de 2h (RN11)
  }
}

// DELETE
async function excluir(id) {
  if (!confirm("Excluir este agendamento?")) return;
  try {
    await api("DELETE", "/agendamentos/" + id);
    mostrarMensagem("Agendamento excluído.", true);
    carregar();
  } catch (erro) {
    mostrarMensagem(erro.message);
  }
}

function limparFormulario() {
  document.getElementById("formulario").reset();
  editandoId = null;
  document.getElementById("botao-salvar").textContent = "Agendar";
}

async function iniciar() {
  await carregarOpcoes();
  await carregar();
}

document.getElementById("formulario").addEventListener("submit", salvar);
mostrarUsuario();
iniciar();
