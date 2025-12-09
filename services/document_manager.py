from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
from langchain.schema import Document
from typing import List
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain.schema.output_parser import StrOutputParser
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings

from abc import ABC, abstractmethod

import os
import hashlib
import json

from loguru import logger

class AbstractDocumentManager(ABC):
    @abstractmethod
    def load_docs(self, path_to_docs: str = './docs/', formats=('.txt')):
        pass

class OpenAIChromaDocsManager(AbstractDocumentManager):
    def __init__(self, OPENAI_TOKEN,
                 persist_directory: str = "chroma_db",
                 hash_file: str = "hashes.json",
                 AI_EMBEDDINGS_MODEL='text-embedding-3-small'):
        self.persist_directory = persist_directory
        self.embeddings = OpenAIEmbeddings(api_key=OPENAI_TOKEN, model=AI_EMBEDDINGS_MODEL)
        self.vectorstore = Chroma(
            embedding_function=self.embeddings,
            persist_directory=self.persist_directory
        )

        self.hash_file = hash_file
        self.hashes = self._load_existing_hashes()


    def _load_existing_hashes(self):
        if os.path.exists(self.hash_file):
            with open(self.hash_file, "r", encoding="utf-8") as f:
                return set(json.load(f))
        return set()

    def _hash_file(self, path: str) -> str:
        hasher = hashlib.md5()
        with open(path, "rb") as f:
            buf = f.read()
            hasher.update(buf)
        return hasher.hexdigest()

    def _save_hashes(self):
        with open(self.hash_file, "w", encoding="utf-8") as f:
            json.dump(list(self.hashes), f)

    def _recursive_search(self, path, formats):
        paths = []

        for file in os.listdir(path):
            file = os.path.join(path, file)
            if os.path.isfile(file):
                if file.split('.')[-1] in formats:
                    paths.append(os.path.abspath(file))
            else:
                paths.extend(self._recursive_search(file, formats))

        return paths

    def load_docs(self, path_to_docs='./docs/', allowed_doc_formats=('.txt')) -> List[Document]:
        formats_and_methods = {
            'txt': TextLoader,
            'docx': Docx2txtLoader,
            'pdf': PyPDFLoader
        }

        if not os.path.exists(path_to_docs):
            logger.exception(f'Путь {path_to_docs} не существует!')
            return 1

        allowed_formats_filepaths = self._recursive_search(path_to_docs, allowed_doc_formats)
        new_docs = []
        for filepath in allowed_formats_filepaths:
            file_hash = self._hash_file(filepath)
            if file_hash in self.hashes:
                logger.warning(f'Хэш {filepath} уже векторизован!')
                continue

            filepath_format = filepath.split('.')[-1]

            docs = formats_and_methods[filepath_format](filepath).load()
            for doc in docs:
                doc.metadata["hash"] = file_hash

            new_docs.extend(docs)

            logger.info(f'Добавлен новый файл в базу {filepath}')

        if new_docs:
            self._save_hashes()
            splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
            split_docs = splitter.split_documents(new_docs)
            self.vectorstore.add_documents(split_docs)
            self.vectorstore.persist()

        return new_docs


    def search(self, query: str, k: int = 3) -> List[Document]:
        return self.vectorstore.similarity_search(query, k=k)
