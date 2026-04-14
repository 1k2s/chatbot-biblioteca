import streamlit as st # importa a biblioteca do streamlit para criar a interface web
import requests # Importa a biblioteca para fazer requisições HTTP ao servidor Rasa
import uuid 

# define a url do endpoint REST do Rasa onde as mensagens serão enviadas
RASA_URL = "http://localhost:5005/webhooks/rest/webhook"

# Configuração da página no navegador (Titulo da aba)
st.set_page_config(page_title="Suporte Bot")
st.title("Suporte ao Cliente")
st.caption("Conectado ao Rasa open source") # Legenda informativa

# ---- Inicialização do Estado da Sessão (Memoria do Navegador) -----

# Verifica se já existe um ID de usuário nesta sessão; se não, cria um novo UUID
if 'sender_id' not in st.session_state:
    st.session_state.sender_id = str(uuid.uuid4())

# Verifica se a lista de historico de mensagens existe; se não, inicia uma lista vazia
if 'messages' not in st.session_state:
    st.session_state.messages = []
    
# ----- Exibição do Histórico -----

for msg in st.session_state.messages:
    with st.chat_message(msg['role']):
        st.markdown(msg['content'])
        
# ---- Campo de entrada de Texto

if prompt := st.chat_input("Digite sua mensagem..."):

    #Adiciona a mensagem digitada ao historico da sessao
    st.session_state.messages.append({'role': 'user', 'content': prompt})

    #Renderiza a mensagem do usuário imediatamente no chat
    with st.chat_message('user'):
        st.markdown(prompt)

    # ------ Comunicação com Servidor do Rasa ------

    try:
        #Envia uma requisição POST para o Rasa com o ID do remetente e o texto da mensagem
        response = requests.post(
            RASA_URL,
            json={'sender': st.session_state.sender_id, 'message': prompt},
            timeout=30 #Aguarda no máximo 5 segundos por uma resposta
        )

        #converte a resposta do servidor em uma lista de objetos Python
        bot_msgs = response.json()

        #Se o bot retornar mensagens, percorre a lista para exibi-las
        if bot_msgs:
            for bot_msg in bot_msgs:
                text = bot_msg.get('text', '') #Extrai o campo de texto da resposta
                if text:
                    #Adiciona a resposta do assistente ao histórico da sessão
                    st.session_state.messages.append({'role': 'assistant', 'content': text})
                    #Renderiza a resposta do assistente visualmente no chat
                    with st.chat_message('assistant'):
                        st.markdown(text)
        else:
            #Caso o Rasa retorne uma lista vazia
            st.session_state.messages.append({'role': 'assistant', 'content': '(Bot não respondeu)'})
            with st.chat_message('assistant'):
                st.markdown('(Bot não respondeu)')
    except requests.exceptions.ConnectionError:
        #Exibe um alerta vermelho se o servidor do Rasa estiver desligado
        st.error("Não foi possível conectar ao Rasa")
    except requests.exceptions.Timeout:
        st.error("Timeout: o Rasa demorou mais que 5 segundos para responder")
    
    
# --- Botão para limpar a Conversa ----

#Botão limpa o historico
if st.button("Limpar Conversa"):
    st.session_state.messages = []
    st.session_state.sender_id = str(uuid.uuid4())
    st.rerun() #Recarrega o streamlit para aplicar as mudanças visuais