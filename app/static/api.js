// Funções compartilhadas por todas as telas.

const CHAVE_TOKEN = "petagenda_token";

function obterToken() {
  return localStorage.getItem(CHAVE_TOKEN);
}

function sair() {
  localStorage.removeItem(CHAVE_TOKEN);
  window.location.href = "index.html";
}

// Usada no topo das telas internas: sem token, volta para o login.
function protegerPagina() {
  if (!obterToken()) window.location.href = "index.html";
}

// O login envia formulário (username/password), padrão OAuth2 usado pelo FastAPI.
async function login(email, senha) {
  const corpo = new URLSearchParams({ username: email, password: senha });
  const resposta = await fetch("/auth/login", { method: "POST", body: corpo });
  const dados = await resposta.json();
  if (!resposta.ok) throw new Error(dados.mensagem);
  localStorage.setItem(CHAVE_TOKEN, dados.access_token);
}

// Faz qualquer chamada à API já com o token.
// Se a API devolver erro, lança uma exceção com a mensagem que veio dela.
async function api(metodo, rota, corpo) {
  const opcoes = {
    method: metodo,
    headers: { Authorization: "Bearer " + obterToken() },
  };
  if (corpo) {
    opcoes.headers["Content-Type"] = "application/json";
    opcoes.body = JSON.stringify(corpo);
  }

  const resposta = await fetch(rota, opcoes);

  if (resposta.status === 401) {  // token vencido ou inválido
    sair();
    return;
  }
  if (resposta.status === 204) {  // exclusão: não tem corpo
    return null;
  }

  const dados = await resposta.json();
  if (!resposta.ok) {
    // Formato de erro da API: {erro, mensagem, detalhes?}
    let texto = dados.mensagem;
    if (dados.detalhes) texto += "\n• " + dados.detalhes.join("\n• ");
    throw new Error(texto);
  }
  return dados;
}

// Mostra o nome do usuário logado no topo da tela.
async function mostrarUsuario() {
  const usuario = await api("GET", "/auth/me");
  document.getElementById("usuario-logado").textContent = usuario.nome + " (" + usuario.perfil + ")";
}

// Mensagem de sucesso (verde) ou erro (vermelho) abaixo do formulário.
function mostrarMensagem(texto, sucesso = false) {
  const p = document.getElementById("mensagem");
  p.textContent = texto;
  p.className = sucesso ? "mensagem-ok" : "mensagem-erro";
}

// Evita que um texto digitado pelo usuário seja interpretado como HTML.
function esc(texto) {
  if (texto === null || texto === undefined) return "-";
  const div = document.createElement("div");
  div.textContent = texto;
  return div.innerHTML;
}

function formatarData(iso) {
  return new Date(iso).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });
}
