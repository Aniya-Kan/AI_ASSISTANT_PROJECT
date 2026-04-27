import streamlit as st
import requests

st.set_page_config(page_title="Юридический ассистент")

st.title(" Ассистент по страховому праву РК")
st.markdown("Задайте вопрос по законодательству, и я найду релевантные статьи.")

with st.sidebar:
    st.header("Настройки")
    api_url = st.text_input("URL API", value="http://localhost:8000/ask")
    if st.button("Обновить базу знаний"):
        st.info("Команда на переиндексацию отправлена...")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Например: Какие условия обязательного страхования ГПО автовладельцев?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Ищу в законах..."):
            try:
                response = requests.post(api_url, json={"question": prompt})
                if response.status_code == 200:
                    data = response.json()
                    
                    if "results" in data:
                        results = data["results"]
                        full_response = f"Найдено совпадений: {len(results)}\n\n"
                        for res in results:
                            full_response += f"**{res['law']} — {res['article']}**\n"
                            full_response += f"> {res['text']}...\n\n"
                    else:
                        full_response = data.get("answer", "Ничего не найдено.")
                    
                    st.markdown(full_response)
                    st.session_state.messages.append({"role": "assistant", "content": full_response})
                else:
                    st.error(f"Ошибка сервера: {response.status_code}")
            except Exception as e:
                st.error(f"Не удалось подключиться к API: {e}")