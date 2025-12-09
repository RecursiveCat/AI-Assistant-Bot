from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema.runnable import RunnablePassthrough
from langchain.schema.output_parser import StrOutputParser
from chatgpt_md_converter import telegram_format

from abc import ABC, abstractmethod

from loguru import logger

class AbstractAgent(ABC):
    @abstractmethod
    def generate_response(self, prompt_content: list) -> str:
        pass


class ChatGPTAgent(AbstractAgent):
    def __init__(self, AI_MODEL, OPENAI_TOKEN, retrieve_docs_fn: callable):
        self.llm = ChatOpenAI(
            model=AI_MODEL,
            api_key=OPENAI_TOKEN,
            max_tokens=900,
        )
        self.retrieve_docs = retrieve_docs_fn

        # Заглушки
        self.chat_history = []
        self.websearch_tool = None

        # Промпт
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", "Ты — консультант. Если есть релевантные документы, используй их."),
            ("system", "История диалога: {history}"),
            ("human", "{question}"),
            ("system", "Контекст (из базы): {context}")
        ])

        self.chain = (
            {
                "question": RunnablePassthrough(),
                "context": lambda x: self.retrieve_docs(x),
                "history": lambda x: "\n".join(self.chat_history[-5:])
            }
            | self.prompt
            | self.llm
            | StrOutputParser()
        )

    def generate_response(self, user_message: str) -> str:
        response = self.chain.invoke(user_message)
        self.chat_history.append(f"User: {user_message}")
        self.chat_history.append(f"AI: {response}")
        return telegram_format(response)



if __name__ == '__main__':
    pass