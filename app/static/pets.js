// Tela de Pets: mesmo padrão da tela de tutores, com um select de tutor.

protegerPagina();

let pets = [];
let tutores = [];
let editandoId = null;

// Preenche o select com os tutores cadastrados
async function carregarTutores() {
  tutores = await api("GET", "/tutores");
  const select = document.getElementById("tutor");
  select.innerHTML = '<option value="">Selecione...</option>';
  for (const tutor of tutores) {
    select.innerHTML += `<option value="${tutor.id}">${esc(tutor.nome)}</option>`;
  }
}

function nomeDoTutor(id) {
  const tutor = tutores.find((t) => t.id === id);
  return tutor ? tutor.nome : "-";
}

// READ
async function carregar() {
  pets = await api("GET", "/pets");

  const linhas = document.getElementById("linhas");
  linhas.innerHTML = "";
  for (const pet of pets) {
    linhas.innerHTML += `
      <tr>
        <td>${esc(pet.nome)}</td>
        <td>${esc(pet.especie)}</td>
        <td>${esc(pet.raca)}</td>
        <td>${esc(nomeDoTutor(pet.tutor_id))}</td>
        <td class="acoes">
          <button class="pequeno secundario" onclick="editar(${pet.id})">Editar</button>
          <button class="pequeno perigo" onclick="excluir(${pet.id})">Excluir</button>
        </td>
      </tr>`;
  }
}

// CREATE e UPDATE
async function salvar(evento) {
  evento.preventDefault();

  const dados = {
    nome: document.getElementById("nome").value,
    especie: document.getElementById("especie").value,
    raca: document.getElementById("raca").value || null,
    tutor_id: Number(document.getElementById("tutor").value),
  };

  try {
    if (editandoId === null) {
      await api("POST", "/pets", dados);
      mostrarMensagem("Pet cadastrado.", true);
    } else {
      await api("PUT", "/pets/" + editandoId, dados);
      mostrarMensagem("Pet atualizado.", true);
    }
    limparFormulario();
    carregar();
  } catch (erro) {
    mostrarMensagem(erro.message);
  }
}

function editar(id) {
  const pet = pets.find((p) => p.id === id);
  document.getElementById("nome").value = pet.nome;
  document.getElementById("especie").value = pet.especie;
  document.getElementById("raca").value = pet.raca || "";
  document.getElementById("tutor").value = pet.tutor_id;
  editandoId = id;
  document.getElementById("botao-salvar").textContent = "Salvar alterações";
}

// DELETE
async function excluir(id) {
  if (!confirm("Excluir este pet?")) return;
  try {
    await api("DELETE", "/pets/" + id);
    mostrarMensagem("Pet excluído.", true);
    carregar();
  } catch (erro) {
    mostrarMensagem(erro.message);  // ex.: pet com agendamento futuro (RN12)
  }
}

function limparFormulario() {
  document.getElementById("formulario").reset();
  editandoId = null;
  document.getElementById("botao-salvar").textContent = "Cadastrar";
}

// Primeiro os tutores (a tabela precisa dos nomes), depois os pets.
async function iniciar() {
  await carregarTutores();
  await carregar();
}

document.getElementById("formulario").addEventListener("submit", salvar);
mostrarUsuario();
iniciar();
