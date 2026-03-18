from ollama import Client
from dotenv import load_dotenv 
import os
from langchain_community.document_loaders import PyPDFLoader

load_dotenv()

api_key = os.getenv('OLLAMA_KEY')

client = Client(
    host='https://ollama.com',
    headers={'Authorization': f'Bearer {api_key}'}
)

file_input = PyPDFLoader('pdf/billing.pdf')
pages = file_input.load()
file_content = "\n".join([page.page_content for page in pages])


messages = [
    {
        'role': 'user',
        'content': f'From the given PDF content: {file_content}, can you tell me list of all the line that have some equipment payment? and also list me the montly payment amount for each of these lines.',
    },
]

for part in client.chat('gpt-oss:120b-cloud', messages=messages, stream=True):
    print(part['message']['content'], end='', flush=True)