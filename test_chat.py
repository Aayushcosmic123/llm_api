import os
import httpx
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ['GEMINI_API_KEY']
MODEL = os.environ['GEMINI_MODEL'].removeprefix('models/')
BASE_URL = 'https://generativelanguage.googleapis.com/v1beta'
URL = f'{BASE_URL}/models/{MODEL}:generateContent'
HEADERS = {'x-goog-api-key': API_KEY}

MAX_INPUT_TOKENS = 8192
MAX_OUTPUT_TOKENS = 2048
SAFETY_MARGIN = 256
INPUT_BUDGET = MAX_INPUT_TOKENS - SAFETY_MARGIN

history: list[dict] = []
system_instruction = {
    'parts': [{'text': 'You are an experienced Python tutor. Give concise explanations with examples.'}]
}


def count_tokens(payload: dict) -> int:
    url = f'{BASE_URL}/models/{MODEL}:countTokens'
    request_body = {
        'generateContentRequest': {
            **payload,
            'model': f'models/{MODEL}'
        }
    }
    response = httpx.post(url, headers=HEADERS, json=request_body, timeout=30.0)
    response.raise_for_status()
    return response.json()['totalTokens']


def build_context(history: list[dict], user_content: dict,
                  system_instruction: dict, input_budget: int) -> dict:
    selected_history = history.copy()
    while True:
        payload = {
            'systemInstruction': system_instruction,
            'contents': selected_history + [user_content],
            'generationConfig': {'maxOutputTokens': MAX_OUTPUT_TOKENS}
        }
        total_tokens = count_tokens(payload)
        if total_tokens <= input_budget:
            print('Input tokens:', total_tokens)
            return payload
        if not selected_history:
            raise ValueError('Mandatory input exceeds token budget')
        selected_history = selected_history[2:]
        print('Removed oldest conversation turn from request context')


def chat(user_message: str) -> str:
    user_content = {'role': 'user', 'parts': [{'text': user_message}]}
    payload = build_context(history, user_content, system_instruction, INPUT_BUDGET)
    response = httpx.post(URL, headers=HEADERS, json=payload, timeout=120.0)
    response.raise_for_status()
    data = response.json()
    print('Actual usage:', data.get('usageMetadata'))
    candidates = data.get('candidates', [])
    if not candidates:
        raise ValueError(f"No candidates returned: {data.get('promptFeedback', {})}")
    candidate = candidates[0]
    if candidate.get('finishReason') != 'STOP':
        raise ValueError(f"Generation stopped: {candidate.get('finishReason')}")
    model_content = candidate.get('content', {})
    answer = '\n'.join(
        part['text'] for part in model_content.get('parts', [])
        if 'text' in part and not part.get('thought', False)
    )
    if not answer:
        raise ValueError('No text response returned')
    history.extend([user_content, model_content])
    return answer


def main() -> None:
    while True:
        user_input = input('\nYou: ').strip()
        if user_input.lower() == 'exit':
            break
        if user_input.lower() == 'clear':
            history.clear()
            print('Conversation cleared.')
            continue
        if not user_input:
            continue
        try:
            answer = chat(user_input)
            print(f'\nGemini: {answer}')
        except httpx.HTTPStatusError as e:
            print('HTTP Error:', e.response.status_code)
            print(e.response.text)
        except httpx.RequestError as e:
            print('Network Error:', str(e))
        except ValueError as e:
            print('Generation Error:', str(e))


if __name__ == '__main__':
    main()
