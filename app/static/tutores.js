// Tela de Tutores: listar, cadastrar, editar e excluir (CRUD).

protegerPagina();

let tutores = [];       // lista carregada da API
let editandoId = null;  // null = cadastrando um novo; número = editando esse id

// READ: busca os tutores na API e monta a tabela
async function carregar() {
  tutores = await api("GET", "/tutores");

  const linhas = document.getElementById("linhas");
  linhas.innerHTML = "";
  for (const tutor of tutores) {
    linhas.innerHTML += `
      <tr>
        <td>${esc(tutor.nome)}</td>
        <td>${esc(tutor.cpf)}</td>
        <td>${esc(tutor.telefone)}</td>
        <td>${esc(tutor.email)}</td>
        <td class="acoes">
          <button class="pequeno secundario" onclick="editar(${tutor.id})">Editar</button>
          <button class="pequeno perigo" onclick="excluir(${tutor.id})">Excluir</button>
        </td>
      </tr>`;
  }
}

// CREATE e UPDATE: o mesmo formulário serve para os dois
async function salvar(evento) {
  evento.preventDefault();  // não deixa a página recarregar

  const dados = {
    nome: document.getElementById("nome").value,
    cpf: document.getElementById("cpf").value,
    telefone: document.getElementById("telefone").value,
    email: document.getElementById("email").value || null,
  };

  try {
    if (editandoId === null) {
      await api("POST", "/tutores", dados);
      mostrarMensagem("Tutor cadastrado.", true);
    } else {
      await api("PUT", "/tutores/" + editandoId, dados);
      mostrarMensagem("Tutor atualizado.", true);
    }
    limparFormulario();
    carregar();
  } catch (erro) {
    mostrarMensagem(erro.message);  // ex.: "Já existe um tutor com este CPF."
  }
}

// Coloca os dados do tutor no formulário para edição
function editar(id) {
  const tutor = tutores.find((t) => t.id === id);
  document.getElementById("nome").value = tutor.nome;
  document.getElementById("cpf").value = tutor.cpf;
  document.getElementById("telefone").value = tutor.telefone;
  document.getElementById("email").value = tutor.email || "";
  editandoId = id;
  document.getElementById("botao-salvar").textContent = "Salvar alterações";
}

// DELETE
async function excluir(id) {
  if (!confirm("Excluir este tutor e os pets dele?")) return;
  try {
    await api("DELETE", "/tutores/" + id);
    mostrarMensagem("Tutor excluído.", true);
    carregar();
  } catch (erro) {
    mostrarMensagem(erro.message);  // ex.: tutor com agendamento futuro (RN12)
  }
}

function limparFormulario() {
  document.getElementById("formulario").reset();
  editandoId = null;
  document.getElementById("botao-salvar").textContent = "Cadastrar";
}

document.getElementById("formulario").addEventListener("submit", salvar);
mostrarUsuario();
carregar();
