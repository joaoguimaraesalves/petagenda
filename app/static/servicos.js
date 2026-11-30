// Tela de Serviços. Se uma recepcionista tentar salvar, a API responde 403
// e a mensagem "Apenas administradores..." aparece na tela (RN03).

protegerPagina();

let servicos = [];
let editandoId = null;

// READ
async function carregar() {
  servicos = await api("GET", "/servicos");

  const linhas = document.getElementById("linhas");
  linhas.innerHTML = "";
  for (const servico of servicos) {
    const preco = Number(servico.preco).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
    linhas.innerHTML += `
      <tr>
        <td>${esc(servico.nome)}</td>
        <td>${preco}</td>
        <td>${servico.duracao_minutos} min</td>
        <td class="acoes">
          <button class="pequeno secundario" onclick="editar(${servico.id})">Editar</button>
          <button class="pequeno perigo" onclick="excluir(${servico.id})">Excluir</button>
        </td>
      </tr>`;
  }
}

// CREATE e UPDATE
async function salvar(evento) {
  evento.preventDefault();

  const dados = {
    nome: document.getElementById("nome").value,
    preco: Number(document.getElementById("preco").value),
    duracao_minutos: Number(document.getElementById("duracao").value),
  };

  try {
    if (editandoId === null) {
      await api("POST", "/servicos", dados);
      mostrarMensagem("Serviço cadastrado.", true);
    } else {
      await api("PUT", "/servicos/" + editandoId, dados);
      mostrarMensagem("Serviço atualizado.", true);
    }
    limparFormulario();
    carregar();
  } catch (erro) {
    mostrarMensagem(erro.message);  // ex.: duração fora de 15 a 240 min (RN06)
  }
}

function editar(id) {
  const servico = servicos.find((s) => s.id === id);
  document.getElementById("nome").value = servico.nome;
  document.getElementById("preco").value = servico.preco;
  document.getElementById("duracao").value = servico.duracao_minutos;
  editandoId = id;
  document.getElementById("botao-salvar").textContent = "Salvar alterações";
}

// DELETE
async function excluir(id) {
  if (!confirm("Excluir este serviço?")) return;
  try {
    await api("DELETE", "/servicos/" + id);
    mostrarMensagem("Serviço excluído.", true);
    carregar();
  } catch (erro) {
    mostrarMensagem(erro.message);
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
