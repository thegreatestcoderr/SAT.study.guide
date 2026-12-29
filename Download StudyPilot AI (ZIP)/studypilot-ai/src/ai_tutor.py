import os
import requests

SYSTEM = 'You are a concise, age-appropriate SAT practice tutor. Use only supplied question facts and verified explanation. Never reveal the correct answer on the first hint. Admit insufficient context. Do not invent facts.'
ACTIONS = ('give_hint', 'explain_answer', 'ask_checking_question')

def tutor(question, selected_answer=None, action='give_hint', hint_number=1):
    if action not in ACTIONS:
        raise ValueError('Unsupported tutor action')
    fallback = (question.hint_1 if hint_number == 1 else question.hint_2) if action == 'give_hint' else (question.explanation if action == 'explain_answer' else f'Which step would you check first when solving: {question.prompt}?')
    provider = os.getenv('AI_PROVIDER', 'fallback')
    if provider == 'fallback':
        return fallback
    payload = {'question':question.prompt,'choices':question.choices,'correct_answer':question.choices[question.correct_index],'verified_explanation':question.explanation,'selected_answer':selected_answer,'requested_action':action}
    try:
        if provider == 'ollama':
            r = requests.post('http://localhost:11434/api/chat', json={'model':os.getenv('OLLAMA_MODEL','llama3.2'),'stream':False,'messages':[{'role':'system','content':SYSTEM},{'role':'user','content':str(payload)}]}, timeout=8)
            r.raise_for_status()
            return r.json()['message']['content']
        if provider == 'openai' and os.getenv('OPENAI_API_KEY'):
            r = requests.post('https://api.openai.com/v1/chat/completions', headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY']}, json={'model':os.getenv('OPENAI_MODEL','gpt-4o-mini'),'messages':[{'role':'system','content':SYSTEM},{'role':'user','content':str(payload)}]}, timeout=8)
            r.raise_for_status()
            return r.json()['choices'][0]['message']['content']
    except (requests.RequestException, KeyError, ValueError):
        pass
    return fallback + ' (Tutor unavailable; showing a saved hint.)'
